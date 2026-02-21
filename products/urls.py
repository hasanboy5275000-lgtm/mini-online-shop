from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    
    # Admin URLs
    path('admin/products/', views.admin_products_list, name='admin_products_list'),
    path('admin/products/add/', views.product_create, name='product_create'),
    path('admin/products/<int:product_id>/edit/', views.product_edit, name='product_edit'),
    path('admin/products/<int:product_id>/delete/', views.product_delete, name='product_delete'),
    
    # Category URLs
    path('admin/categories/add/', views.category_add, name='category_add'),
    path('admin/categories/<int:category_id>/delete/', views.category_delete, name='category_delete'),
]