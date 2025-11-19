"""
URL configuration for luxelane project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from .import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path("product", views.product, name="product"),
    path('shopingcart', views.shopingcart, name='shopingcart'),
    path('blog', views.blog, name='blog'),
    path('contact', views.contact, name='contact'),
    path('about', views.about, name='about'),
    path('blogdetail', views.blogdetail, name='blogdetail'),
    path('productdetail/<int:id>', views.productdetail, name='productdetail'),
    path('register', views.register, name='register'),
    path('login', views.login, name='login'),
    path('logout', views.logout, name='logout'),
    path('profile', views.profile, name='profile'),
    path('forgot', views.forgot, name='forgot'),
    path('whish_list', views.whish_list, name='whish_list'),
    path('applye_coupon', views.applye_coupon, name='applye_coupon'),
    path('remove_wish/<int:id>/', views.remove_wish, name='remove_wish'),
    path('changpassword', views.changpassword, name='changpassword'),
    path("add_to_cart/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("add_whish/<int:product_id>/", views.add_whish, name="add_whish"),
    path("checkout", views.checkout, name="checkout"),
    path("ordersuccess/", views.ordersuccess, name="ordersuccess")
]
