from django.urls import path
from .views import (
    AdminInventoryListView,
    AdminStockAdjustmentView,
    AdminStockMovementListView,
    SupplierListCreateView,
    SupplierDetailView,
    PurchaseOrderListCreateView,
    PurchaseOrderDetailView,
    PurchaseOrderReceiveView,
)

urlpatterns = [
    path('admin/', AdminInventoryListView.as_view(), name='admin_inventory_list'),
    path('admin/<int:pk>/adjust/', AdminStockAdjustmentView.as_view(), name='admin_stock_adjust'),
    path('admin/movements/', AdminStockMovementListView.as_view(), name='admin_stock_movements'),
    path('admin/suppliers/', SupplierListCreateView.as_view(), name='admin_supplier_list_create'),
    path('admin/suppliers/<int:pk>/', SupplierDetailView.as_view(), name='admin_supplier_detail'),
    path('admin/purchases/', PurchaseOrderListCreateView.as_view(), name='admin_purchase_list_create'),
    path('admin/purchases/<int:pk>/', PurchaseOrderDetailView.as_view(), name='admin_purchase_detail'),
    path('admin/purchases/<int:pk>/receive/', PurchaseOrderReceiveView.as_view(), name='admin_purchase_receive'),
]
