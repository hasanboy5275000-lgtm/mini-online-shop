from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100) 
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Kategoriyalar'

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=12, decimal_places=2) 
    image = models.ImageField(upload_to='products/') 
    description = models.TextField() 
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products') 
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Mahsulotlar'

    def __str__(self):
        return self.name