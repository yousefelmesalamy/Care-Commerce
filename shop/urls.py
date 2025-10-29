from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('products/', views.all_products, name='all_products'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('search/', views.search_products, name='search'),

    # Category URLs
    path('categories/', views.all_categories, name='all_categories'),
    path('category/<slug:slug>/', views.products_by_category, name='products_by_category'),

    # Brand URLs
    path('brands/', views.all_brands, name='all_brands'),
    path('brand/<slug:slug>/', views.products_by_brand, name='products_by_brand'),

    # Cart URLs
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:pk>/', views.update_cart, name='update_cart'),
    path('cart/apply-promo/', views.apply_promo_code, name='apply_promo_code'),
    path('cart/remove-promo/', views.remove_promo_code, name='remove_promo_code'),

    # Checkout URLs
    path('checkout/', views.checkout_page, name='checkout_page'),
    path('checkout/process/', views.process_checkout, name='process_checkout'),
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),

    # Pre-order URLs
    path('preorder/<int:pk>/', views.preorder_product, name='preorder_product'),
    path('preorder/success/<int:pk>/', views.preorder_success, name='preorder_success'),
]