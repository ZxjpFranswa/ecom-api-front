from decimal import Decimal
from django.conf import settings
from products.models import Product
from .models import Cart as CartModel, CartItem

class Cart:
    def __init__(self, request):
        """Initialize the cart. Use DB-backed cart for authenticated users, session-based otherwise.
        Also merges session cart into user cart upon login."""
        self.session = request.session
        self.user = getattr(request, 'user', None)

        # Ensure session cart exists
        session_cart = self.session.get(settings.CART_SESSION_ID)
        if session_cart is None:
            session_cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = session_cart

        # If user is authenticated, ensure a DB cart exists and merge session cart ONCE per login
        self.db_cart = None
        if self.user and self.user.is_authenticated:
            self.db_cart, _ = CartModel.objects.get_or_create(user=self.user)
            # Merge session cart into DB cart then clear session cart to avoid repeated merges
            if self.cart:  # only if anonymous session cart has items
                for pid, item in list(self.cart.items()):
                    try:
                        product = Product.objects.get(id=int(pid))
                    except Product.DoesNotExist:
                        continue
                    qty = int(item.get('quantity', 0))
                    if qty <= 0:
                        continue
                    cart_item, created = CartItem.objects.get_or_create(cart=self.db_cart, product=product)
                    cart_item.quantity = qty if created else cart_item.quantity + qty
                    cart_item.save()
                # Clear session cart after merge to prevent automatic increment on subsequent requests
                self.session[settings.CART_SESSION_ID] = {}
                self.cart = {}
                self.save()

    # Internal helpers
    def _sync_session_from_db(self):
        """For authenticated users keep session cart empty to avoid re-merging and duplication."""
        if not self.db_cart:
            return
        self.session[settings.CART_SESSION_ID] = {}
        self.cart = {}
        self.save()

    def add(self, product, quantity=1, override_quantity=False):
        """Add a product to the cart or update its quantity."""
        if self.db_cart:
            cart_item, created = CartItem.objects.get_or_create(
                cart=self.db_cart,
                product=product,
                defaults={"quantity": 0},
            )
            inc = int(quantity)
            if override_quantity:
                cart_item.quantity = max(0, inc)
            else:
                cart_item.quantity = (0 if created else cart_item.quantity) + inc
            if cart_item.quantity <= 0:
                cart_item.delete()
            else:
                cart_item.save()
            self._sync_session_from_db()
            return

        # Session-based
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {
                'quantity': 0,
                'price': str(product.price)
            }
        if override_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity
        self.save()

    def save(self):
        """Mark the session as modified to make sure it gets saved."""
        self.session.modified = True

    def remove(self, product):
        """Remove a product from the cart."""
        if self.db_cart:
            CartItem.objects.filter(cart=self.db_cart, product=product).delete()
            self._sync_session_from_db()
            return
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def __iter__(self):
        """Iterate through the items in the cart and get the products from the database."""
        if self.db_cart:
            for ci in self.db_cart.items.select_related('product').all():
                price = Decimal(ci.product.price)
                yield {
                    'product': ci.product,
                    'price': price,
                    'quantity': ci.quantity,
                    'total_price': price * ci.quantity,
                }
            return

        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        cart = self.cart.copy()
        for product in products:
            cart[str(product.id)]['product'] = product
        for item in cart.values():
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['quantity']
            yield item

    def __len__(self):
        """Count all items in the cart."""
        if self.db_cart:
            return sum(ci.quantity for ci in self.db_cart.items.all())
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        """Calculate the total cost of the items in the cart."""
        if self.db_cart:
            return sum(Decimal(ci.product.price) * ci.quantity for ci in self.db_cart.items.select_related('product').all())
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())

    def clear(self):
        """Empty the cart."""
        if self.db_cart:
            self.db_cart.items.all().delete()
            self._sync_session_from_db()
            return
        if settings.CART_SESSION_ID in self.session:
            del self.session[settings.CART_SESSION_ID]
        self.save()

    def get_item_count(self):
        """Get the total number of items in the cart."""
        if self.db_cart:
            return sum(ci.quantity for ci in self.db_cart.items.all())
        return sum(item['quantity'] for item in self.cart.values())

    def get_quantity(self, product: Product) -> int:
        """Return current quantity of a product in the cart."""
        if self.db_cart:
            try:
                return self.db_cart.items.get(product=product).quantity
            except CartItem.DoesNotExist:
                return 0
        return int(self.cart.get(str(product.id), {}).get('quantity', 0))
