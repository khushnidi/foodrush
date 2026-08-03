# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from core.models import Category, Product
from core.models import Product

def product_list(request):
    products = Product.objects.all()
    return render(request, 'dashboard/product_list.html', {'products': products})


def is_staff_user(user):
    return user.is_authenticated and user.is_staff

def admin_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user and user.is_staff:
            login(request, user)
            return redirect("dashboard:home")
        messages.error(request, "Invalid staff credentials.")
    return render(request, "dashboard/login.html")

def admin_signup(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("dashboard:signup")
        user = User.objects.create_user(username=username, email=email, password=password)
        user.is_staff = True
        user.save()
        login(request, user)
        return redirect("dashboard:home")
    return render(request, "dashboard/signup.html")

@user_passes_test(is_staff_user, login_url="dashboard:login")
def dashboard_home(request):
    products = Product.objects.filter(category__name="Home")
    stats = {
        "categories": Category.objects.count(),
        "products": Product.objects.count(),
    }
    return render(request, "dashboard/home.html", {"stats": stats,'products': products})


def product_list(request):
    products = Product.objects.all()
    return render(request, 'dashboard/product_list.html', {'products': products})


@user_passes_test(is_staff_user, login_url="dashboard:login")
def category_list(request):
    categories = Category.objects.all()
    return render(request, "dashboard/category_list.html", {"categories": categories})

@user_passes_test(is_staff_user, login_url="dashboard:login")
def category_create(request):
    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description", "")
        Category.objects.create(name=name, description=description, is_active=True)
        return redirect("dashboard:category_list")
    return render(request, "dashboard/category_form.html")

@user_passes_test(is_staff_user, login_url="dashboard:login")
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        category.name = request.POST.get("name")
        category.description = request.POST.get("description", "")
        category.is_active = bool(request.POST.get("is_active"))
        category.save()
        return redirect("dashboard:category_list")
    return render(request, "dashboard/category_form.html", {"category": category})

@user_passes_test(is_staff_user, login_url="dashboard:login")
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    category.delete()
    return redirect("dashboard:category_list")

@user_passes_test(is_staff_user, login_url="dashboard:login")
def product_list(request):
    products = Product.objects.select_related("category").all()
    return render(request, "dashboard/product_list.html", {"products": products})

@user_passes_test(is_staff_user, login_url="dashboard:login")
def product_create(request):
    categories = Category.objects.all()
    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        quantity = request.POST.get("quantity")
        category_id = request.POST.get("category")
        description = request.POST.get("description")
        photo = request.FILES.get("photo")
        featured = bool(request.POST.get("featured"))
        Product.objects.create(
            name=name, price=price, quantity=quantity,
            category_id=category_id, description=description,
            photo=photo, featured=featured, is_active=True
        )
        return redirect("dashboard:product_list")
    return render(request, "dashboard/product_form.html", {"categories": categories})

@user_passes_test(is_staff_user, login_url="dashboard:login")
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    categories = Category.objects.all()
    if request.method == "POST":
        product.name = request.POST.get("name")
        product.price = request.POST.get("price")
        product.quantity = request.POST.get("quantity")
        product.category_id = request.POST.get("category")
        product.description = request.POST.get("description")
        photo = request.FILES.get("photo")
        product.featured = bool(request.POST.get("featured"))
        product.is_active = bool(request.POST.get("is_active"))
        if photo:
            product.photo = photo
        product.save()
        return redirect("dashboard:product_list")
    return render(request, "dashboard/product_form.html", {"product": product, "categories": categories})

@user_passes_test(is_staff_user, login_url="dashboard:login")
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    return redirect("dashboard:product_list")
