
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import F

from cart.models import Cart
from products.models import Product
from .models import Order, OrderItem


@login_required
def checkout(request):

    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    cart_items = cart.items.select_related('product').all()

    if not cart_items.exists():
        messages.error(request, 'Your cart is empty!')
        return redirect('cart_detail')

    if request.method == 'POST':

        full_name = request.POST.get('full_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()

        payment_method = request.POST.get('payment_method', '')

        if not full_name or not phone or not address:
            messages.error(request, 'Please fill all fields!')
            return redirect('checkout')

        if payment_method not in ['COD', 'ONLINE']:
            messages.error(request, 'Invalid payment method!')
            return redirect('checkout')

        try:
            with transaction.atomic():

                product_ids = list(
                    cart_items.values_list('product_id', flat=True)
                )

                locked_products = {
                    product.id: product
                    for product in Product.objects.select_for_update()
                    .filter(id__in=product_ids)
                }

                total = 0

                for item in cart_items:
                    product = locked_products.get(item.product_id)

                    if (
                        product is None
                        or not product.available
                        or product.stock < item.quantity
                    ):
                        raise ValueError(
                            f'Insufficient stock for {item.product.name}'
                        )

                    total += product.price * item.quantity

                order = Order.objects.create(
                    user=request.user,
                    full_name=full_name,
                    phone=phone,
                    address=address,
                    total_amount=total,
                    payment_method=payment_method,
                    payment_status='Pending'
                )

                for item in cart_items:
                    product = locked_products[item.product_id]

                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        price=product.price,
                        quantity=item.quantity
                    )

                    Product.objects.filter(
                        id=product.id
                    ).update(
                        stock=F('stock') - item.quantity
                    )

                cart_items.delete()

            if payment_method == 'COD':
                return redirect('order_success', order_id=order.id)

            # Online payment gateway will be connected here.
            return redirect('order_success', order_id=order.id)

        except ValueError as error:
            messages.error(request, str(error))
            return redirect('cart_detail')

    return render(
        request,
        'orders/checkout.html',
        {
            'cart': cart,
            'cart_items': cart_items,
        }
    )


@login_required
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(
        request,
        'orders/order_success.html',
        {'order': order}
    )


@login_required
def order_history(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(
        request,
        'orders/order_history.html',
        {'orders': orders}
    )
