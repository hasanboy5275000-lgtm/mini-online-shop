from django.contrib import admin
from .models import Cart, CartItem, Order, DiscountCode, DeliveryOption

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'is_active', 'created_at', 'get_item_count', 'get_total')
    list_filter = ('is_active', 'created_at')
    search_fields = ('user__username',)
    readonly_fields = ('created_at',)
    
    def get_item_count(self, obj):
        return obj.get_item_count()
    get_item_count.short_description = "Mahsulot soni"
    
    def get_total(self, obj):
        return f"{obj.total_price()} so'm"
    get_total.short_description = "Jami narx"

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'cart', 'product', 'quantity', 'price', 'total')
    list_filter = ('cart__user',)
    search_fields = ('product__name', 'cart__user__username')
    readonly_fields = ('total',)

@admin.register(DeliveryOption)
class DeliveryOptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'days')
    list_filter = ('price', 'days')
    search_fields = ('name',)

@admin.register(DiscountCode)
class DiscountCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'get_discount_text', 'is_active', 'used_count', 'max_uses')
    list_filter = ('is_active', 'created_at')
    search_fields = ('code',)
    readonly_fields = ('used_count', 'created_at')
    
    def get_discount_text(self, obj):
        if obj.discount_percent > 0:
            return f"{obj.discount_percent}% chegirma"
        return f"{obj.discount_amount} so'm chegirma"
    get_discount_text.short_description = "Chegirma"

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'customer_name', 'status', 'total_price', 'created_at')
    list_filter = ('status', 'created_at', 'user')
    search_fields = ('customer_name', 'customer_email', 'customer_phone', 'user__username')
    readonly_fields = ('created_at', 'updated_at', 'subtotal', 'total_price')
    
    fieldsets = (
        ('Buyurtma Ma\'lumotlari', {
            'fields': ('user', 'cart', 'status', 'created_at', 'updated_at')
        }),
        ('Mijoz Ma\'lumotlari', {
            'fields': ('customer_name', 'customer_email', 'customer_phone', 'delivery_address')
        }),
        ('Narx Hisoblash', {
            'fields': ('subtotal', 'discount_code', 'discount_amount', 'delivery_option', 'shipping_cost', 'tax', 'total_price')
        }),
        ('Qo\'shimchalar', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
    )

