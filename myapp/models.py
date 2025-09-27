from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

import datetime

import os
def get_file_path(request,filename):
    original_filename = filename
    nowTime = datetime.datetime.now().strftime('%Y%m%d%H:%M:%S')
    filename = "%s%s" %(nowTime,original_filename)
    return os.path.join('uploads/',filename)

class Catagory(models.Model):
    slug =  models.CharField(max_length=150,null = False,blank=False);
    name = models.CharField(max_length=150,null=False,blank=False)
    image = models.ImageField(upload_to=get_file_path,null=True,blank=True)
    description = models.TextField(max_length=500,null=False,blank=False)
    status = models.BooleanField(default=False,help_text="0-default,1-Hidden")
    trending = models.BooleanField(default=False,help_text="0-default,1-Trending")
    meta_title = models.CharField(max_length=150,null=False,blank=False)
    meta_keywords = models.CharField(max_length=150,null=False,blank=False)
    meta_description = models.CharField(max_length=150,null=False,blank=False)
    created_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Product(models.Model):
    catagory = models.ForeignKey("Catagory", on_delete=models.CASCADE)
    slug = models.CharField(max_length=150, null=False, blank=False)
    name = models.CharField(max_length=150, null=False, blank=False)
    product_image = models.ImageField(upload_to=get_file_path, null=True, blank=True)
    small_description = models.CharField(max_length=250, null=False, blank=False)
    quantity = models.IntegerField(null=False, blank=False)
    original_price = models.FloatField(null=False, blank=False)
    selling_price = models.FloatField(null=False, blank=False)
    description = models.TextField(max_length=500, null=False, blank=False)
    status = models.BooleanField(default=False, help_text="0-default,1-Hidden")
    trending = models.BooleanField(default=False, help_text="0-default,1-Trending")
    tag = models.CharField(max_length=150, null=False, blank=False)
    meta_title = models.CharField(max_length=150, null=False, blank=False)
    meta_keywords = models.CharField(max_length=150, null=False, blank=False)
    meta_description = models.CharField(max_length=150, null=False, blank=False)
    created_at = models.DateTimeField(auto_now=True)

    def __str__(self):
     return self.name
    


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    ordered_at = models.DateTimeField(default=timezone.now)

    # ✅ নতুন fields
    full_name = models.CharField(max_length=255, default="Anonymous")
    phone = models.CharField(max_length=20, default="0000000000")
    address = models.TextField(default="Not Provided")

    def __str__(self):
        return f"Order #{self.id} - {self.user.username}"

    @property
    def total_price(self):
        return self.product.selling_price * self.quantity if self.product else 0

class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="cart_items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.product.name if self.product else 'Deleted Product'} (x{self.quantity})"

    @property
    def subtotal(self):
        return self.product.selling_price * self.quantity if self.product else 0
    


class WishlistItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"    








# Create your models here.
