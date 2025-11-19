from django.shortcuts import get_object_or_404, render,HttpResponse,redirect
from .models import *
from django.contrib import messages
import random
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.utils import timezone
import razorpay
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

# Create your views here.

def login(request):
    
    if request.POST:
        email1=request.POST['email']
        password1=request.POST['password']

        try:
            uid=user.objects.get(email=email1,password=password1)
            request.session['user_id']=uid.id
            request.session['email']=uid.email
            return redirect("home")
        except user.DoesNotExist:
            messages.error(request,"Invalid email or password")
            return render(request, "login.html")

    return render(request, "login.html")

def logout(request):
    request.session['user_id']=None
    request.session['email']=None
    return redirect("login")

def register(request):
    if request.POST:
        name=request.POST['name']
        email=request.POST['email']
        password=request.POST['password']
        confirm=request.POST['confirm']
        if password!=confirm:
           messages.error(request,"Plz Enter A same password...!")
           return render(request, "register.html")
        
        if user.objects.filter(email=email).exists():
            messages.error(request, "Email is already registered!")
            return render(request, "register.html")
    

        user.objects.create(name=name,email=email,password=password)
    
        messages.success(request,"Account created Successfully...")
        return redirect("login")

    return render(request, "register.html")

def home(request):
    return render(request, "home-03.html")

def product(request):
    categories = Product_categories.objects.all()
    products = Product.objects.all()
    
    sort_product = request.GET.get("sort")
    
    if sort_product == "lowtohigh":
        products = products.order_by("price")
    elif sort_product == "hightolow":
        products = products.order_by("-price")
    elif sort_product == "AZ":
        products = products.order_by("name")
    elif sort_product == "ZA":
        products = products.order_by("-name")

    color = request.GET.get("color")
    if color:
        products = products.filter(colors__name__iexact=color)

    category_id=request.GET.get("category")
    if category_id:
        products = products.filter(category_id=category_id)

    search = request.GET.get("q")
    if search:
        products = products.filter(name__icontains=search)

    paginator = Paginator(products, 4)
    page_number = request.GET.get("page", 1)
    pp = paginator.get_page(page_number)
    show_page = paginator.get_elided_page_range(page_number, on_each_side=1, on_ends=1)

    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    
    customer = user.objects.filter(id=user_id).first()
    if not customer:
        return redirect("login")
    wish = Whishlist.objects.filter(user=customer).first()
    if wish:
        whish_list = WhishItem.objects.filter(whis=wish).values_list("product_id", flat=True)

    con={"categories":categories, 'products':products, "pp":pp, "show_page":show_page, "whish_list":whish_list,}
    return render(request, "product.html",con)

