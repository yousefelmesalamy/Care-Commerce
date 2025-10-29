from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import models, transaction
from .models import Product, CartItem, PreOrder, Category, Brand, PromoCode, Order, OrderItem
from .forms import PreOrderForm, CheckoutForm


def get_or_create_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def landing_page(request):
    from django.db.models import Count

    featured_products = Product.objects.filter(is_featured=True).order_by('-created_at')[:8]
    categories = Category.objects.all()[:6]
    brands = Brand.objects.all()[:12]

    products_count = Product.objects.count()
    categories_count = Category.objects.count()

    context = {
        'featured_products': featured_products,
        'categories': categories,
        'brands': brands,
        'products_count': products_count,
        'categories_count': categories_count,
    }
    return render(request, 'shop/landing_page.html', context)


def all_products(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    brands = Brand.objects.all()

    sort_by = request.GET.get('sort', 'latest')

    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'name':
        products = products.order_by('name')
    else:
        products = products.order_by('-created_at')

    context = {
        'products': products,
        'categories': categories,
        'brands': brands,
        'current_sort': sort_by,
    }
    return render(request, 'shop/all_products.html', context)


def products_by_category(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category)
    categories = Category.objects.all()
    brands = Brand.objects.all()

    sort_by = request.GET.get('sort', 'latest')

    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'name':
        products = products.order_by('name')
    else:
        products = products.order_by('-created_at')

    context = {
        'products': products,
        'category': category,
        'categories': categories,
        'brands': brands,
        'current_sort': sort_by,
    }
    return render(request, 'shop/products_by_category.html', context)


def products_by_brand(request, slug):
    brand = get_object_or_404(Brand, slug=slug)
    products = Product.objects.filter(brand=brand)
    categories = Category.objects.all()
    brands = Brand.objects.all()

    sort_by = request.GET.get('sort', 'latest')

    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'name':
        products = products.order_by('name')
    else:
        products = products.order_by('-created_at')

    context = {
        'products': products,
        'brand': brand,
        'categories': categories,
        'brands': brands,
        'current_sort': sort_by,
    }
    return render(request, 'shop/products_by_brand.html', context)


def all_categories(request):
    categories = Category.objects.all()

    # Count total products across all categories
    total_products = Product.objects.count()

    context = {
        'categories': categories,
        'total_products': total_products,
    }
    return render(request, 'shop/all_categories.html', context)


def all_brands(request):
    brands = Brand.objects.all()
    context = {
        'brands': brands
    }
    return render(request, 'shop/all_brands.html', context)


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    related_products = Product.objects.filter(category=product.category).exclude(pk=pk)[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'shop/product_detail.html', context)


def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    session_key = get_or_create_session_key(request)

    if not product.in_stock():
        messages.error(request, 'This product is out of stock!')
        return redirect('shop:product_detail', pk=pk)

    cart_item, created = CartItem.objects.get_or_create(
        product=product,
        session_key=session_key,
        defaults={'quantity': 1}
    )

    if not created:
        if cart_item.quantity < product.stock:
            cart_item.quantity += 1
            cart_item.save()
        else:
            messages.warning(request, 'Cannot add more. Maximum stock reached!')
            return redirect('shop:view_cart')

    messages.success(request, f'{product.name} added to cart!')
    return redirect('shop:view_cart')


def view_cart(request):
    session_key = get_or_create_session_key(request)
    cart_items = CartItem.objects.filter(session_key=session_key)

    subtotal = sum(item.get_total_price() for item in cart_items)

    promo_code_id = request.session.get('promo_code_id')
    promo_discount = 0
    promo_code = None

    if promo_code_id:
        try:
            promo_code = PromoCode.objects.get(id=promo_code_id)
            if promo_code.is_valid():
                promo_discount = promo_code.calculate_discount(subtotal)
            else:
                del request.session['promo_code_id']
                messages.warning(request, 'Promo code has expired.')
        except PromoCode.DoesNotExist:
            del request.session['promo_code_id']

    shipping = 0
    taxes = 0

    total = subtotal - promo_discount + shipping + taxes

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'promo_code': promo_code,
        'promo_discount': promo_discount,
        'shipping': shipping,
        'taxes': taxes,
        'total': total,
    }
    return render(request, 'shop/cart.html', context)


def update_cart(request, pk):
    cart_item = get_object_or_404(CartItem, pk=pk)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'increase':
            if cart_item.quantity < cart_item.product.stock:
                cart_item.quantity += 1
                cart_item.save()
            else:
                messages.warning(request, 'Maximum stock reached!')

        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
            else:
                cart_item.delete()
                messages.info(request, 'Item removed from cart!')

        elif action == 'remove':
            cart_item.delete()
            messages.info(request, 'Item removed from cart!')

    return redirect('shop:view_cart')


