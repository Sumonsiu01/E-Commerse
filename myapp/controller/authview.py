from django.http import HttpResponse
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib import messages
from myapp.forms import CustomUserForm
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from myapp.models import Order, CartItem
from myapp.models import Product, CartItem
from django.utils import timezone
from myapp.forms import CheckoutForm
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.db.models import Q

from myapp.models import WishlistItem



def register(request):

  form = CustomUserForm()

  if request.method == "POST":
    form = CustomUserForm(request.POST)
    if form.is_valid():
      form.save()
      messages.success(request,"Registered Succesfully Login to Continue")
      return redirect('loginpage')

  context = {'form':form}

  return render(request,"myapp/auth/register.html",context)


def loginpage(request):
    next_url = request.GET.get('next')  # next parameter নেব

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                if next_url:
                    return redirect(next_url)   # next থাকলে ওখানে নিয়ে যাবে
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password")
        else:
            messages.error(request, "Invalid username or password")
    else:
        form = AuthenticationForm()
    return render(request, "myapp/auth/login.html", {"form": form})


def logoutpage(request):
    """
    Logs out the current user and redirects to login page with a success message.
    """
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('home')

@login_required
def profile(request):
    user = request.user
    orders = Order.objects.filter(user=user).order_by('-ordered_at')
    cart_items = CartItem.objects.filter(user=user).order_by('-added_at')
    wishlist_items = WishlistItem.objects.filter(user=user).order_by('-added_at')  # <-- added

    context = {
        'orders': orders,
        'cart_items': cart_items,
        'wishlist_items': wishlist_items,   # <-- pass to template
    }
    return render(request, 'myapp/auth/profile.html', context)



##@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get("quantity", 1))

    # যদি user authenticated থাকে, তার কার্টে রাখব
    if request.user.is_authenticated:
        cart_item, created = CartItem.objects.get_or_create(
            user=request.user,
            product=product,
            defaults={"quantity": quantity},
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        messages.success(request, f"{product.name} added to your cart!")
    else:
        # guest ইউজারের জন্য session ভিত্তিক cart ব্যবহার করা যেতে পারে
        cart = request.session.get('cart', {})
        cart[str(product.id)] = cart.get(str(product.id), 0) + quantity
        request.session['cart'] = cart
        messages.success(request, f"{product.name} added to your cart (temporary). Login to checkout!")

    return redirect("view_cart")


@login_required
def view_cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total = sum(item.subtotal for item in cart_items)

    return render(request, "myapp/product/cart.html", {
        "cart_items": cart_items,
        "total": total
    })


@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
    cart_item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect("view_cart")


@login_required
def place_order(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if not cart_items:
        messages.error(request, "Your cart is empty!")
        return redirect("view_cart")

    for item in cart_items:
        Order.objects.create(
            user=request.user,
            product=item.product,
            quantity=item.quantity,
            ordered_at=timezone.now()
        )
    cart_items.delete()

    messages.success(request, "Order placed successfully!")
    return redirect("view_cart")



@login_required
def checkout(request):
    user = request.user
    cart_items = CartItem.objects.filter(user=user)
    
    if request.method == 'POST':
        # Update quantities first
        for item in cart_items:
            qty = request.POST.get(f'quantity_{item.id}')
            if qty:
                item.quantity = int(qty)
                item.save()

        # তারপর form validation + order create
        form = CheckoutForm(request.POST)
        if form.is_valid():
            full_name = form.cleaned_data['full_name']
            phone = form.cleaned_data['phone']
            address = form.cleaned_data['address']

            for item in cart_items:
                Order.objects.create(
                    user=user,
                    product=item.product,
                    quantity=item.quantity,
                    full_name=full_name,
                    phone=phone,
                    address=address
                )
            cart_items.delete()
            messages.success(request, "Order placed successfully!")
            return redirect('order_success')
    else:
        form = CheckoutForm()

    # recalculate total
    total = sum([item.product.selling_price * item.quantity for item in cart_items])

    context = {'form': form, 'cart_items': cart_items, 'total': total}
    return render(request, 'myapp/product/checkout.html', context)




def order_success(request):
    return render(request, 'myapp/product/order_success.html')


@login_required
def wishlist_view(request):
    wishlist_items = WishlistItem.objects.filter(user=request.user)
    context = {'wishlist_items': wishlist_items}
    return render(request, 'myapp/product/wishlist.html', context)

@login_required
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist_item, created = WishlistItem.objects.get_or_create(
        user=request.user,
        product=product
    )
    if created:
        messages.success(request, f"{product.name} added to your wishlist!")
    else:
        messages.info(request, f"{product.name} is already in your wishlist.")
    return redirect('wishlist')

@login_required
def remove_from_wishlist(request, item_id):
    wishlist_item = get_object_or_404(WishlistItem, id=item_id, user=request.user)
    wishlist_item.delete()
    messages.success(request, "Item removed from your wishlist.")
    return redirect('wishlist')




@login_required
def user_settings(request):
    user = request.user

    # Password form
    password_form = PasswordChangeForm(user)

    if request.method == "POST":
        # যদি profile update হয়
        if 'full_name' in request.POST:
            full_name = request.POST.get('full_name')
            email = request.POST.get('email')

            # Update user
            user.first_name = full_name  # বা চাইলে split করে first_name, last_name করতে পারো
            user.email = email
            user.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('user_settings')

        # যদি password update হয়
        password_form = PasswordChangeForm(user, request.POST)
        if password_form.is_valid():
            user = password_form.save()
            update_session_auth_hash(request, user)  # login maintain রাখবে
            messages.success(request, "Password updated successfully!")
            return redirect('user_settings')
        else:
            messages.error(request, "Please correct the errors below.")

    context = {
        'password_form': password_form,
    }
    return render(request, 'myapp/auth/settings.html', context)


def search_products(request):
    query = request.GET.get('query', '').strip()  # clean input
    products = Product.objects.filter(
        Q(name__icontains=query) | 
        Q(description__icontains=query) | 
        Q(catagory__name__icontains=query)  # spelling corrected
    )

    return render(request, 'myapp/product/search_results.html', {
        'products': products,
        'query': query
    })


def contact(request):
    return render(request, "myapp/product/contact.html")
def about(request):
    return render(request, "myapp/product/about.html")


def add_to_compare(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    compare_list = request.session.get("compare_list", [])
    if product_id not in compare_list:
        compare_list.append(product_id)
    request.session["compare_list"] = compare_list
    return redirect(request.META.get("HTTP_REFERER", "home"))

def remove_from_compare(request, product_id):
    compare_list = request.session.get("compare_list", [])
    if product_id in compare_list:
        compare_list.remove(product_id)
    request.session["compare_list"] = compare_list
    return redirect("compare")

def compare_view(request):
    compare_list = request.session.get("compare_list", [])
    products = Product.objects.filter(id__in=compare_list)
    return render(request, "myapp/product/compare.html", {"products": products})