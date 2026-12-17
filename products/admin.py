from django.contrib import admin
from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'slug',
        'is_active',
        'created_at',
    )

    search_fields = ('name', 'slug')

    list_filter = ('is_active',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'price',
        'stock',
        'category',
        'is_active',
    )

    search_fields = ('name',)

    list_filter = (
        'category',
        'is_active',
    )

class ProductImageAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'product'
        'alt_text',
        'is_primary',
        'created_at'
    )

    list_filter =('is_primary')