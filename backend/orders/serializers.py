from rest_framework import serializers
from .models import Order, OrderItem, Shipment, ReturnRequest, OrderStatusHistory, BillingDocument, Refund
from accounts.serializers import UserSerializer


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)

    class Meta:
        model = OrderStatusHistory
        fields = ['id', 'order', 'from_status', 'to_status', 'notes', 'created_by', 'created_by_name', 'created_at']


class BillingDocumentSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    customer_name = serializers.CharField(source='user.username', read_only=True)
    document_type_display = serializers.CharField(source='get_document_type_display', read_only=True)

    class Meta:
        model = BillingDocument
        fields = [
            'id', 'document_type', 'document_type_display', 'document_number',
            'order', 'order_number', 'user', 'customer_name',
            'total_amount', 'taxable_amount', 'tax_amount',
            'cgst_amount', 'sgst_amount', 'igst_amount',
            'company_snapshot', 'customer_snapshot', 'items_snapshot',
            'is_cancelled', 'cancellation_reason', 'notes', 'issued_at',
        ]


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            'id', 'product', 'product_name', 'product_sku', 'variant_name',
            'product_image', 'original_unit_price', 'unit_price', 'discount_amount',
            'quantity', 'hsn_code', 'tax_rate', 'tax_amount', 'item_total',
        ]


class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = [
            'id', 'courier_name', 'tracking_number', 'tracking_url',
            'status', 'dispatch_date', 'estimated_delivery', 'delivered_date', 'notes',
        ]


class ReturnRequestSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = ReturnRequest
        fields = [
            'id', 'order', 'order_number', 'user', 'user_name', 'reason',
            'description', 'status', 'admin_notes', 'refund_amount',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class RefundSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    customer_username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Refund
        fields = [
            'id', 'order', 'order_number', 'return_request', 'user', 'customer_username',
            'amount', 'status', 'reason', 'refund_reference', 'processed_by',
            'created_at', 'updated_at',
        ]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    shipment = ShipmentSerializer(read_only=True)
    return_requests = ReturnRequestSerializer(many=True, read_only=True)
    refunds = RefundSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    billing_documents = BillingDocumentSerializer(many=True, read_only=True)
    user = UserSerializer(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'invoice_number', 'user', 'status', 'subtotal',
            'discount_amount', 'delivery_charge', 'gst_amount',
            'cgst_amount', 'sgst_amount', 'igst_amount', 'is_interstate', 'grand_total',
            'shipping_full_name', 'shipping_phone', 'shipping_street_address',
            'shipping_city', 'shipping_state', 'shipping_postal_code', 'shipping_method',
            'billing_full_name', 'billing_street_address', 'billing_city',
            'billing_state', 'billing_postal_code',
            'payment_method', 'payment_status', 'coupon_code', 'internal_notes',
            'items', 'shipment', 'return_requests', 'refunds', 'status_history', 'billing_documents',
            'created_at', 'updated_at',
        ]