def apply_promo_code(request):
    if request.method == 'POST':
        code = request.POST.get('promo_code', '').strip().upper()

        try:
            promo_code = PromoCode.objects.get(code=code)

            if promo_code.is_valid():
                request.session['promo_code_id'] = promo_code.id
                messages.success(request, f'Promo code "{code}" applied successfully!')
            else:
                messages.error(request, 'This promo code is not valid or has expired.')
        except PromoCode.DoesNotExist:
            messages.error(request, 'Invalid promo code.')

    return redirect('shop:view_cart')


def remove_promo_code(request):
    if 'promo_code_id' in request.session:
        del request.session['promo_code_id']
        messages.info(request, 'Promo code removed.')

    return redirect('shop:view_cart')


@transaction.atomic
def checkout(request):
    """Process checkout and decrease stock"""
    session_key = get_or_create_session_key(request)
    cart_items = CartItem.objects.filter(session_key=session_key).select_for_update()

    if not cart_items.exists():
        messages.error(request, 'Your cart is empty!')
        return redirect('shop:view_cart')

    # Validate stock availability
    out_of_stock_items = []
    for item in cart_items:
        if item.quantity > item.product.stock:
            out_of_stock_items.append(item.product.name)

    if out_of_stock_items:
        messages.error(request, f'Insufficient stock for: {", ".join(out_of_stock_items)}')
        return redirect('shop:view_cart')

    # Decrease stock for each item
    for item in cart_items:
        product = Product.objects.select_for_update().get(pk=item.product.pk)
        product.stock -= item.quantity
        product.save()

    # Calculate totals
    subtotal = sum(item.get_total_price() for item in cart_items)

    # Apply promo code if exists
    promo_code_id = request.session.get('promo_code_id')
    promo_discount = 0

    if promo_code_id:
        try:
            promo_code = PromoCode.objects.get(id=promo_code_id)
            if promo_code.is_valid():
                promo_discount = promo_code.calculate_discount(subtotal)
                # Increment usage count
                promo_code.times_used += 1
                promo_code.save()
                # Remove from session
                del request.session['promo_code_id']
        except PromoCode.DoesNotExist:
            pass

    total = subtotal - promo_discount

    # Clear cart
    cart_items.delete()

    messages.success(request, 'Order placed successfully! Stock has been updated.')

    # Redirect to a success page (you can create a proper order success page later)
    return redirect('shop:landing_page')


