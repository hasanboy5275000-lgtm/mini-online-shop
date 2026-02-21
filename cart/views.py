from decimal import Decimal
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Cart, CartItem, Order

@login_required
def cart_detail(request):
    """Savat ko'rinishi"""
    try:
        cart = Cart.objects.get(user=request.user, is_active=True)
    except Cart.DoesNotExist:
        cart = None
    
    # Foydalanuvchining buyurtmalari
    all_orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'cart': cart,
        'orders': all_orders,
    }
    return render(request, 'cart/cart_detail.html', context)

@login_required
def checkout(request):
    """Sodda checkout forma"""
    try:
        cart = Cart.objects.get(user=request.user, is_active=True)
    except Cart.DoesNotExist:
        return redirect('home')
    
    if not cart.items.exists():
        return redirect('cart_detail')
    
    if request.method == 'POST':
        customer_name = request.POST.get('customer_name', '')
        customer_phone = request.POST.get('customer_phone', '')
        delivery_address = request.POST.get('delivery_address', '')
        
        if not all([customer_name, customer_phone, delivery_address]):
            return render(request, 'cart/checkout.html', {
                'cart': cart,
                'error': 'Barcha maydonlarni to\'ldiring!'
            })
        
        # Order yaratish
        total_price = cart.total_price()
        
        order = Order.objects.create(
            user=request.user,
            cart=cart,
            subtotal=total_price,
            total_price=total_price,
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=request.user.email,
            delivery_address=delivery_address,
            status='pending'
        )
        
        # Cart deactivate qilish
        cart.is_active = False
        cart.save()
        
        # Yangi cart yaratish
        Cart.objects.get_or_create(user=request.user, is_active=True)
        
        return redirect('order_success', order_id=order.id)
    
    return render(request, 'cart/checkout.html', {'cart': cart})

@login_required
def order_success(request, order_id):
    """Buyurtma tasdiqlanish"""
    try:
        order = Order.objects.get(id=order_id, user=request.user)
    except Order.DoesNotExist:
        return redirect('home')
    
    return render(request, 'cart/success.html', {'order': order})

@login_required
def order_history(request):
    """Buyurtmalar tarixi"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'cart/order_history.html', {'orders': orders})

@login_required
def order_detail(request, order_id):
    """Buyurtma tafsilotlari"""
    try:
        order = Order.objects.get(id=order_id, user=request.user)
    except Order.DoesNotExist:
        return redirect('cart_detail')
    
    return render(request, 'cart/order_detail.html', {'order': order})

@login_required
@require_POST
def remove_from_cart(request, item_id):
    """Savat'dan o'chirish"""
    item = get_object_or_404(CartItem, id=item_id)
    
    if item.cart.user == request.user:
        item.delete()
    
    return redirect('cart_detail')

@login_required
@require_POST
def update_cart_item_quantity(request, item_id):
    """Miqdor o'zgartirich"""
    item = get_object_or_404(CartItem, id=item_id)
    
    if item.cart.user != request.user:
        return redirect('cart_detail')
    
    quantity = request.POST.get('quantity', 1)
    try:
        quantity = int(quantity)
        if quantity > 0:
            item.quantity = quantity
            item.save()
        elif quantity == 0:
            item.delete()
    except (ValueError, TypeError):
        pass
    
    return redirect('cart_detail')

@login_required
def add_to_cart(request, product_id):
    """Savatchaga qo'shish"""
    product = get_object_or_404(product, id=product_id)
    cart, _ = Cart.objects.get_or_create(user=request.user, is_active=True)
    
    item, created = CartItem.objects.get_or_create(
        cart=cart, product=product, 
        defaults={'price': product.price}
    )
    
    if not created:
        item.quantity += 1
        item.save()
    
    return redirect('cart_detail')
