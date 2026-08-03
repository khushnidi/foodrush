import razorpay
import json
from django.conf import settings
from django.shortcuts import render, redirect
from django.template.loader import get_template
from django.http import HttpResponse
from xhtml2pdf import pisa
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import render, redirect, get_object_or_404
from decimal import Decimal
from .models import Product, Order, OrderItem, Category,CartItem
from .utils import cart_totals
from .forms import YourForm


def home(request):
    categories = Category.objects.filter(is_active=True)[:6]
    featured = Product.objects.filter(is_active=True, is_featured=True)
    return render(request, "core/home.html", {"categories": categories, "featured": featured})


def all_products(request):
    products = Product.objects.filter(is_active=True)
    return render(request, "core/products.html", {"products": products})


def category_products(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = category.products.filter(is_active=True)
    return render(request, "core/category.html", {"category": category, "products": products})


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, "core/product_detail.html", {"product": product})


def cart_detail(request):
    items, total = cart_totals(request)

    if request.method == 'POST':
        cart = request.session.get('cart', {})
        for item in items:
            pid = str(item['product'].id)
            qty = request.POST.get(f'quantity_{pid}')
            if qty:
                try:
                    cart[pid]['quantity'] = max(1, int(qty))
                except ValueError:
                    pass
        request.session['cart'] = cart
        request.session.modified = True
        return redirect('core:cart_detail')

    return render(request, 'core/cart.html', {'items': items, 'total': total})


def search(request):
    query = request.GET.get('q')
    results = Product.objects.filter(name__icontains=query) if query else []
    return render(request, 'core/search_results.html', {'query': query, 'results': results})


def cart_add(request, product_id):
    if request.method != 'POST':
        return HttpResponseBadRequest('Use POST')

    qty = int(request.POST.get('quantity', 1))
    product = get_object_or_404(Product, pk=product_id)
    cart = request.session.get('cart', {})
    pid = str(product.id)

    if pid in cart:
        cart[pid]['quantity'] += qty
    else:
        cart[pid] = {
            'name': product.name,
            'price': float(product.price),
            'quantity': qty
        }

    request.session['cart'] = cart
    request.session.modified = True
    return redirect('core:cart_detail')


def cart_remove(request, product_id):
    cart = request.session.get('cart', {})
    pid = str(product_id)

    if pid in cart:
        if cart[pid]['quantity'] > 1:
            cart[pid]['quantity'] -= 1
        else:
            del cart[pid]
        request.session['cart'] = cart
        request.session.modified = True

    return redirect('core:cart_detail')


def checkout(request):
    items, total = cart_totals(request)

    if request.method == 'POST':
        full_name = request.POST.get('full_name','')
        email = request.POST.get('email','')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address','')
        payment_method = request.POST.get('payment_method')

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            full_name=full_name,
            email=email,
            phone=phone,
            address=address,
            total_amount=total,
            is_paid=(payment_method == 'cod')
        )

        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity'],
                price=item['product'].price
            )

        request.session['cart'] = {}
        request.session.modified = True

        if payment_method == 'cod':
            return redirect('core:order_success')
        elif payment_method == 'ethos':
            return redirect('core:online_payment')

    return render(request, 'core/checkout.html', {'items': items, 'total': total})


def order_success(request):
    return render(request, 'core/order_success.html')


def online_payment(request):
    return render(request, 'core/online_payment.html')


def payment_init(request):
    items, total = cart_totals(request)
    amount_paise = int(total * 100)

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    rp_order = client.order.create({
        'amount': amount_paise,
        'currency': 'INR',
        'payment_capture': 1
    })

    request.session['rp_order_id'] = rp_order['id']

    return render(request, 'core/payment.html', {
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'rp_order_id': rp_order['id'],
        'amount_paise': amount_paise
    })


@csrf_exempt
def payment_verify(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('Invalid method')

    data = json.loads(request.body.decode())
    rp_order_id = request.session.get('rp_order_id')

    order = Order.objects.filter(is_paid=False).order_by('-created_at').first()
    if order:
        order.is_paid = True
        order.save()
        request.session['cart'] = {}
        request.session.modified = True

    return JsonResponse({'status': 'ok'})


def cart_view(request):
    """Example form page for cart (if you want a separate form view)."""
    form = YourForm()
    items, total = cart_totals(request)
    return render(request, 'core/cart_form.html', {
        'form': form,
        'items': items,
        'total': total
    })

def cart_form_view(request):
    # Example: get cart items from session or database
    cart = request.session.get('cart', {})
    items = []  # build your items list here
    total = 0   # calculate total here

    # Handle POST updates
    if request.method == "POST":
        for product_id, qty in request.POST.items():
            if product_id.startswith("quantity_"):
                pid = product_id.replace("quantity_", "")
                cart[pid] = int(qty)
        request.session['cart'] = cart
        return redirect("core:cart_form")

    context = {
        "items": items,
        "total": total,
    }
    return render(request, "core/cart_form.html", context)
from django.shortcuts import render
from core.models import Product  # adjust if your Product model is elsewhere

def review_cart(request):
    cart = request.session.get('cart', {})  # Example: {'1': {'quantity': 2}, '3': {'quantity': 1}}
    items = []
    total = 0

    for product_id, item_data in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            quantity = item_data.get('quantity', 1)
            subtotal = product.price * quantity
            items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
            })
            total += subtotal
        except Product.DoesNotExist:
            continue  # skip missing products

    context = {
        'items': items,
        'total': total,
    }
    return render(request, 'core/review_cart.html', context)  # adjust path if needed

def generate_bill_pdf(request):
    cart = request.session.get('cart', {})
    total = sum(item['price'] * item['quantity'] for item in cart.values())

    template = get_template('core/bill_template.html')
    html = template.render({'cart': cart, 'total': total})

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="FoodRush_Bill.pdf"'
    pisa.CreatePDF(html, dest=response)
    return response