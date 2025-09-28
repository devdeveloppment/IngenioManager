from django.contrib import admin
from .models import Categorie, Ingenieur, Utilisateur, Client, Projet


 # Register your models here.

admin.site.register(Categorie)
admin.site.register(Ingenieur)
admin.site.register(Utilisateur)
admin.site.register(Client)
admin.site.register(Projet)