def preorder_product(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        form = PreOrderForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                preorder = form.save(commit=False)
                preorder.product = product

                # Check if we should decrease stock
                # If product has stock, decrease it
                if product.stock >= preorder.quantity:
                    product.stock -= preorder.quantity
                    product.save()
                    messages.info(request, f'Stock updated: {product.stock} remaining')

                preorder.save()

            messages.success(request, 'Your pre-order has been placed successfully! We will contact you soon.')
            return redirect('shop:preorder_success', pk=preorder.pk)
    else:
        form = PreOrderForm()

    context = {
        'product': product,
        'form': form
    }
    return render(request, 'shop/preorder_form.html', context)


def preorder_success(request, pk):
    preorder = get_object_or_404(PreOrder, pk=pk)
    context = {
        'preorder': preorder
    }
    return render(request, 'shop/preorder_success.html', context)


def checkout_page(request):
    """Display checkout form"""
    session_key = get_or_create_session_key(request)
    cart_items = CartItem.objects.filter(session_key=session_key)

    if not cart_items.exists():
        messages.error(request, 'Your cart is empty!')
        return redirect('shop:view_cart')

    # Validate stock availability
    out_of_stock_items = []
    for item in cart_items:
        if item.quantity > item.product.stock:
            out_of_stock_items.append(item.product.name)

    if out_of_stock_items:
        messages.error(request, f'Insufficient stock for: {", ".join(out_of_stock_items)}')
        return redirect('shop:view_cart')

    # Calculate totals
    subtotal = sum(item.get_total_price() for item in cart_items)

    # Apply promo code if exists
    promo_code_id = request.session.get('promo_code_id')
    promo_discount = 0
    promo_code = None

    if promo_code_id:
        try:
            promo_code = PromoCode.objects.get(id=promo_code_id)
            if promo_code.is_valid():
                promo_discount = promo_code.calculate_discount(subtotal)
        except PromoCode.DoesNotExist:
            pass

    shipping = 0
    taxes = 0
    total = subtotal - promo_discount + shipping + taxes

    form = CheckoutForm()

    context = {
        'form': form,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'promo_discount': promo_discount,
        'promo_code': promo_code,
        'shipping': shipping,
        'taxes': taxes,
        'total': total,
    }
    return render(request, 'shop/checkout.html', context)


@transaction.atomic
def process_checkout(request):
    """Process the checkout and create order"""
    if request.method != 'POST':
        return redirect('shop:checkout_page')

    session_key = get_or_create_session_key(request)
    cart_items = CartItem.objects.filter(session_key=session_key).select_for_update()

    if not cart_items.exists():
        messages.error(request, 'Your cart is empty!')
        return redirect('shop:view_cart')

    form = CheckoutForm(request.POST)

    if not form.is_valid():
        messages.error(request, 'Please correct the errors in the form.')
        return redirect('shop:checkout_page')

    # Validate stock availability again
    out_of_stock_items = []
    for item in cart_items:
        if item.quantity > item.product.stock:
            out_of_stock_items.append(item.product.name)

    if out_of_stock_items:
        messages.error(request, f'Insufficient stock for: {", ".join(out_of_stock_items)}')
        return redirect('shop:view_cart')

    # Calculate totals
    subtotal = sum(item.get_total_price() for item in cart_items)

    # Apply promo code
    promo_code_id = request.session.get('promo_code_id')
    promo_discount = 0
    promo_code_used = ''

    if promo_code_id:
        try:
            promo_code = PromoCode.objects.get(id=promo_code_id)
            if promo_code.is_valid():
                promo_discount = promo_code.calculate_discount(subtotal)
                promo_code_used = promo_code.code
                # Increment usage count
                promo_code.times_used += 1
                promo_code.save()
        except PromoCode.DoesNotExist:
            pass

    shipping = 0
    taxes = 0
    total = subtotal - promo_discount + shipping + taxes

    # Create order
    order = Order.objects.create(
        customer_name=form.cleaned_data['customer_name'],
        customer_email=form.cleaned_data['customer_email'],
        customer_phone=form.cleaned_data['customer_phone'],
        shipping_address=form.cleaned_data['shipping_address'],
        subtotal=subtotal,
        discount=promo_discount,
        shipping=shipping,
        tax=taxes,
        total=total,
        promo_code_used=promo_code_used,
    )

    # Create order items and decrease stock
    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.get_discounted_price()
        )

        # Decrease stock
        product = Product.objects.select_for_update().get(pk=item.product.pk)
        product.stock -= item.quantity
        product.save()

    # Clear cart and promo code
    cart_items.delete()
    if 'promo_code_id' in request.session:
        del request.session['promo_code_id']

    messages.success(request, 'Order placed successfully!')
    return redirect('shop:order_success', order_id=order.pk)


def order_success(request, order_id):
    """Display order success page"""
    order = get_object_or_404(Order, pk=order_id)
    context = {
        'order': order
    }
    return render(request, 'shop/order_success.html', context)


def preorder_product(request, pk):
    """Pre-order a single product (only when out of stock)"""
    product = get_object_or_404(Product, pk=pk)

    # Only allow pre-order if product is out of stock and pre-order is enabled
    if product.in_stock():
        messages.error(request, 'This product is in stock. Please add it to cart instead.')
        return redirect('shop:product_detail', pk=pk)

    if not product.available_for_preorder:
        messages.error(request, 'Pre-order is not available for this product.')
        return redirect('shop:product_detail', pk=pk)

    if request.method == 'POST':
        form = PreOrderForm(request.POST)
        if form.is_valid():
            preorder = form.save(commit=False)
            preorder.product = product
            preorder.save()

            messages.success(request, 'Your pre-order has been placed successfully! We will contact you soon.')
            return redirect('shop:preorder_success', pk=preorder.pk)
    else:
        form = PreOrderForm()

    context = {
        'product': product,
        'form': form
    }
    return render(request, 'shop/preorder_form.html', context)



def search_products(request):
    query = request.GET.get('q', '')
    products = Product.objects.none()

    if query:
        products = Product.objects.filter(
            models.Q(name__icontains=query) |
            models.Q(description__icontains=query) |
            models.Q(category__name__icontains=query) |
            models.Q(brand__name__icontains=query)
        ).distinct()

    context = {
        'products': products,
        'query': query,
        'result_count': products.count()
    }
    return render(request, 'shop/search_results.html', context)