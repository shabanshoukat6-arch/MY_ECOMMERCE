from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from products.models import Product
from .models import Cart, CartItem


@login_required
def add_to_cart(request, product_id):

    if request.method != 'POST':
        return redirect('product_list')

    product = get_object_or_404(
        Product,
        id=product_id,
        available=True
    )

    if product.stock < 1:
        messages.error(request, 'Product is out of stock!')
        return redirect('product_detail', slug=product.slug)

    cart, created = Cart.objects.get_or_create(user=request.user)

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not created:
        if cart_item.quantity < product.stock:
            cart_item.quantity += 1
            cart_item.save()
        else:
            messages.error(request, 'Maximum available stock reached!')
            return redirect('cart_detail')

    messages.success(request, 'Product added to cart!')
    return redirect('cart_detail')


@login_required
def cart_detail(request):

    cart, created = Cart.objects.get_or_create(user=request.user)

    return render(
        request,
        'cart/cart_detail.html',
        {'cart': cart}
    )


@login_required
def remove_from_cart(request, item_id):

    if request.method != 'POST':
        return redirect('cart_detail')

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    item.delete()

    messages.success(request, 'Product removed from cart!')
    return redirect('cart_detail')


@login_required
def update_quantity(request, item_id):

    if request.method != 'POST':
        return redirect('cart_detail')

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        messages.error(request, 'Invalid quantity!')
        return redirect('cart_detail')

    if 1 <= quantity <= item.product.stock:
        item.quantity = quantity
        item.save()
        messages.success(request, 'Cart updated!')
    else:
        messages.error(request, 'Requested quantity is unavailable!')

    return redirect('cart_detail')