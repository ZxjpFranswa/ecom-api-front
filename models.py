from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, BigInteger, Date, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import uuid

# User Model
class CustomUser(Base):
    __tablename__ = "accounts_customuser"
    
    id = Column(Integer, primary_key=True, index=True)
    password = Column(String(128), nullable=False)
    last_login = Column(DateTime)
    is_superuser = Column(Boolean, default=False)
    username = Column(String(150), unique=True, index=True, nullable=False)
    first_name = Column(String(150), nullable=False)
    last_name = Column(String(150), nullable=False)
    email = Column(String(254), unique=True, index=True, nullable=False)
    is_staff = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    date_joined = Column(DateTime, default=func.now())
    role = Column(String(20), default='customer')
    phone = Column(String(15))
    address = Column(Text)
    city = Column(String(100))
    country = Column(String(100))
    postal_code = Column(String(20))
    date_of_birth = Column(Date)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

# Category Model
class Category(Base):
    __tablename__ = "products_category"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), unique=True, nullable=False)
    slug = Column(String(200), unique=True, nullable=False)
    description = Column(Text)
    image = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    products = relationship("Product", back_populates="category")

# Product Model
class Product(Base):
    __tablename__ = "products_product"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, nullable=False)
    category_id = Column(Integer, ForeignKey("products_category.id"), nullable=False)
    description = Column(Text, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    stock = Column(Integer, default=0)
    available = Column(Boolean, default=True)
    material = Column(String(50), nullable=False)
    dimensions = Column(String(100), nullable=False)
    weight = Column(Numeric(6, 2), nullable=False)
    color = Column(String(50), nullable=False)
    meta_description = Column(String(160))
    meta_keywords = Column(String(255))
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    category = relationship("Category", back_populates="products")
    images = relationship("ProductImage", back_populates="product")
    cart_items = relationship("CartItem", back_populates="product")
    order_items = relationship("OrderItem", back_populates="product")

# Product Image Model
class ProductImage(Base):
    __tablename__ = "products_productimage"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products_product.id"), nullable=False)
    image = Column(String(100), nullable=False)
    alt_text = Column(String(255), default="")
    is_main = Column(Boolean, default=False)
    width = Column(Integer)
    height = Column(Integer)
    file_size = Column(Integer)  # Size in bytes
    format = Column(String(10))  # Image format (e.g., JPEG, PNG, WebP)
    display_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    product = relationship("Product", back_populates="images")

# Cart Model
class Cart(Base):
    __tablename__ = "cart_cart"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("accounts_customuser.id"))
    session_key = Column(String(40))
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("CustomUser")
    items = relationship("CartItem", back_populates="cart")

# Cart Item Model
class CartItem(Base):
    __tablename__ = "cart_cartitem"
    
    id = Column(Integer, primary_key=True, index=True)
    cart_id = Column(Integer, ForeignKey("cart_cart.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products_product.id"), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    cart = relationship("Cart", back_populates="items")
    product = relationship("Product", back_populates="cart_items")

# Order Model
class Order(Base):
    __tablename__ = "orders_order"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String(32), unique=True, nullable=False, default=lambda: str(uuid.uuid4()).replace('-', ''))
    user_id = Column(Integer, ForeignKey("accounts_customuser.id"))
    guest_email = Column(String(254))
    billing_first_name = Column(String(50), nullable=False)
    billing_last_name = Column(String(50), nullable=False)
    billing_email = Column(String(254), nullable=False)
    billing_phone = Column(String(15), nullable=False)
    billing_address = Column(Text, nullable=False)
    billing_city = Column(String(100), nullable=False)
    billing_country = Column(String(100), nullable=False)
    billing_postal_code = Column(String(20), nullable=False)
    shipping_first_name = Column(String(50), nullable=False)
    shipping_last_name = Column(String(50), nullable=False)
    shipping_address = Column(Text, nullable=False)
    shipping_city = Column(String(100), nullable=False)
    shipping_country = Column(String(100), nullable=False)
    shipping_postal_code = Column(String(20), nullable=False)
    status = Column(String(20), default='pending')
    payment_status = Column(String(20), default='pending')
    payment_method = Column(String(20), default='online')
    total_amount = Column(Numeric(10, 2), nullable=False)
    shipping_cost = Column(Numeric(10, 2), default=0.00)
    tax_amount = Column(Numeric(10, 2), default=0.00)
    stripe_payment_intent_id = Column(String(200))
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    shipped_at = Column(DateTime)
    delivered_at = Column(DateTime)
    
    # Relationships
    user = relationship("CustomUser")
    items = relationship("OrderItem", back_populates="order")

# Order Item Model
class OrderItem(Base):
    __tablename__ = "orders_orderitem"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders_order.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products_product.id"), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    price = Column(Numeric(10, 2), nullable=False)
    product_name = Column(String(200), nullable=False)
    product_sku = Column(String(100), default="")
    
    # Relationships
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")

# Shipping Address Model
class ShippingAddress(Base):
    __tablename__ = "orders_shippingaddress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("accounts_customuser.id"), nullable=False)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    address = Column(Text, nullable=False)
    city = Column(String(100), nullable=False)
    country = Column(String(100), nullable=False)
    postal_code = Column(String(20), nullable=False)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    user = relationship("CustomUser")
