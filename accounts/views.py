# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages

def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("accounts:signup")
        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        return redirect("core:home")
    return render(request, "accounts/signup.html")

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("core:home")
        messages.error(request, "Invalid credentials.")
    return render(request, "accounts/login.html",context={})

def logout_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None and user == request.user:
            logout(request)
            messages.success(request, "You have been logged out successfully.")
            return redirect("core:home")
        else:
            messages.error(request, "Invalid credentials. Please try again.")

    return render(request, "accounts/logout.html", {"username": request.user.username})

