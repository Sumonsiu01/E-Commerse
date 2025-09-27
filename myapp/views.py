from django.http import HttpResponse
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib import messages

from .models import *

def home(request):
    return render(request,"myapp/index.html")

def collection(request): # this method is to see the catagory

    catagory = Catagory.objects.filter(status = 0)

    context = {
        'catagory' : catagory
    }
    return render(request,"myapp/collection.html",context)


def collection_detail(request, slug):#this method is for see the all products for a catagory

    if (Catagory.objects.filter(slug = slug,status = 0)):
        products = Product.objects.filter(catagory__slug=slug)  # lowercase field name
        catagory = Catagory.objects.filter(slug = slug).first()
        context = {
            'products': products,
            'category': catagory
        }
        return render(request, 'myapp/product/index.html', context)
    else:
        messages.warning(request, "No such category found") 
        return redirect('collection')
    
def productsview(request, cate_slug, prod_slug): #this method is for product details
    # Check if category exists
    category = get_object_or_404(Catagory, slug=cate_slug, status=0)

    # Try to get product inside that category
    product_qs = Product.objects.filter(slug=prod_slug, status=0, catagory=category)
    
    if product_qs.exists():
        # Get first product if multiple exist
        product = product_qs.first()

        context = {
            'category': category,
            'product': product,
        }
        return render(request, 'myapp/product/view.html', context)
    
    else:
        messages.warning(request, "No such product found under this category")
        return redirect('collection_detail', slug=cate_slug)