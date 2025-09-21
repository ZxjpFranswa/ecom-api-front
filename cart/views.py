from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from products.models import Product
from .cart import Cart

def cart_detail(request):
    cart = Cart(request)
    return render(request, 'cart/cart_detail.html', {'cart': cart})

@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)

    # Always add exactly 1 per action
    qty_to_add = 1

    current_qty = cart.get_quantity(product)
    if product.stock < 1 or current_qty + qty_to_add > product.stock:
        messages.error(request, f'Sorry, only {product.stock} items available in stock.')
        return redirect('products:product_detail', slug=product.slug)

    cart.add(product=product, quantity=qty_to_add)
    messages.success(request, f'{product.name} added to cart.')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'cart_count': len(cart),
            'message': f'{product.name} added to cart.'
        })

    return redirect('cart:cart_detail')

@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    messages.success(request, f'{product.name} removed from cart.')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'cart_count': len(cart),
            'cart_total': str(cart.get_total_price())
        })
    
    return redirect('cart:cart_detail')

@require_POST
def cart_update(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity <= 0:
        cart.remove(product)
        messages.success(request, f'{product.name} removed from cart.')
    else:
        if product.stock < quantity:
            messages.error(request, f'Sorry, only {product.stock} items available in stock.')
            return redirect('cart:cart_detail')
        
        cart.add(product=product, quantity=quantity, override_quantity=True)
        messages.success(request, f'Cart updated.')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'cart_count': len(cart),
            'cart_total': str(cart.get_total_price())
        })
    
    return redirect('cart:cart_detail')

def cart_clear(request):
    cart = Cart(request)
    cart.clear()
    messages.success(request, 'Cart cleared.')
    return redirect('cart:cart_detail')
