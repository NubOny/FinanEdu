from django import forms
from .models import Perfil
from django.contrib.auth.models import User

class PerfilForm(forms.ModelForm):
    class Meta:
        model = Perfil
        fields = ["avatar"]
        widgets = {
            "avatar": forms.FileInput(attrs={'class': 'input-file'})
            }

class NomeForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username"]

        widgets = {
            "username": forms.TextInput(attrs={'class': 'text-input'})
        }
