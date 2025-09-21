from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from decimal import Decimal

from database import get_db
from models import Order, OrderItem, Cart, CartItem, Product, CustomUser, ShippingAddress
from schemas import (
    OrderResponse, OrderCreate, OrderUpdate,
    OrderItemResponse, OrderItemCreate,
    ShippingAddressResponse, ShippingAddressCreate, ShippingAddressUpdate
)
from routers.auth import get_current_user

router = APIRouter()

@router.get("/", response_model=List[OrderResponse])
async def get_orders(
    skip: int = 0,
    limit: int = 100,
    current_user: CustomUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    orders = db.query(Order).filter(Order.user_id == current_user.id).offset(skip).limit(limit).all()
    return orders

@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    current_user: CustomUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return order

@router.get("/by-uuid/{order_uuid}", response_model=OrderResponse)
async def get_order_by_uuid(
    order_uuid: str,
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.order_id == order_uuid).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return order

@router.post("/", response_model=OrderResponse)
async def create_order(
    order_data: OrderCreate,
    current_user: Optional[CustomUser] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Calculate total amount from items
    total_amount = Decimal('0.00')
    order_items = []
    
    for item in order_data.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product with id {item.product_id} not found")
        
        if not product.available:
            raise HTTPException(status_code=400, detail=f"Product {product.name} is not available")
        
        if product.stock < item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {product.name}")
        
        item_total = item.quantity * item.price
        total_amount += item_total
        
        order_items.append({
            'product_id': item.product_id,
            'quantity': item.quantity,
            'price': item.price,
            'product_name': item.product_name,
            'product_sku': item.product_sku
        })
    
    # Create order
    order = Order(
        user_id=current_user.id if current_user else None,
        guest_email=order_data.guest_email,
        billing_first_name=order_data.billing_first_name,
        billing_last_name=order_data.billing_last_name,
        billing_email=order_data.billing_email,
        billing_phone=order_data.billing_phone,
        billing_address=order_data.billing_address,
        billing_city=order_data.billing_city,
        billing_country=order_data.billing_country,
        billing_postal_code=order_data.billing_postal_code,
        shipping_first_name=order_data.shipping_first_name,
        shipping_last_name=order_data.shipping_last_name,
        shipping_address=order_data.shipping_address,
        shipping_city=order_data.shipping_city,
        shipping_country=order_data.shipping_country,
        shipping_postal_code=order_data.shipping_postal_code,
        payment_method=order_data.payment_method,
        total_amount=total_amount
    )
    
    db.add(order)
    db.commit()
    db.refresh(order)
    
    # Create order items
    for item_data in order_items:
        order_item = OrderItem(
            order_id=order.id,
            **item_data
        )
        db.add(order_item)
        
        # Update product stock
        product = db.query(Product).filter(Product.id == item_data['product_id']).first()
        product.stock -= item_data['quantity']
    
    db.commit()
    return order

@router.post("/from-cart", response_model=OrderResponse)
async def create_order_from_cart(
    order_data: OrderCreate,
    current_user: Optional[CustomUser] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get user's cart
    cart = db.query(Cart).filter(Cart.user_id == current_user.id).first() if current_user else None
    
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Cart is empty")
    
    # Calculate total amount from cart items
    total_amount = Decimal('0.00')
    order_items = []
    
    for cart_item in cart.items:
        if not cart_item.product.available:
            raise HTTPException(status_code=400, detail=f"Product {cart_item.product.name} is not available")
        
        if cart_item.product.stock < cart_item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {cart_item.product.name}")
        
        item_total = cart_item.quantity * cart_item.product.price
        total_amount += item_total
        
        order_items.append({
            'product_id': cart_item.product_id,
            'quantity': cart_item.quantity,
            'price': cart_item.product.price,
            'product_name': cart_item.product.name,
            'product_sku': ''  # Add SKU field to Product model if needed
        })
    
    # Create order
    order = Order(
        user_id=current_user.id if current_user else None,
        guest_email=order_data.guest_email,
        billing_first_name=order_data.billing_first_name,
        billing_last_name=order_data.billing_last_name,
        billing_email=order_data.billing_email,
        billing_phone=order_data.billing_phone,
        billing_address=order_data.billing_address,
        billing_city=order_data.billing_city,
        billing_country=order_data.billing_country,
        billing_postal_code=order_data.billing_postal_code,
        shipping_first_name=order_data.shipping_first_name,
        shipping_last_name=order_data.shipping_last_name,
        shipping_address=order_data.shipping_address,
        shipping_city=order_data.shipping_city,
        shipping_country=order_data.shipping_country,
        shipping_postal_code=order_data.shipping_postal_code,
        payment_method=order_data.payment_method,
        total_amount=total_amount
    )
    
    db.add(order)
    db.commit()
    db.refresh(order)
    
    # Create order items and update stock
    for item_data in order_items:
        order_item = OrderItem(
            order_id=order.id,
            **item_data
        )
        db.add(order_item)
        
        # Update product stock
        product = db.query(Product).filter(Product.id == item_data['product_id']).first()
        product.stock -= item_data['quantity']
    
    # Clear cart
    db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
    
    db.commit()
    return order

@router.put("/{order_id}", response_model=OrderResponse)
async def update_order(
    order_id: int,
    order_update: OrderUpdate,
    current_user: CustomUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    update_data = order_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(order, field, value)
    
    db.commit()
    db.refresh(order)
    return order

@router.delete("/{order_id}")
async def cancel_order(
    order_id: int,
    current_user: CustomUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.status in ['shipped', 'delivered']:
        raise HTTPException(status_code=400, detail="Cannot cancel order that has been shipped or delivered")
    
    # Restore stock
    for item in order.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product:
            product.stock += item.quantity
    
    order.status = 'cancelled'
    db.commit()
    
    return {"message": "Order cancelled successfully"}

# # Shipping Address endpoints
# @router.get("/shipping-addresses", response_model=List[ShippingAddressResponse])
# async def get_shipping_addresses(
#     current_user: CustomUser = Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     addresses = db.query(ShippingAddress).filter(ShippingAddress.user_id == current_user.id).all()
#     return addresses

# @router.post("/shipping-addresses", response_model=ShippingAddressResponse)
# async def create_shipping_address(
#     address: ShippingAddressCreate,
#     current_user: CustomUser = Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     # If this is set as default, unset other defaults
#     if address.is_default:
#         db.query(ShippingAddress).filter(
#             ShippingAddress.user_id == current_user.id,
#             ShippingAddress.is_default == True
#         ).update({"is_default": False})
    
#     db_address = ShippingAddress(
#         user_id=current_user.id,
#         **address.dict()
#     )
#     db.add(db_address)
#     db.commit()
#     db.refresh(db_address)
#     return db_address

# @router.put("/shipping-addresses/{address_id}", response_model=ShippingAddressResponse)
# async def update_shipping_address(
#     address_id: int,
#     address_update: ShippingAddressUpdate,
#     current_user: CustomUser = Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     address = db.query(ShippingAddress).filter(
#         ShippingAddress.id == address_id,
#         ShippingAddress.user_id == current_user.id
#     ).first()
    
#     if not address:
#         raise HTTPException(status_code=404, detail="Shipping address not found")
    
#     # If this is set as default, unset other defaults
#     if address_update.is_default:
#         db.query(ShippingAddress).filter(
#             ShippingAddress.user_id == current_user.id,
#             ShippingAddress.is_default == True
#         ).update({"is_default": False})
    
#     update_data = address_update.dict(exclude_unset=True)
#     for field, value in update_data.items():
#         setattr(address, field, value)
    
#     db.commit()
#     db.refresh(address)
#     return address

# @router.delete("/shipping-addresses/{address_id}")
# async def delete_shipping_address(
#     address_id: int,
#     current_user: CustomUser = Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     address = db.query(ShippingAddress).filter(
#         ShippingAddress.id == address_id,
#         ShippingAddress.user_id == current_user.id
#     ).first()
    
#     if not address:
#         raise HTTPException(status_code=404, detail="Shipping address not found")
    
#     db.delete(address)
#     db.commit()
#     return {"message": "Shipping address deleted successfully"}
