from django.urls import path
from . import views
from myapp.controller import authview
urlpatterns = [
    path('', views.home, name='home'),
    path('collection/', views.collection, name='collection'),
    path('collection/<str:slug>/', views.collection_detail, name='collection_detail'),
    path('collections/<str:cate_slug>/<str:prod_slug>',views.productsview,name="productview"),
    path('register/', authview.register, name='register'),
     path('login/', authview.loginpage, name='loginpage'),
     path('logout/', authview.logoutpage, name='logout'),
     path('profile/', authview.profile, name='profile'),
    path('add-to-cart/<int:product_id>/', authview.add_to_cart, name='add_to_cart'),
    path("cart/", authview.view_cart, name="view_cart"),
    path("remove-from-cart/<int:item_id>/", authview.remove_from_cart, name="remove_from_cart"),
    path("place-order/", authview.place_order, name="place_order"),
    path("checkout/", authview.checkout, name="checkout"),
    path('checkout/success/', authview.order_success, name='order_success'),

    path('wishlist/', authview.wishlist_view, name='wishlist'),
    path('wishlist/add/<int:product_id>/', authview.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:item_id>/', authview.remove_from_wishlist, name='remove_from_wishlist'),
    path('settings/', authview.user_settings, name='user_settings'),
    path('search/', authview.search_products, name='search_products'),
    path("contact/", authview.contact, name="contact"),
    path("about/", authview.about, name="about"),

    path("compare/add/<int:product_id>/", authview.add_to_compare, name="add_to_compare"),
    path("compare/remove/<int:product_id>/", authview.remove_from_compare, name="remove_from_compare"),
    path("compare/", authview.compare_view, name="compare"),
]

