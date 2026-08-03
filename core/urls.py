from django.urls import path
from .views import generate_bill_pdf
from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("products/", views.all_products, name="all_products"),
    path("category/<slug:slug>/", views.category_products, name="category_products"),
     path('search/', views.search, name='search'),
    path("product/<slug:slug>/", views.product_detail, name="product_detail"),
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart_add"),
    path("cart/remove/<int:product_id>/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
   path('order/success/', views.order_success, name='order_success'),
   path('payment/ethos/', views.online_payment, name='online_payment'),
   path('cart/', views.cart_form_view, name='cart_form'),
   path('review-cart/', views.review_cart, name='review_cart'),
   path('download-bill/', generate_bill_pdf, name='download_bill'),


]
