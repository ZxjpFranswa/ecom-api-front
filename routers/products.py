from fastapi import APIRouter, Depends, HTTPException, Query, File, UploadFile, Form, status
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from math import ceil
import shutil
import os
from pathlib import Path
from PIL import Image
import io

from database import get_db
from models import Product, Category, ProductImage
from schemas import (
    ProductResponse, ProductCreate, ProductUpdate,
    CategoryResponse, CategoryCreate, CategoryUpdate,
    ProductImageResponse, ProductImageCreate, ProductImageUpdate,
    BulkImageUploadResponse, PaginatedResponse
)

router = APIRouter()

# Category endpoints
@router.get("/categories", response_model=List[CategoryResponse])
async def get_categories(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    categories = db.query(Category).filter(Category.is_active == True).offset(skip).limit(limit).all()
    return categories

@router.get("/categories/{category_id}", response_model=CategoryResponse)
async def get_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@router.post("/categories", response_model=CategoryResponse)
async def create_category(category: CategoryCreate, db: Session = Depends(get_db)):
    db_category = Category(**category.dict())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

@router.put("/categories/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int,
    category: CategoryUpdate,
    db: Session = Depends(get_db)
):
    db_category = db.query(Category).filter(Category.id == category_id).first()
    if not db_category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    update_data = category.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_category, field, value)
    
    db.commit()
    db.refresh(db_category)
    return db_category

@router.delete("/categories/{category_id}")
async def delete_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    db.delete(category)
    db.commit()
    return {"message": "Category deleted successfully"}

# Product endpoints
@router.get("/")
async def get_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    material: Optional[str] = None,
    available_only: bool = True,
    db: Session = Depends(get_db)
):
    try:
        # Build query
        query = db.query(Product)
        
        # Apply filters
        if category_id:
            query = query.filter(Product.category_id == category_id)
        
        if search:
            query = query.filter(
                Product.name.contains(search) | 
                Product.description.contains(search)
            )
        
        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        
        if max_price is not None:
            query = query.filter(Product.price <= max_price)
        
        if material:
            query = query.filter(Product.material == material)
        
        if available_only:
            query = query.filter(Product.available == True)
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        products = query.offset(skip).limit(limit).all()
        
        # Calculate pages
        pages = ceil(total / limit) if total > 0 else 1
        
        # Convert products to dictionaries
        product_list = []
        for product in products:
            product_dict = {
                "id": product.id,
                "name": product.name,
                "slug": product.slug,
                "description": product.description,
                "price": str(product.price),
                "stock": product.stock,
                "available": product.available,
                "material": product.material,
                "dimensions": product.dimensions,
                "weight": str(product.weight),
                "color": product.color,
                "meta_description": product.meta_description or "",
                "meta_keywords": product.meta_keywords or "",
                "category_id": product.category_id,
                "created_at": product.created_at.isoformat() if product.created_at else None,
                "updated_at": product.updated_at.isoformat() if product.updated_at else None,
                "category": None,
                "images": []
            }
            product_list.append(product_dict)
        
        return {
            "items": product_list,
            "total": total,
            "page": (skip // limit) + 1,
            "size": limit,
            "pages": pages
        }
    except Exception as e:
        print(f"Error in get_products: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/{product_id}")
async def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Convert to dictionary to avoid Pydantic validation issues
    return {
        "id": product.id,
        "name": product.name,
        "slug": product.slug,
        "description": product.description,
        "price": str(product.price),
        "stock": product.stock,
        "available": product.available,
        "material": product.material,
        "dimensions": product.dimensions,
        "weight": str(product.weight),
        "color": product.color,
        "meta_description": product.meta_description or "",
        "meta_keywords": product.meta_keywords or "",
        "category_id": product.category_id,
        "created_at": product.created_at.isoformat() if product.created_at else None,
        "updated_at": product.updated_at.isoformat() if product.updated_at else None,
        "category": None,
        "images": []
    }

@router.get("/slug/{slug}")
async def get_product_by_slug(slug: str, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.slug == slug).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Convert to dictionary to avoid Pydantic validation issues
    return {
        "id": product.id,
        "name": product.name,
        "slug": product.slug,
        "description": product.description,
        "price": str(product.price),
        "stock": product.stock,
        "available": product.available,
        "material": product.material,
        "dimensions": product.dimensions,
        "weight": str(product.weight),
        "color": product.color,
        "meta_description": product.meta_description or "",
        "meta_keywords": product.meta_keywords or "",
        "category_id": product.category_id,
        "created_at": product.created_at.isoformat() if product.created_at else None,
        "updated_at": product.updated_at.isoformat() if product.updated_at else None,
        "category": None,
        "images": []
    }

@router.post("/", response_model=ProductResponse)
async def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    # Check if category exists
    category = db.query(Category).filter(Category.id == product.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    db_product = Product(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db)
):
    # Get product with category and images loaded
    db_product = db.query(Product).options(
        joinedload(Product.category),
        joinedload(Product.images)
    ).filter(Product.id == product_id).first()
    
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Check if category exists if provided
    if product.category_id:
        category = db.query(Category).filter(Category.id == product.category_id).first()
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
    
    # Update the product
    update_data = product.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_product, field, value)
    
    try:
        db.commit()
        db.refresh(db_product)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
    return ProductResponse(
        id=db_product.id,
        name=db_product.name,
        slug=db_product.slug,
        description=db_product.description,
        price=db_product.price,
        stock=db_product.stock,
        available=db_product.available,
        material=db_product.material,
        dimensions=db_product.dimensions,
        weight=db_product.weight,
        color=db_product.color,
        meta_description=db_product.meta_description,
        meta_keywords=db_product.meta_keywords,
        category_id=db_product.category_id,
        created_at=db_product.created_at,
        updated_at=db_product.updated_at,
        category=db_product.category,
        images=db_product.images
    )

