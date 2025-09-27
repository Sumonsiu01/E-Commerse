from django.contrib import admin

from .models import *
""" * ei sign dea mane .models er sobaike import kora hocche. ha ha this is a shortcut """
from .models import Order, CartItem

admin.site.register(Catagory)
admin.site.register(Product)

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'quantity', 'full_name', 'phone', 'ordered_at')
    list_filter = ('ordered_at',)
    search_fields = ('user__username', 'product__name', 'full_name', 'phone')

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'quantity', 'added_at')
    list_filter = ('added_at',)
    search_fields = ('user__username', 'product__name')

# Register your models here.