def whish_list(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    customer = user.objects.filter(id=user_id).first()
    if not customer:
        return redirect("login")

    wish = Whishlist.objects.filter(user=customer).first()
    if not wish:
        wish = Whishlist.objects.create(user=customer)
        
    items = WhishItem.objects.filter(whis=wish)

    context = {
        "wish": wish,
        "items": items,
    }
    return render(request, "whish-list.html",context)

def add_whish(request, product_id):
    if request.method == "POST":
        user_id = request.session.get("user_id")
        if not user_id:
            return redirect("login")
        
        customer = user.objects.filter(id=user_id).first()
        if not customer:
            return redirect("login")
        
        wish = Whishlist.objects.filter(user=customer).first()
        if not wish:
            wish = Whishlist.objects.create(user=customer)

        product = Product.objects.filter(id=product_id).first()
        if not product:
            product = Product.objects.get(id=product_id)

        exists = WhishItem.objects.filter(whis=wish, product=product).first()
        if not exists:
            WhishItem.objects.create(whis=wish, product=product)
        else:
            WhishItem.objects.filter(whis=wish, product=product).delete()

    return redirect("product")


def remove_wish(request,id):
    wish_id = WhishItem.objects.get(id=id)
    wish_id.delete()
    
    return redirect("whish_list")
    


def productdetail(request,id):
    product = get_object_or_404(Product, id=id)
    category_id=request.GET.get("category")
    categories = Product_categories.objects.all()
    products = Product.objects.all()

    if category_id:
        products = products.filter(category_id=category_id)

    con={"categories":categories, 'products':products, "product": product}
    return render(request, "product-detail.html",con)

def shopingcart(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    users = user.objects.filter(id=user_id)
    if not users.exists():
        return redirect("login")
    customer = users.first()

    carts = Cart.objects.filter(user=customer)
    if carts.exists():
        cart = carts.first()
    else:
        cart = Cart.objects.create(user=customer)

    items = CartItem.objects.filter(cart=cart)

    global total
    total = sum(item.total_price() for item in items)

    discount = 0
    final_total = total
    applied_coupon = None

    coupon_code = request.session.get("applied_coupon")
    if coupon_code:
        coupon = Coupon.objects.filter(coupon_code=coupon_code).first()
        if coupon:
            discount = coupon.discount
            final_total = total - discount
            applied_coupon = coupon

       
    context = {
        "cart": cart,
        "items": items,
        "total": total,
        "discount": discount,
        "final_total": final_total,
        "applied_coupon": applied_coupon,
    }

    return render(request, "shoping-cart.html", context)

def applye_coupon(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    uid = user.objects.get(email=request.session['email'])

    if request.method == "POST":
        code = request.POST.get("code")
        if not code:
            messages.error(request, "Please enter a coupon code.")
            return redirect("shopingcart")

        coupon = Coupon.objects.filter(coupon_code=code).first()
        if not coupon:
            messages.error(request, "Invalid coupon code.")
            return redirect("shopingcart")
        
        if coupon.expiry_time and coupon.expiry_time < timezone.now():
            messages.error(request, "This coupon has expired.")
            return redirect("shopingcart")

        if User_coupon.objects.filter(user_id=uid, coupon_id=coupon, used=True).exists():
            messages.info(request, "You have already used this coupon.")
            return redirect("shopingcart")
        
        User_coupon.objects.create(user_id=uid, coupon_id=coupon, used=True)
        request.session["applied_coupon"] = coupon.coupon_code
        request.session["discount"] = coupon.discount

        messages.success(request, f"Coupon '{coupon.coupon_code}' applied successfully!")
        return redirect("shopingcart")

    return render(request, "shoping-cart.html")



def add_to_cart(request, product_id):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    
    customer = user.objects.filter(id=user_id).first()
    if not customer:
        return redirect("login")

    cart = Cart.objects.filter(user=customer).first()
    if not cart:
        cart = Cart.objects.create(user=customer)

    product_obj = Product.objects.get(id=product_id)

    if request.method == "POST":
        quantity = int(request.POST.get("quantity", 1))

        cart_item = CartItem.objects.filter(cart=cart, product=product_obj).first()
        if cart_item:
            cart_item.quantity += quantity
            cart_item.save()
        else:
            CartItem.objects.create(cart=cart, product=product_obj, quantity=quantity)

    action = request.GET.get("action")
    if action:
        cart_item = CartItem.objects.filter(cart=cart, product=product_obj).first()
        if cart_item:
            if action == "increase":
                cart_item.quantity += 1
                cart_item.save()
            elif action == "decrease":
                if cart_item.quantity > 1:
                    cart_item.quantity -= 1
                    cart_item.save()
                else:
                    cart_item.delete()
        return redirect("shopingcart")

    
    return redirect("product")

def ordersuccess(request):
    return render(request, "order_success.html")

def checkout(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    customer = user.objects.filter(id=user_id).first()
    if not customer:
        return redirect("login")

    cart, _ = Cart.objects.get_or_create(user=customer)
    items = CartItem.objects.filter(cart=cart)

    # calculate total
    total = sum(item.product.price * item.quantity for item in items)

    # default values
    disc_total = total

    if request.method == "POST":
        # discount value if passed
        disc_val = request.POST.get("disc_val")
        if disc_val:
            disc_total = float(disc_val)

        # payment option
        payment_method = request.POST.get("payment")

        # customer info
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        phone = request.POST.get("phone")
        address = request.POST.get("address")
        city = request.POST.get("city")
        state = request.POST.get("state")
        zip_code = request.POST.get("zip")
        country = request.POST.get("country")

        # only place order if COD is selected
        if payment_method == "cod":
            order = Order.objects.create(
                user=customer,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                address=address,
                city=city,
                state=state,
                zip=zip_code,
                country=country,
                total_amount=disc_total,
                payment_method="Cash on Delivery",  # optional field if exists
                status="Pending"  # optional, if your model has it
            )

            CartItem.objects.filter(cart=cart).delete()
            del request.session["applied_coupon"]

            return redirect("ordersuccess")
        
        # only place order if CARD/UPI is selected
        elif payment_method == "card":
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

            razorpay_order = client.order.create({
                "amount" :int(disc_total * 100),
                "currency": "INR",
                "payment_capture":"1"
            })

            if "check_data" not in request.session:
                request.session["check_data"] = {}

            request.session["check_data"]["razorpay_order_id"] = razorpay_order["id"]
            request.session.modified = True

            if razorpay_order:
                order = Order.objects.create(
                user=customer,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                address=address,
                city=city,
                state=state,
                zip=zip_code,
                country=country,
                total_amount=disc_total,
                payment_method="Online Payment",  # optional field if exists
                status="Pending"  # optional, if your model has it
            )

            CartItem.objects.filter(cart=cart).delete()
            if "applied_coupon" in request.session:
                del request.session["applied_coupon"]

            return render(request, "check-out.html", {
                "cart": cart,
                "items": items,
                "total": total,
                "disc_total": disc_total,
                "razorpay_order_id": razorpay_order["id"],
                "razorpay_key": settings.RAZORPAY_KEY_ID,
                "amount": disc_total,
                "currency": "INR",
                "first_name": first_name,
                "last_name": last_name,
                "phone": phone,
                "address": address,
                "city": city,
                "state": state,
                "zip": zip_code,
                "country": country,
            })

    context = {
        "cart": cart,
        "items": items,
        "total": total,
        "disc_total": disc_total,
    }
    return render(request, "check-out.html", context)

    


def blog(request):
    return render(request, "blog.html")

def blogdetail(request):
    return render(request, "blog-detail.html")

def about(request):
    return render(request, "about.html")

def contact(request):
    return render(request, "contact.html")


def profile(request):
    uid = request.session.get("user_id")
    
    p_user = user.objects.filter(id=uid).first()
    if not p_user:
        return redirect("login")

    context = {"p_name": p_user.name,"p_email": p_user.email,}
    return render(request, "profile.html", context)

def forgot(request):
    if request.method == "POST":
        email = request.POST.get('email')
        otp = random.randint(1000, 9999)
        try:
            user1 = user.objects.get(email=email)
            user1.otp = otp
            user1.save()
            send_mail(
                "OTP Verification",
                f"Your OTP is: {otp} Do not shear Your OneTimePassword",
                'bhagvanidaya@gmail.com',
                [email],)
            
            return render(request, "chang_pasword.html", {"email": email})
        except user.DoesNotExist:
            return render(request, "forget.html")
        except :
            er = {"msg":"This Email is not registered"}
            return render(request, "forgot_password.html",er)

    return render(request, "forgot_password.html")


def changpassword(request):
    if request.method == "POST":
        email = request.POST['email']
        otp_ = request.POST['otp']
        new_password = request.POST['new_password']
        confirmpassword = request.POST['confirmpassword']
        try:
            check_user=user.objects.get(email=email)
        except user.DoesNotExist:
            messages.error(request, "Member does not exist")
            return render(request, 'forgot_password.html')
        else:
            if str(check_user.otp) == str(otp_) :
                if new_password==confirmpassword:
                    check_user.email=email
                    check_user.password=new_password
                    check_user.save()
                    messages.success(request, "Your password Changed.")
                    return redirect('login')
                else:
                    context = {'email':email}
                    messages.error(request, "new password and confirm password doesn't match")
                    return render(request, 'chang_pasword.html', context)
            else:
                context = {'email':email}
                messages.error(request, "Invalid OTP")
                return render(request, 'chang_pasword.html', context)

    return render(request, "chang_pasword.html")