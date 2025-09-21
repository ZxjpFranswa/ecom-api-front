from django.contrib import admin
from .models import Order, OrderItem, ShippingAddress

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product_name', 'price', 'total_price']
    fields = ['product', 'product_name', 'quantity', 'price', 'total_price']

    def total_price(self, obj):
        return obj.total_price
    total_price.short_description = 'Total Price'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_id', 'customer_name', 'customer_email', 'status', 'payment_status', 'total_amount', 'created_at']
    list_filter = ['status', 'payment_status', 'payment_method', 'created_at']
    search_fields = ['order_id', 'billing_email', 'billing_first_name', 'billing_last_name']
    readonly_fields = ['order_id', 'created_at', 'updated_at', 'total_items', 'grand_total']
    ordering = ['-created_at']
    inlines = [OrderItemInline]
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_id', 'user', 'guest_email', 'status', 'payment_status', 'payment_method')
        }),
        ('Billing Information', {
            'fields': ('billing_first_name', 'billing_last_name', 'billing_email', 'billing_phone', 
                      'billing_address', 'billing_city', 'billing_country', 'billing_postal_code')
        }),
        ('Shipping Information', {
            'fields': ('shipping_first_name', 'shipping_last_name', 'shipping_address', 
                      'shipping_city', 'shipping_country', 'shipping_postal_code')
        }),
        ('Pricing', {
            'fields': ('total_amount', 'shipping_cost', 'tax_amount', 'grand_total')
        }),
        ('Payment Details', {
            'fields': ('stripe_payment_intent_id',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'shipped_at', 'delivered_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product_name', 'quantity', 'price', 'total_price']
    list_filter = ['order__created_at']
    search_fields = ['order__order_id', 'product_name', 'product__name']

@admin.register(ShippingAddress)
class ShippingAddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'first_name', 'last_name', 'city', 'country', 'is_default']
    list_filter = ['is_default', 'country', 'created_at']
    search_fields = ['user__username', 'first_name', 'last_name', 'city']

