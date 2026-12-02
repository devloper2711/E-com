from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Inventory, StockMovement, Supplier, PurchaseOrder, PurchaseOrderItem
from .serializers import (
    InventorySerializer,
    StockMovementSerializer,
    SupplierSerializer,
    PurchaseOrderSerializer,
    PurchaseOrderItemSerializer
)
from products.models import Product
from accounts.permissions import CanManageInventory
from accounts.audit import log_action

class AdminInventoryListView(generics.ListAPIView):
    permission_classes = [CanManageInventory]
    queryset = Inventory.objects.select_related('product', 'product__brand', 'product__category').all().order_by('stock_quantity')
    serializer_class = InventorySerializer

class AdminStockAdjustmentView(APIView):
    permission_classes = [CanManageInventory]

    def post(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        movement_type = request.data.get('movement_type', 'adjustment')
        delta = int(request.data.get('quantity', 0))
        notes = request.data.get('notes', 'Manual adjustment via dashboard')

        if delta == 0 and 'new_stock' not in request.data:
            return Response({'error': 'Specify non-zero quantity delta or exact new_stock'}, status=status.HTTP_400_BAD_REQUEST)

        prev_stock = product.stock_quantity

        if 'new_stock' in request.data:
            new_stock = max(0, int(request.data['new_stock']))
            delta = new_stock - prev_stock
        else:
            new_stock = max(0, prev_stock + delta)

        product.stock_quantity = new_stock
        product.save(update_fields=['stock_quantity'])

        # Update inventory table as well
        inv, _ = Inventory.objects.get_or_create(product=product)
        inv.stock_quantity = new_stock
        inv.save()

        movement = StockMovement.objects.create(
            product=product,
            movement_type=movement_type,
            quantity=delta,
            previous_stock=prev_stock,
            new_stock=new_stock,
            reference=request.data.get('reference', 'ADMIN-ADJUST'),
            performed_by=request.user,
            notes=notes
        )

        log_action(
            request.user,
            'STOCK_ADJUST',
            'Inventory',
            product.id,
            product.name,
            f"Changed stock from {prev_stock} to {new_stock} ({'+' if delta >= 0 else ''}{delta})",
            request
        )

        return Response(StockMovementSerializer(movement).data, status=status.HTTP_201_CREATED)

class AdminStockMovementListView(generics.ListAPIView):
    permission_classes = [CanManageInventory]
    queryset = StockMovement.objects.select_related('product', 'performed_by').all().order_by('-created_at')
    serializer_class = StockMovementSerializer

# Suppliers Management
class SupplierListCreateView(generics.ListCreateAPIView):
    permission_classes = [CanManageInventory]
    queryset = Supplier.objects.all().order_by('name')
    serializer_class = SupplierSerializer

    def perform_create(self, serializer):
        supplier = serializer.save()
        log_action(self.request.user, 'CREATE_SUPPLIER', 'Suppliers', supplier.id, supplier.name, f"Created supplier {supplier.name}", self.request)

class SupplierDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [CanManageInventory]
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer

    def perform_update(self, serializer):
        supplier = serializer.save()
        log_action(self.request.user, 'UPDATE_SUPPLIER', 'Suppliers', supplier.id, supplier.name, f"Updated supplier {supplier.name}", self.request)

    def perform_destroy(self, instance):
        log_action(self.request.user, 'DELETE_SUPPLIER', 'Suppliers', instance.id, instance.name, f"Deleted supplier {instance.name}", self.request)
        instance.delete()

# Purchase Orders Management
class PurchaseOrderListCreateView(APIView):
    permission_classes = [CanManageInventory]

    def get(self, request):
        pos = PurchaseOrder.objects.select_related('supplier', 'created_by').prefetch_related('items', 'items__product').all().order_by('-order_date')
        status_filter = request.query_params.get('status')
        if status_filter:
            pos = pos.filter(status=status_filter)
        serializer = PurchaseOrderSerializer(pos, many=True)
        return Response(serializer.data)

    def post(self, request):
        data = request.data
        supplier_id = data.get('supplier')
        if not supplier_id:
            return Response({'error': 'Supplier is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            supplier = Supplier.objects.get(pk=supplier_id)
        except Supplier.DoesNotExist:
            return Response({'error': 'Supplier not found'}, status=status.HTTP_404_NOT_FOUND)

        import uuid
        from decimal import Decimal
        po_number = f"PO-{uuid.uuid4().hex[:8].upper()}"

        po = PurchaseOrder.objects.create(
            po_number=po_number,
            supplier=supplier,
            status='ordered',
            notes=data.get('notes', ''),
            expected_delivery=data.get('expected_delivery') or None,
            created_by=request.user
        )

        items_data = data.get('items', [])
        total_subtotal = Decimal('0.00')
        total_tax = Decimal('0.00')

        for item_data in items_data:
            p_id = item_data.get('product')
            qty = int(item_data.get('quantity_ordered', item_data.get('quantity', 1)))
            price = Decimal(str(item_data.get('purchase_price', item_data.get('unit_price', '0.00'))))
            tax_rate = Decimal(str(item_data.get('tax_rate', '18.00')))

            item_sub = price * qty
            item_tax = (item_sub * tax_rate) / Decimal('100.00')
            item_total = item_sub + item_tax

            total_subtotal += item_sub
            total_tax += item_tax

            try:
                prod = Product.objects.get(pk=p_id)
                PurchaseOrderItem.objects.create(
                    purchase_order=po,
                    product=prod,
                    quantity_ordered=qty,
                    quantity_received=0,
                    purchase_price=price,
                    tax_rate=tax_rate,
                    item_total=item_total
                )
            except Product.DoesNotExist:
                continue

        po.total_amount = total_subtotal
        po.tax_amount = total_tax
        po.grand_total = total_subtotal + total_tax
        po.save()

        log_action(request.user, 'CREATE_PURCHASE_ORDER', 'Inventory', po.id, po.po_number, f"PO created for ₹{po.grand_total}", request)
        return Response(PurchaseOrderSerializer(po).data, status=status.HTTP_201_CREATED)

class PurchaseOrderDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [CanManageInventory]
    queryset = PurchaseOrder.objects.select_related('supplier', 'created_by').prefetch_related('items', 'items__product').all()
    serializer_class = PurchaseOrderSerializer

# Goods Receiving Note (GRN) - Inward Stock
class PurchaseOrderReceiveView(APIView):
    permission_classes = [CanManageInventory]

    def post(self, request, pk):
        try:
            po = PurchaseOrder.objects.get(pk=pk)
        except PurchaseOrder.DoesNotExist:
            return Response({'error': 'Purchase order not found'}, status=status.HTTP_404_NOT_FOUND)

        received_items = request.data.get('items', []) # [{'item_id': 1, 'received_qty': 10}, ...]
        if not received_items:
            received_items = [{'item_id': item.id, 'received_qty': item.quantity_ordered - item.quantity_received} for item in po.items.all()]

        notes = request.data.get('notes', 'Goods received at warehouse')

        all_complete = True
        for rec in received_items:
            item_id = rec.get('item_id')
            rec_qty = int(rec.get('received_qty', 0))
            if rec_qty <= 0:
                continue

            try:
                poi = po.items.get(pk=item_id)
            except PurchaseOrderItem.DoesNotExist:
                continue

            poi.quantity_received += rec_qty
            poi.save()

            # Increase product stock
            product = poi.product
            prev_stock = product.stock_quantity
            product.stock_quantity += rec_qty
            product.save(update_fields=['stock_quantity'])

            # Update Inventory record
            inv, _ = Inventory.objects.get_or_create(product=product)
            inv.stock_quantity = product.stock_quantity
            inv.save()

            # Record StockMovement
            StockMovement.objects.create(
                product=product,
                movement_type='stock_in',
                quantity=rec_qty,
                previous_stock=prev_stock,
                new_stock=product.stock_quantity,
                reference=po.po_number,
                performed_by=request.user,
                notes=f"GRN received against {po.po_number}: {notes}"
            )

            if poi.quantity_received < poi.quantity_ordered:
                all_complete = False

        from django.utils import timezone
        po.received_date = timezone.now()
        po.status = 'received' if all_complete else 'partially_received'
        po.save()

        log_action(request.user, 'GOODS_RECEIVING', 'Inventory', po.id, po.po_number, f"GRN processed. Status: {po.status}", request)
        return Response(PurchaseOrderSerializer(po).data)
