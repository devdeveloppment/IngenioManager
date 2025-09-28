from dataclasses import fields
from django.forms import ModelForm
from .models import Categorie, Ingenieur, Projet, Client

from django.contrib.auth.forms import UserCreationForm, forms
from django.contrib.auth.models import User


class CategorieForm(ModelForm):
    class Meta:
        model = Categorie
        fields = "__all__"

class IngenieurForm(ModelForm):
    class Meta:
        model = Ingenieur
        fields = "__all__"


class ClientForm(ModelForm):
    class Meta:
        model = Client
        fields = "__all__"
        
          
class CustomUserCreationForm(UserCreationForm):
    password1 = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )
    password2 = forms.CharField(
        label="Password confirmation",
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        strip=False,
    )
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "password1", "password2")

class ProjetForm(ModelForm):
    class Meta:
        model = Projet
        fields = "__all__"        
