from rest_framework import serializers
from .models import Inventory, StockMovement, Supplier, PurchaseOrder, PurchaseOrderItem
from products.serializers import ProductListSerializer

class InventorySerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)
    sku = serializers.CharField(source='product.sku', read_only=True)

    class Meta:
        model = Inventory
        fields = ['id', 'product', 'product_name', 'sku', 'stock_quantity', 'low_stock_threshold', 'last_restocked']

class StockMovementSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    performed_by_name = serializers.CharField(source='performed_by.username', read_only=True)

    class Meta:
        model = StockMovement
        fields = [
            'id', 'product', 'product_name', 'movement_type', 'quantity',
            'previous_stock', 'new_stock', 'reference', 'performed_by_name',
            'notes', 'created_at'
        ]

class SupplierSerializer(serializers.ModelSerializer):
    purchase_orders_count = serializers.IntegerField(source='purchase_orders.count', read_only=True)

    class Meta:
        model = Supplier
        fields = ['id', 'name', 'contact_person', 'phone', 'email', 'address', 'gstin', 'status', 'purchase_orders_count', 'created_at']

class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)

    class Meta:
        model = PurchaseOrderItem
        fields = ['id', 'product', 'product_name', 'product_sku', 'quantity_ordered', 'quantity_received', 'purchase_price', 'tax_rate', 'item_total']

class PurchaseOrderSerializer(serializers.ModelSerializer):
    items = PurchaseOrderItemSerializer(many=True, read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'po_number', 'supplier', 'supplier_name', 'status',
            'total_amount', 'tax_amount', 'grand_total', 'notes',
            'created_by', 'created_by_name', 'order_date', 'expected_delivery',
            'received_date', 'items'
        ]
