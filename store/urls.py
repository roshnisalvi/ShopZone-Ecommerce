
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),

    path('add-to-cart/<int:product_id>/',
         views.add_to_cart, name='add_to_cart'),

    path('cart/',
         views.cart, name='cart'),

    path('remove-from-cart/<int:product_id>/',
         views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('product/<int:product_id>/',
     views.product_detail, name='product_detail'),
     path(
    'product/<int:product_id>/review/',
    views.add_review,
    name='add_review'),
    path('wishlist/',views.wishlist,name='wishlist'),

    path('add-to-wishlist/<int:product_id>/',views.add_to_wishlist, name='add_to_wishlist'),
    path('payment/<int:order_id>/', views.payment, name='payment'),
]
