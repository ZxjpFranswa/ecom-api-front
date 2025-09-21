from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from products.models import Category, Product, ProductImage
from decimal import Decimal

User = get_user_model()

class Command(BaseCommand):
    help = 'Populate database with sample furniture data'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create superuser
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser(
                username='admin',
                email='admin@furniturestore.com',
                password='admin123',
                first_name='Admin',
                last_name='User',
                role='admin'
            )
            self.stdout.write(f'Created admin user: admin/admin123')
        
        # Create sample customer
        if not User.objects.filter(username='customer').exists():
            customer_user = User.objects.create_user(
                username='customer',
                email='customer@example.com',
                password='customer123',
                first_name='John',
                last_name='Doe',
                role='customer'
            )
            self.stdout.write(f'Created customer user: customer/customer123')
        
        # Create categories
        categories_data = [
            {
                'name': 'Sofas',
                'slug': 'sofas',
                'description': 'Comfortable and stylish sofas for your living room'
            },
            {
                'name': 'Tables',
                'slug': 'tables',
                'description': 'Dining tables, coffee tables, and side tables'
            },
            {
                'name': 'Beds',
                'slug': 'beds',
                'description': 'Comfortable beds and bedroom furniture'
            },
            {
                'name': 'Chairs',
                'slug': 'chairs',
                'description': 'Dining chairs, office chairs, and accent chairs'
            },
            {
                'name': 'Storage',
                'slug': 'storage',
                'description': 'Wardrobes, dressers, and storage solutions'
            }
        ]
        
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(f'Created category: {category.name}')
        
        # Create sample products
        products_data = [
            # Sofas
            {
                'name': 'Modern 3-Seater Sofa',
                'slug': 'modern-3-seater-sofa',
                'category': 'sofas',
                'description': 'A sleek and comfortable 3-seater sofa perfect for modern living rooms. Features high-quality upholstery and sturdy wooden frame.',
                'price': Decimal('899.99'),
                'stock': 15,
                'material': 'fabric',
                'dimensions': '220cm x 85cm x 80cm',
                'weight': Decimal('45.5'),
                'color': 'Gray'
            },
            {
                'name': 'Leather Recliner Sofa',
                'slug': 'leather-recliner-sofa',
                'category': 'sofas',
                'description': 'Premium leather recliner sofa with adjustable positions. Perfect for relaxation and movie nights.',
                'price': Decimal('1299.99'),
                'stock': 8,
                'material': 'leather',
                'dimensions': '200cm x 95cm x 85cm',
                'weight': Decimal('52.0'),
                'color': 'Brown'
            },
            {
                'name': 'Minimalist 2-Seater Loveseat',
                'slug': 'minimalist-2-seater-loveseat',
                'category': 'sofas',
                'description': 'Compact and stylish 2-seater loveseat ideal for small spaces. Clean lines and comfortable cushioning.',
                'price': Decimal('649.99'),
                'stock': 12,
                'material': 'fabric',
                'dimensions': '150cm x 80cm x 75cm',
                'weight': Decimal('32.0'),
                'color': 'Beige'
            },
            
            # Tables
            {
                'name': 'Oak Dining Table',
                'slug': 'oak-dining-table',
                'category': 'tables',
                'description': 'Solid oak dining table that seats 6 people comfortably. Handcrafted with attention to detail.',
                'price': Decimal('1199.99'),
                'stock': 6,
                'material': 'wood',
                'dimensions': '180cm x 90cm x 75cm',
                'weight': Decimal('65.0'),
                'color': 'Natural Oak'
            },
            {
                'name': 'Glass Coffee Table',
                'slug': 'glass-coffee-table',
                'category': 'tables',
                'description': 'Contemporary glass coffee table with metal legs. Perfect centerpiece for modern living rooms.',
                'price': Decimal('299.99'),
                'stock': 20,
                'material': 'glass',
                'dimensions': '120cm x 60cm x 45cm',
                'weight': Decimal('25.5'),
                'color': 'Clear'
            },
            {
                'name': 'Rustic Side Table',
                'slug': 'rustic-side-table',
                'category': 'tables',
                'description': 'Charming rustic side table made from reclaimed wood. Adds character to any room.',
                'price': Decimal('189.99'),
                'stock': 15,
                'material': 'wood',
                'dimensions': '50cm x 50cm x 55cm',
                'weight': Decimal('12.0'),
                'color': 'Rustic Brown'
            },
            
            # Beds
            {
                'name': 'King Size Platform Bed',
                'slug': 'king-size-platform-bed',
                'category': 'beds',
                'description': 'Modern king size platform bed with clean lines. No box spring required.',
                'price': Decimal('799.99'),
                'stock': 10,
                'material': 'wood',
                'dimensions': '208cm x 193cm x 35cm',
                'weight': Decimal('55.0'),
                'color': 'Walnut'
            },
            {
                'name': 'Upholstered Queen Bed',
                'slug': 'upholstered-queen-bed',
                'category': 'beds',
                'description': 'Elegant upholstered queen bed with button-tufted headboard. Luxurious and comfortable.',
                'price': Decimal('949.99'),
                'stock': 7,
                'material': 'fabric',
                'dimensions': '165cm x 208cm x 120cm',
                'weight': Decimal('48.0'),
                'color': 'Charcoal Gray'
            },
            
            # Chairs
            {
                'name': 'Ergonomic Office Chair',
                'slug': 'ergonomic-office-chair',
                'category': 'chairs',
                'description': 'Professional ergonomic office chair with lumbar support and adjustable height.',
                'price': Decimal('349.99'),
                'stock': 25,
                'material': 'fabric',
                'dimensions': '65cm x 65cm x 110cm',
                'weight': Decimal('18.5'),
                'color': 'Black'
            },
            {
                'name': 'Mid-Century Accent Chair',
                'slug': 'mid-century-accent-chair',
                'category': 'chairs',
                'description': 'Stylish mid-century modern accent chair with wooden legs. Perfect for reading nooks.',
                'price': Decimal('429.99'),
                'stock': 14,
                'material': 'fabric',
                'dimensions': '75cm x 70cm x 85cm',
                'weight': Decimal('16.0'),
                'color': 'Mustard Yellow'
            },
            
            # Storage
            {
                'name': '4-Door Wardrobe',
                'slug': '4-door-wardrobe',
                'category': 'storage',
                'description': 'Spacious 4-door wardrobe with hanging space and shelves. Perfect for bedroom storage.',
                'price': Decimal('699.99'),
                'stock': 5,
                'material': 'wood',
                'dimensions': '200cm x 60cm x 220cm',
                'weight': Decimal('85.0'),
                'color': 'White'
            },
            {
                'name': 'Industrial Bookshelf',
                'slug': 'industrial-bookshelf',
                'category': 'storage',
                'description': 'Industrial-style bookshelf with metal frame and wooden shelves. Great for displaying books and decor.',
                'price': Decimal('279.99'),
                'stock': 18,
                'material': 'composite',
                'dimensions': '80cm x 30cm x 180cm',
                'weight': Decimal('28.0'),
                'color': 'Industrial Black'
            }
        ]
        
        for product_data in products_data:
            category = Category.objects.get(slug=product_data['category'])
            product_data['category'] = category
            
            product, created = Product.objects.get_or_create(
                slug=product_data['slug'],
                defaults=product_data
            )
            if created:
                self.stdout.write(f'Created product: {product.name}')
        
        self.stdout.write(
            self.style.SUCCESS('Successfully populated database with sample data!')
        )
        self.stdout.write('Admin login: admin/admin123')
        self.stdout.write('Customer login: customer/customer123')
