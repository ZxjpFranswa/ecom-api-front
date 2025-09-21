from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from cart.cart import Cart
from .models import Order, OrderItem, ShippingAddress
from .forms import CheckoutForm

def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.error(request, "Your cart is empty")
        return redirect("cart:cart_detail")

    if request.method == "POST":
        form = CheckoutForm(request.POST, user=request.user)
        if form.is_valid():
            return process_order(request, form, cart)
        else:
            messages.error(request, "Please complete the required fields highlighted below.")
    else:
        form = CheckoutForm(user=request.user)

    return render(request, "orders/checkout.html", {"form": form, "cart": cart})

from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives

def process_order(request, form, cart):
    try:
        # Create order and assign user/guest
        order = Order()
        if request.user.is_authenticated:
            order.user = request.user
        else:
            order.guest_email = form.cleaned_data.get("guest_email")

        # Billing information
        order.billing_first_name = form.cleaned_data["billing_first_name"]
        order.billing_last_name = form.cleaned_data["billing_last_name"]
        order.billing_email = form.cleaned_data["billing_email"]
        order.billing_phone = form.cleaned_data["billing_phone"]
        order.billing_address = form.cleaned_data["billing_address"]
        order.billing_city = form.cleaned_data["billing_city"]
        order.billing_country = form.cleaned_data["billing_country"]
        order.billing_postal_code = form.cleaned_data["billing_postal_code"]

        # Shipping information (already copied in form.clean() when same_as_billing is True)
        order.shipping_first_name = form.cleaned_data.get("shipping_first_name")
        order.shipping_last_name = form.cleaned_data.get("shipping_last_name")
        order.shipping_address = form.cleaned_data.get("shipping_address")
        order.shipping_city = form.cleaned_data.get("shipping_city")
        order.shipping_country = form.cleaned_data.get("shipping_country")
        order.shipping_postal_code = form.cleaned_data.get("shipping_postal_code")

        # Payment
        order.payment_method = form.cleaned_data.get("payment_method", order.payment_method)

        # Totals
        order.total_amount = cart.get_total_price()
        order.save()

        # Save items and optionally adjust stock levels
        for item in cart:
            product = item["product"]
            quantity = item["quantity"]
            price = item["price"]
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=price,
                product_name=product.name,
                product_sku=""
            )
            # Decrease stock if available field exists
            if hasattr(product, "stock") and product.stock is not None:
                product.stock = max(0, int(product.stock) - int(quantity))
                product.save(update_fields=["stock", "updated_at"] if hasattr(product, "updated_at") else ["stock"])

        # Save shipping address for authenticated users if requested
        if request.user.is_authenticated and form.cleaned_data.get("save_address"):
            ShippingAddress.objects.create(
                user=request.user,
                first_name=order.shipping_first_name,
                last_name=order.shipping_last_name,
                address=order.shipping_address,
                city=order.shipping_city,
                country=order.shipping_country,
                postal_code=order.shipping_postal_code,
                is_default=True
            )

        # Clear cart
        cart.clear()

        # Send confirmation email
        try:
            recipient = order.customer_email or order.billing_email
            subject = f"Order Confirmation - {order.order_id}"
            context = {"order": order}
            text_body = render_to_string("orders/email/order_confirmation.txt", context)
            html_body = render_to_string("orders/email/order_confirmation.html", context)
            email = EmailMultiAlternatives(subject, text_body, to=[recipient])
            email.attach_alternative(html_body, "text/html")
            email.send(fail_silently=True)
        except Exception:
            pass

        messages.success(request, "Order placed successfully! You can review it in your Orders list.")
        return redirect("cart:cart_detail")
    except Exception:
        messages.error(request, "Error processing order")
        return redirect("orders:checkout")

def order_detail(request, order_id):
    order = get_object_or_404(Order, order_id=order_id)
    return render(request, "orders/order_detail.html", {"order": order})

@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "orders/order_list.html", {"orders": orders})
