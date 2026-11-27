from django.contrib import admin
from .models import Film, Director, Genre, Category, Product, Review

admin.site.register(Film)
admin.site.register(Director)
admin.site.register(Genre)
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Review)

# Register your models here.
