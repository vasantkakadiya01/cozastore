from django.db import models

# Create your models here.

class user(models.Model):
    name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    password = models.CharField()
    otp = models.IntegerField(default=0)

    def __str__(self):
        return self.name

class Product_categories(models.Model):
    categories = models.CharField(max_length=50, unique=True)
    def __str__(self):
        return self.categories

class Color(models.Model):
    name = models.CharField(max_length=50)

    def get_color(self):
        return self.name
    
    def __str__(self):
        return self.name

class Product(models.Model):
    category = models.ForeignKey(Product_categories, on_delete=models.CASCADE, related_name="products")
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="images/",blank=True, null=True)
    colors = models.ManyToManyField(Color, related_name="products", blank=True)

    def __str__(self):
        return self.name
    
class Cart(models.Model):
    user = models.OneToOneField(user, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart of {self.user}"
    
class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveBigIntegerField(default=1)

    def total_price(self):
        return self.product.price * self.quantity
    
class Whishlist(models.Model):
    user = models.OneToOneField(user, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

class WhishItem(models.Model):
    whis = models.ForeignKey(Whishlist, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)

class Coupon(models.Model):
    coupon_code=models.CharField(max_length=50,blank=True,null=True, unique=True)
    discount=models.IntegerField()
    expiry_time = models.DateTimeField(blank=True,null=True)

    # def __str__(self):
    #     return self.coupon_code

class User_coupon(models.Model):
    user_id=models.ForeignKey(user,max_length=60,on_delete=models.CASCADE,blank=True,null=True)
    coupon_id=models.ForeignKey(Coupon,max_length=60,on_delete=models.CASCADE,blank=True,null=True)
    used=models.BooleanField(default=False)  # coupon expire one time use
    


    # def __str__(self):
    #     return f"{self.user.email} - {self.coupon.coupon_code}"
    
class Order (models.Model):
    user = models.ForeignKey(user, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone = models.CharField(max_length=10)
    address = models.TextField()
    city = models.CharField(max_length=50)
    state = models.CharField(max_length=50)
    zip = models.CharField(max_length=50)
    country = models.CharField(max_length=50)

    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    payment_method = models.CharField(max_length=50, default="COD")
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    
    status = models.CharField(max_length=50, default="Pending" )

    created_at = models.DateTimeField(auto_now_add=True)