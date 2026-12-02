from django.contrib import admin
from .models import Inventory, StockMovement

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('product', 'stock_quantity', 'low_stock_threshold', 'last_restocked')

@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'product', 'movement_type', 'quantity', 'previous_stock', 'new_stock', 'reference')
    list_filter = ('movement_type', 'created_at')
    search_fields = ('product__name', 'reference', 'notes')
