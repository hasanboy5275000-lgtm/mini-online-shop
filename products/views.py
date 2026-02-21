from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from functools import wraps
from .models import Product, Category
from .forms import ProductForm

# Admin check decorator
def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != 'admin':
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper

@login_required
@admin_required
def admin_products_list(request):
    products = Product.objects.all().order_by('-created_at')
    categories = Category.objects.all()
    context = {
        'products': products,
        'categories': categories,
    }
    return render(request, 'admin/products_list.html', context)

@login_required
@admin_required
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('admin_products_list')
    else:
        form = ProductForm()
    return render(request, 'admin/product_form.html', {'form': form, 'title': 'Mahsulot qo\'shish'})

@login_required
@admin_required
def product_edit(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('admin_products_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'admin/product_form.html', {'form': form, 'product': product, 'title': 'Mahsulotni tahrirlash'})

@login_required
@admin_required
def product_delete(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        product.delete()
        return redirect('admin_products_list')
    return render(request, 'admin/product_confirm_delete.html', {'product': product})

@login_required
@admin_required
def category_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            Category.objects.create(name=name)
            return redirect('admin_products_list')
    return render(request, 'admin/category_form.html')

@login_required
@admin_required
def category_delete(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        category.delete()
        return redirect('admin_products_list')
    return render(request, 'admin/category_confirm_delete.html', {'category': category})

def home_view(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    selected_category = request.GET.get('category', '')
    search_query = request.GET.get('search', '')
    
    # Kategoriya bo'yicha filter
    if selected_category:
        products = products.filter(category_id=selected_category)
    
    # Search bo'yicha filter (name)
    if search_query:
        products = products.filter(name__icontains=search_query)
    
    context = {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
        'search_query': search_query,
    }
    return render(request, 'products/home.html', context)
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    # O'xshash mahsulotlar (ayna kategoriyada)
    similar_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:5]
    
    context = {
        'product': product,
        'similar_products': similar_products,
    }
    return render(request, 'products/product_detail.html', context)