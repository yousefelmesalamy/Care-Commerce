def cart_count(request):
    """
    Make cart item count available in all templates
    """
    from .models import CartItem

    # Get or create session key
    if not request.session.session_key:
        request.session.create()

    session_key = request.session.session_key

    # Get total quantity of items in cart
    cart_items = CartItem.objects.filter(session_key=session_key)
    total_items = sum(item.quantity for item in cart_items)

    return {
        'cart_items_count': total_items
    }