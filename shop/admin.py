from django.contrib import admin
from .models import Product, ProductImage, CartItem, PreOrder, Category, Brand, PromoCode, Order, OrderItem
from django.utils.html import format_html


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'price', 'get_total']
    can_delete = False

    def get_total(self, obj):
        if obj.quantity and obj.price:
            return f"EGP {obj.get_total()}"
        return "EGP 0.00"
    get_total.short_description = 'Total'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer_name', 'customer_email', 'total', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['customer_name', 'customer_email', 'customer_phone']
    list_editable = ['status']
    readonly_fields = ['created_at', 'updated_at', 'subtotal', 'discount', 'shipping', 'tax', 'total']
    inlines = [OrderItemInline]

    fieldsets = (
        ('Customer Information', {
            'fields': ('customer_name', 'customer_email', 'customer_phone', 'shipping_address')
        }),
        ('Order Details', {
            'fields': ('subtotal', 'discount', 'shipping', 'tax', 'total', 'promo_code_used')
        }),
        ('Status & Dates', {
            'fields': ('status', 'created_at', 'updated_at')
        }),
    )


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_percentage', 'discount_amount', 'is_active', 'valid_from', 'valid_to',
                    'times_used', 'usage_limit']
    list_filter = ['is_active', 'valid_from', 'valid_to']
    search_fields = ['code']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'image_preview', 'created_at']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;" />', obj.image.url)
        return "No image"
    image_preview.short_description = 'Preview'

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'created_at']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'brand', 'price', 'discount_percentage', 'stock', 'available_for_preorder',
                    'is_featured']
    list_filter = ['available_for_preorder', 'is_featured', 'category', 'brand']
    search_fields = ['name', 'description']
    inlines = [ProductImageInline]


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'is_main', 'created_at']
    list_filter = ['is_main', 'created_at']


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['product', 'quantity', 'session_key', 'added_at']
    list_filter = ['added_at']


@admin.register(PreOrder)
class PreOrderAdmin(admin.ModelAdmin):
    list_display = ['product', 'name', 'phone_number', 'quantity', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'phone_number']
    list_editable = ['status']