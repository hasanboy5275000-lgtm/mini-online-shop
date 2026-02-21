from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User

class UserRegisterForm(UserCreationForm):
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not username:
            raise forms.ValidationError('Foydalanuvchi nomi kerak!')
        return username
    
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)

class AdminRegisterForm(UserCreationForm):
    """Admin ro'yxatdan o'tish uchun special form"""
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not username:
            raise forms.ValidationError('Foydalanuvchi nomi kerak!')
        return username
    
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",) 