from pydantic import BaseModel, Field
from pydantic.networks import EmailStr
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal

# Base schemas
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True

# User Schemas
class UserBase(BaseSchema):
    username: str
    email: EmailStr
    first_name: str
    last_name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    date_of_birth: Optional[date] = None
    role: str = "customer"

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseSchema):
    first_name: Optional[str] = None

class UserLogin(BaseSchema):
    username: str
    password: str

class Token(BaseSchema):
    access_token: str
    token_type: str
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    date_of_birth: Optional[date] = None

class UserResponse(UserBase):
    id: int
    is_active: bool
    date_joined: datetime
    created_at: datetime
    updated_at: datetime

class UserLogin(BaseSchema):
    username: str
    password: str

class Token(BaseSchema):
    access_token: str
    token_type: str

# Category Schemas
class CategoryBase(BaseSchema):
    name: str
    slug: str
    description: Optional[str] = None
    is_active: bool = True

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseSchema):
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class CategoryResponse(CategoryBase):
    id: int
    image: Optional[str] = None
    created_at: datetime
    updated_at: datetime

# Product Image Schemas
class ProductImageBase(BaseSchema):
    image: str
    alt_text: Optional[str] = None
    is_main: bool = False
    display_order: Optional[int] = 0
    width: Optional[int] = None
    height: Optional[int] = None
    file_size: Optional[int] = None
    format: Optional[str] = None

class ProductImageCreate(ProductImageBase):
    product_id: int
    image: str = Field(..., description="Path to the image file")

class ProductImageResponse(ProductImageBase):
    id: int
    product_id: int
    width: Optional[int] = None
    height: Optional[int] = None
    file_size: Optional[int] = None
    format: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

class BulkImageUploadResponse(BaseSchema):
    successful_uploads: List[ProductImageResponse]
    failed_uploads: List[dict]
    total_uploaded: int
    total_failed: int

class ProductImageUpdate(BaseSchema):
    alt_text: Optional[str] = None
    is_main: Optional[bool] = None
    display_order: Optional[int] = None

# Product Schemas
class ProductBase(BaseSchema):
    name: str
    slug: str
    description: str
    price: Decimal
    stock: int = 0
    available: bool = True
    material: str
    dimensions: str
    weight: Decimal
    color: str
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None

class ProductCreate(ProductBase):
    category_id: int

class ProductUpdate(BaseSchema):
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    stock: Optional[int] = None
    available: Optional[bool] = None
    material: Optional[str] = None
    dimensions: Optional[str] = None
    weight: Optional[Decimal] = None
    color: Optional[str] = None
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    category_id: Optional[int] = None

class ProductResponse(ProductBase):
    id: int
    category_id: int
    created_at: datetime
    updated_at: datetime
    category: Optional[CategoryResponse] = None
    images: List[ProductImageResponse] = []

# Cart Item Schemas
class CartItemBase(BaseSchema):
    quantity: int = 1

class CartItemCreate(CartItemBase):
    product_id: int

class CartItemUpdate(BaseSchema):
    quantity: int

class CartItemResponse(CartItemBase):
    id: int
    product_id: int
    created_at: datetime
    updated_at: datetime
    product: Optional[ProductResponse] = None

# Cart Schemas
class CartResponse(BaseSchema):
    id: int
    user_id: Optional[int] = None
    session_key: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[CartItemResponse] = []

# Order Item Schemas
class OrderItemBase(BaseSchema):
    quantity: int
    price: Decimal
    product_name: str
    product_sku: str = ""

class OrderItemCreate(OrderItemBase):
    product_id: int

class OrderItemResponse(OrderItemBase):
    id: int
    order_id: int
    product_id: int
    product: Optional[ProductResponse] = None

# Order Schemas
class OrderBase(BaseSchema):
    billing_first_name: str
    billing_last_name: str
    billing_email: EmailStr
    billing_phone: str
    billing_address: str
    billing_city: str
    billing_country: str
    billing_postal_code: str
    shipping_first_name: str
    shipping_last_name: str
    shipping_address: str
    shipping_city: str
    shipping_country: str
    shipping_postal_code: str
    payment_method: str = "online"

class OrderCreate(OrderBase):
    guest_email: Optional[EmailStr] = None
    items: List[OrderItemCreate] = []

class OrderUpdate(BaseSchema):
    status: Optional[str] = None
    payment_status: Optional[str] = None
    shipping_cost: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None

class OrderResponse(OrderBase):
    id: int
    order_id: str
    user_id: Optional[int] = None
    guest_email: Optional[str] = None
    status: str
    payment_status: str
    total_amount: Decimal
    shipping_cost: Decimal
    tax_amount: Decimal
    stripe_payment_intent_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    items: List[OrderItemResponse] = []

# Shipping Address Schemas
class ShippingAddressBase(BaseSchema):
    first_name: str
    last_name: str
    address: str
    city: str
    country: str
    postal_code: str
    is_default: bool = False

class ShippingAddressCreate(ShippingAddressBase):
    pass

class ShippingAddressUpdate(BaseSchema):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    is_default: Optional[bool] = None

class ShippingAddressResponse(ShippingAddressBase):
    id: int
    user_id: int
    created_at: datetime

# Pagination Schema
class PaginatedResponse(BaseSchema):
    items: List[dict]
    total: int
    page: int
    size: int
    pages: int