@router.delete("/{product_id}")
async def delete_product(product_id: int, db: Session = Depends(get_db)):
    # Get product with related images
    product = db.query(Product).options(
        joinedload(Product.images),
        joinedload(Product.cart_items),
        joinedload(Product.order_items)
    ).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    try:
        # Check if product has any orders
        if product.order_items:
            # Instead of deleting, maybe just mark as unavailable
            product.available = False
            db.commit()
            return {"message": "Product has orders. Marked as unavailable instead of deleting."}
        
        # Delete related cart items first
        if product.cart_items:
            for cart_item in product.cart_items:
                db.delete(cart_item)
        
        # Delete related images first
        if product.images:
            for image in product.images:
                db.delete(image)
        
        # Now delete the product
        db.delete(product)
        db.commit()
        return {"message": "Product and related items deleted successfully"}
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# Product Image endpoints
@router.get("/{product_id}/images", response_model=List[ProductImageResponse])
async def get_product_images(
    product_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    # Check if product exists
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Get images with ordering
    images = db.query(ProductImage).filter(
        ProductImage.product_id == product_id
    ).order_by(
        ProductImage.is_main.desc(),
        ProductImage.display_order.asc(),
        ProductImage.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return images

@router.get("/images/{image_id}", response_model=ProductImageResponse)
async def get_product_image(image_id: int, db: Session = Depends(get_db)):
    image = db.query(ProductImage).filter(ProductImage.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    return image

@router.post("/{product_id}/bulk-images", response_model=BulkImageUploadResponse)
async def create_product_images(
    product_id: int,
    files: List[UploadFile] = File(...),
    alt_text: str = Form(None),
    db: Session = Depends(get_db)
):
    """Create multiple product images with optimization and metadata extraction."""
    # Check if product exists
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    successful_uploads = []
    failed_uploads = []
    
    for index, file in enumerate(files):
        file_path = None
        try:
            # Read the file into memory
            contents = await file.read()
            file_size = len(contents)
            
            # Validate file size (max 5MB)
            max_size = 5 * 1024 * 1024  # 5MB in bytes
            if file_size > max_size:
                failed_uploads.append({
                    "filename": file.filename,
                    "error": "File size too large. Maximum size allowed is 5MB."
                })
                continue
            
            # Validate file type
            if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
                failed_uploads.append({
                    "filename": file.filename,
                    "error": "Invalid file type. Only JPEG, PNG and WebP images are allowed."
                })
                continue
            
            # Process image
            try:
                img = Image.open(io.BytesIO(contents))
                original_width, original_height = img.size
                original_format = img.format
                
                # Validate dimensions
                if original_width < 200 or original_height < 200:
                    failed_uploads.append({
                        "filename": file.filename,
                        "error": "Image dimensions too small. Minimum size is 200x200 pixels."
                    })
                    continue
                
                if original_width > 4000 or original_height > 4000:
                    failed_uploads.append({
                        "filename": file.filename,
                        "error": "Image dimensions too large. Maximum size is 4000x4000 pixels."
                    })
                    continue
                
                # Create product_images directory if it doesn't exist
                upload_dir = Path("media/products")
                upload_dir.mkdir(parents=True, exist_ok=True)
                
                # Create unique filename
                file_name = f"{product.slug}_{os.urandom(4).hex()}.webp"
                file_path = upload_dir / file_name
                
                try:
                    # Convert to RGB if needed
                    if img.mode in ('RGBA', 'P'):
                        img = img.convert('RGB')
                    
                    # Optimize dimensions
                    max_dimension = 1200
                    img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
                    optimized_width, optimized_height = img.size
                    
                    # Save optimized image
                    img.save(file_path, format='WEBP', quality=85, method=6)
                    optimized_size = file_path.stat().st_size
                    
                    # Set main image (first successful upload becomes main)
                    is_main = index == 0 and len(successful_uploads) == 0
                    if is_main:
                        # Unset other main images
                        db.query(ProductImage).filter(
                            ProductImage.product_id == product_id,
                            ProductImage.is_main == True
                        ).update({"is_main": False})
                    
                    # Create database record with metadata
                    db_image = ProductImage(
                        product_id=product_id,
                        image=f"products/{file_name}",
                        alt_text=alt_text,
                        is_main=is_main,
                        display_order=len(successful_uploads),
                        width=optimized_width,
                        height=optimized_height,
                        file_size=optimized_size,
                        format='WEBP'
                    )
                    
                    db.add(db_image)
                    db.commit()
                    db.refresh(db_image)
                    successful_uploads.append(db_image)
                    
                except Exception as save_error:
                    # Clean up file if it was created
                    if file_path and file_path.exists():
                        file_path.unlink()
                    failed_uploads.append({
                        "filename": file.filename,
                        "error": f"Error saving image: {str(save_error)}"
                    })
                    db.rollback()
                    continue
                    
            except Exception as img_error:
                failed_uploads.append({
                    "filename": file.filename,
                    "error": f"Error processing image: {str(img_error)}"
                })
                continue
                
        except Exception as e:
            # Clean up file if it was created
            if file_path and file_path.exists():
                file_path.unlink()
            failed_uploads.append({
                "filename": file.filename,
                "error": f"Unexpected error: {str(e)}"
            })
            continue
    
    return BulkImageUploadResponse(
        successful_uploads=successful_uploads,
        failed_uploads=failed_uploads,
        total_uploaded=len(successful_uploads),
        total_failed=len(failed_uploads)
    )

@router.post("/{product_id}/images", response_model=ProductImageResponse)
async def create_product_image(
    product_id: int,
    file: UploadFile = File(...),
    alt_text: str = Form(None),
    is_main: bool = Form(False),
    display_order: int = Form(0),
    db: Session = Depends(get_db)
):
    """Create a new product image with optimization and metadata extraction."""
    file_path = None
    try:
        # Check if product exists
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # Validate file type
        if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only JPEG, PNG and WebP images are allowed."
            )

        # Read the file into memory
        contents = await file.read()
        file_size = len(contents)
        
        # Validate file size (max 5MB)
        max_size = 5 * 1024 * 1024  # 5MB in bytes
        if file_size > max_size:
            raise HTTPException(
                status_code=400,
                detail=f"File size too large. Maximum size allowed is 5MB."
            )
        
        # Open and validate image
        try:
            img = Image.open(io.BytesIO(contents))
            original_width, original_height = img.size
            original_format = img.format
            
            # Minimum dimensions: 200x200
            # Maximum dimensions: 4000x4000
            if original_width < 200 or original_height < 200:
                raise HTTPException(
                    status_code=400,
                    detail="Image dimensions too small. Minimum size is 200x200 pixels."
                )
            if original_width > 4000 or original_height > 4000:
                raise HTTPException(
                    status_code=400,
                    detail="Image dimensions too large. Maximum size is 4000x4000 pixels."
                )
                
            # Create product_images directory if it doesn't exist
            upload_dir = Path("media/products")
            upload_dir.mkdir(parents=True, exist_ok=True)
            
            # Create unique filename
            file_name = f"{product.slug}_{os.urandom(4).hex()}.webp"
            file_path = upload_dir / file_name
            
            try:
                # Convert to RGB if needed
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                
                # Optimize dimensions
                max_dimension = 1200
                img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
                optimized_width, optimized_height = img.size
                
                # Save optimized image
                img.save(file_path, format='WEBP', quality=85, method=6)
                optimized_size = file_path.stat().st_size

                # If this is set as main image, unset other main images
                if is_main:
                    db.query(ProductImage).filter(
                        ProductImage.product_id == product_id,
                        ProductImage.is_main == True
                    ).update({"is_main": False})
                
                # Create database record with metadata
                db_image = ProductImage(
                    product_id=product_id,
                    image=f"products/{file_name}",
                    alt_text=alt_text,
                    is_main=is_main,
                    display_order=display_order,
                    width=optimized_width,
                    height=optimized_height,
                    file_size=optimized_size,
                    format='WEBP'
                )
                
                db.add(db_image)
                db.commit()
                db.refresh(db_image)
                
                return db_image
                
            except Exception as save_error:
                # Clean up file if it was created
                if file_path and file_path.exists():
                    file_path.unlink()
                raise save_error
                
        except Exception as img_error:
            raise HTTPException(
                status_code=400,
                detail=f"Error processing image: {str(img_error)}"
            )
            
    except HTTPException as http_error:
        raise http_error
    except Exception as e:
        # Clean up file if it was created
        if file_path and file_path.exists():
            file_path.unlink()
        raise HTTPException(
            status_code=500,
            detail=f"Error creating product image: {str(e)}"
        )
    
    try:
        # Create product_images directory if it doesn't exist
        upload_dir = Path("media/products")
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Create unique filename
        file_extension = file.filename.split(".")[-1]
        file_name = f"{product.slug}_{os.urandom(4).hex()}.{file_extension}"
        file_path = upload_dir / file_name
        
        # Optimize and save the image
        # Calculate target size maintaining aspect ratio
        max_dimension = 1200
        target_size = (max_dimension, max_dimension)
        
        # Open image and convert to RGB if needed
        img = Image.open(file.file)
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        
        # Calculate new dimensions maintaining aspect ratio
        img.thumbnail(target_size, Image.Resampling.LANCZOS)
        
        # Quality settings based on format
        format_settings = {
            'JPEG': {'quality': 85, 'optimize': True},
            'PNG': {'optimize': True},
            'WEBP': {'quality': 85, 'method': 6}
        }
        
        # Determine output format (convert everything to WebP for better compression)
        output_format = 'WEBP'
        file_extension = 'webp'
        
        # Save the optimized image
        img.save(file_path, format=output_format, **format_settings[output_format])
            
        # If this is set as main image, unset other main images
        if is_main:
            db.query(ProductImage).filter(
                ProductImage.product_id == product_id,
                ProductImage.is_main == True
            ).update({"is_main": False})
        
        # Create database record
        db_image = ProductImage(
            product_id=product_id,
            image=f"products/{file_name}",
            alt_text=alt_text,
            is_main=is_main,
            display_order=display_order
        )
        
        db.add(db_image)
        db.commit()
        db.refresh(db_image)
        
        return db_image
        
    except Exception as e:
        # Clean up file if database operation fails
        if 'file_path' in locals() and file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/images/{image_id}", response_model=ProductImageResponse)
async def update_product_image(
    image_id: int,
    file: Optional[UploadFile] = File(None),
    alt_text: Optional[str] = Form(None),
    is_main: Optional[bool] = Form(None),
    display_order: Optional[int] = Form(None),
    db: Session = Depends(get_db)
):
    # Get the image record
    image = db.query(ProductImage).filter(ProductImage.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    try:
        # Handle file update if provided
        if file:
            # Validate file type
            if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid file type. Only JPEG, PNG and WebP images are allowed."
                )
            
            # Delete old file
            old_file_path = Path("media") / image.image
            if old_file_path.exists():
                old_file_path.unlink()
            
            # Save new file
            upload_dir = Path("media/products")
            file_extension = file.filename.split(".")[-1]
            file_name = f"{os.urandom(4).hex()}.{file_extension}"
            file_path = upload_dir / file_name
            
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            # Update image path
            image.image = f"products/{file_name}"
        
        # Update other fields if provided
        if alt_text is not None:
            image.alt_text = alt_text
        
        if display_order is not None:
            image.display_order = display_order
        
        if is_main is not None:
            if is_main:
                # Unset other main images for this product
                db.query(ProductImage).filter(
                    ProductImage.product_id == image.product_id,
                    ProductImage.id != image_id,
                    ProductImage.is_main == True
                ).update({"is_main": False})
            image.is_main = is_main
        
        db.commit()
        db.refresh(image)
        return image
        
    except Exception as e:
        db.rollback()
        # Clean up new file if it was created
        if 'file_path' in locals() and file_path.exists():
            file_path.unlink()
        raise HTTPException(
            status_code=500,
            detail=f"Error updating image: {str(e)}"
        )

@router.delete("/images/{image_id}")
async def delete_product_image(image_id: int, db: Session = Depends(get_db)):
    # Get the image record
    image = db.query(ProductImage).filter(ProductImage.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    try:
        # Delete the physical file
        file_path = Path("media") / image.image
        if file_path.exists():
            file_path.unlink()
        
        # If this was the main image, set another image as main
        if image.is_main:
            next_main = db.query(ProductImage).filter(
                ProductImage.product_id == image.product_id,
                ProductImage.id != image_id
            ).order_by(ProductImage.display_order.asc()).first()
            
            if next_main:
                next_main.is_main = True
        
        # Delete the database record
        db.delete(image)
        db.commit()
        
        return {"message": "Image deleted successfully"}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting image: {str(e)}"
        )
    db.delete(image)
    db.commit()
    return {"message": "Image deleted successfully"}
