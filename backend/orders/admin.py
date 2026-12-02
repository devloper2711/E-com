from django.contrib import admin
from .models import Order, OrderItem, Shipment, ReturnRequest

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'status', 'grand_total', 'payment_method', 'payment_status', 'created_at')
    list_filter = ('status', 'payment_status', 'payment_method', 'created_at')
    search_fields = ('order_number', 'shipping_full_name', 'shipping_phone', 'user__username')
    inlines = [OrderItemInline]

@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ('order', 'courier_name', 'tracking_number', 'status', 'estimated_delivery')
    list_filter = ('status', 'courier_name')

@admin.register(ReturnRequest)
class ReturnRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'user', 'reason', 'status', 'refund_amount', 'created_at')
    list_filter = ('status', 'created_at')
