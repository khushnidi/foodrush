# core/utils.py
from decimal import Decimal
from .models import Product

def get_cart(request):
    return request.session.get('cart', {})

def save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True

def cart_totals(request):
    cart = request.session.get('cart', {})
    items = []
    total = Decimal('0.00')

    for pid, data in cart.items():
        # 🔐 Skip if data is not a dictionary
        if not isinstance(data, dict):
            continue

        try:
            product = Product.objects.get(id=pid)
        except Product.DoesNotExist:
            continue

        quantity = data['quantity']
        price = Decimal(str(data['price']))
        subtotal = price * quantity
        total += subtotal

        items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

    return items, total

