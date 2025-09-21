from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
from models import Cart, CartItem, Product, CustomUser
from schemas import CartResponse, CartItemCreate, CartItemUpdate, CartItemResponse
from routers.auth import get_current_user

router = APIRouter()

def get_or_create_cart(db: Session, user_id: Optional[int] = None, session_key: Optional[str] = None):
    """Get existing cart or create a new one"""
    if user_id:
        cart = db.query(Cart).filter(Cart.user_id == user_id).first()
    elif session_key:
        cart = db.query(Cart).filter(Cart.session_key == session_key).first()
    else:
        return None
    
    if not cart:
        cart = Cart(user_id=user_id, session_key=session_key)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    
    return cart

@router.get("/", response_model=CartResponse)
async def get_cart(
    session_key: Optional[str] = None,
    current_user: Optional[CustomUser] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = current_user.id if current_user else None
    cart = get_or_create_cart(db, user_id=user_id, session_key=session_key)
    
    if not cart:
        raise HTTPException(
            status_code=400,
            detail="Either user authentication or session key is required"
        )
    
    return cart

@router.post("/items", response_model=CartItemResponse)
async def add_to_cart(
    item: CartItemCreate,
    session_key: Optional[str] = None,
    current_user: Optional[CustomUser] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if product exists
    product = db.query(Product).filter(Product.id == item.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if not product.available:
        raise HTTPException(status_code=400, detail="Product is not available")
    
    if product.stock < item.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    # Get or create cart
    user_id = current_user.id if current_user else None
    cart = get_or_create_cart(db, user_id=user_id, session_key=session_key)
    
    if not cart:
        raise HTTPException(
            status_code=400,
            detail="Either user authentication or session key is required"
        )
    
    # Check if item already exists in cart
    existing_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.product_id == item.product_id
    ).first()
    
    if existing_item:
        # Update quantity
        existing_item.quantity += item.quantity
        if existing_item.quantity > product.stock:
            raise HTTPException(status_code=400, detail="Insufficient stock")
        db.commit()
        db.refresh(existing_item)
        return existing_item
    else:
        # Create new cart item
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=item.product_id,
            quantity=item.quantity
        )
        db.add(cart_item)
        db.commit()
        db.refresh(cart_item)
        return cart_item

@router.put("/items/{item_id}", response_model=CartItemResponse)
async def update_cart_item(
    item_id: int,
    item_update: CartItemUpdate,
    session_key: Optional[str] = None,
    current_user: Optional[CustomUser] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get cart
    user_id = current_user.id if current_user else None
    cart = get_or_create_cart(db, user_id=user_id, session_key=session_key)
    
    if not cart:
        raise HTTPException(
            status_code=400,
            detail="Either user authentication or session key is required"
        )
    
    # Get cart item
    cart_item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == cart.id
    ).first()
    
    if not cart_item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    # Check stock availability
    if item_update.quantity > cart_item.product.stock:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    # Update quantity
    cart_item.quantity = item_update.quantity
    db.commit()
    db.refresh(cart_item)
    return cart_item

@router.delete("/items/{item_id}")
async def remove_from_cart(
    item_id: int,
    session_key: Optional[str] = None,
    current_user: Optional[CustomUser] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get cart
    user_id = current_user.id if current_user else None
    cart = get_or_create_cart(db, user_id=user_id, session_key=session_key)
    
    if not cart:
        raise HTTPException(
            status_code=400,
            detail="Either user authentication or session key is required"
        )
    
    # Get cart item
    cart_item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == cart.id
    ).first()
    
    if not cart_item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    db.delete(cart_item)
    db.commit()
    return {"message": "Item removed from cart"}

@router.delete("/")
async def clear_cart(
    session_key: Optional[str] = None,
    current_user: Optional[CustomUser] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get cart
    user_id = current_user.id if current_user else None
    cart = get_or_create_cart(db, user_id=user_id, session_key=session_key)
    
    if not cart:
        raise HTTPException(
            status_code=400,
            detail="Either user authentication or session key is required"
        )
    
    # Delete all cart items
    db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
    db.commit()
    return {"message": "Cart cleared"}

@router.get("/count")
async def get_cart_item_count(
    session_key: Optional[str] = None,
    current_user: Optional[CustomUser] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get cart
    user_id = current_user.id if current_user else None
    cart = get_or_create_cart(db, user_id=user_id, session_key=session_key)
    
    if not cart:
        return {"count": 0}
    
    # Count items
    count = db.query(CartItem).filter(CartItem.cart_id == cart.id).count()
    return {"count": count}
