

from django.contrib import admin
from .models import Product, Order, OrderItem, Review, Wishlist, Payment


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'category')
    list_editable = ('category',)
    search_fields = ('name',)
    list_filter = ('category',)



@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'name',
        'phone',
        'total_amount',
        'status',
        'created_at'
    )

    list_editable = ('status',)

    search_fields = ('name', 'phone', 'address')
    list_filter = ('created_at', 'status')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product', 'quantity', 'price')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('user__username', 'product__name')
@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'created_at')
    search_fields = ('user__username', 'product__name')
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'order',
        'transaction_id',
        'payment_method',
        'amount',
        'status',
        'created_at'
    )

    list_filter = ('status', 'payment_method')
    search_fields = ('transaction_id',)