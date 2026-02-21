from django.db import models
from django.conf import settings
from products.models import Product

class DeliveryOption(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    days = models.IntegerField(help_text="Yetkazib berish kunlari")
    
    def __str__(self):
        return f"{self.name} - {self.price} so'm ({self.days} kun)"
    
    class Meta:
        ordering = ['price']

class DiscountCode(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount_percent = models.IntegerField(default=0, help_text="Foiz")
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="So'm")
    is_active = models.BooleanField(default=True)
    max_uses = models.IntegerField(null=True, blank=True)
    used_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        if self.discount_percent > 0:
            return f"{self.code} - {self.discount_percent}% chegirma"
        return f"{self.code} - {self.discount_amount} so'm chegirma"
    
    def is_valid(self):
        if not self.is_active:
            return False
        if self.max_uses and self.used_count >= self.max_uses:
            return False
        return True

class Cart(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE) 
    is_active = models.BooleanField(default=True) 
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']

    def total_price(self):
        return sum(item.total for item in self.items.all())
    
    def get_subtotal(self):
        return self.total_price()
    
    def get_item_count(self):
        return sum(item.quantity for item in self.items.all())

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)

    def save(self, *args, **kwargs):
        self.total = self.price * self.quantity
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

class Order(models.Model):
    ORDER_STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),
        ('confirmed', 'Tasdiqlandi'),
        ('shipped', "Yuborildi"),
        ('delivered', 'Yetkildi'),
        ('cancelled', 'Bekor qilindi'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    cart = models.OneToOneField(Cart, on_delete=models.CASCADE)
    
    # Mahsulot va narxlar
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    discount_code = models.ForeignKey(DiscountCode, null=True, blank=True, on_delete=models.SET_NULL)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    delivery_option = models.ForeignKey(DeliveryOption, null=True, blank=True, on_delete=models.SET_NULL)
    shipping_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Yo'naltirish ma'lumotlari
    customer_name = models.CharField(max_length=100)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=20)
    delivery_address = models.TextField()
    
    # Status
    status = models.CharField(max_length=20, choices=ORDER_STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order #{self.id} - {self.user.username}"
    
    def calculate_total(self):
        subtotal = self.subtotal
        total = subtotal - self.discount_amount + self.shipping_cost + self.tax
        return max(total, 0)