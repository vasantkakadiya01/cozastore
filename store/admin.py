from django.contrib import admin
from .models import *
# Register your models here.


admin.site.register(user)
admin.site.register(Product_categories)
admin.site.register(Product)
admin.site.register(Color)
admin.site.register(WhishItem)
admin.site.register(Coupon)
admin.site.register(User_coupon)
admin.site.register(Order)