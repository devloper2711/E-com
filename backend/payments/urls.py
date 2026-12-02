from django.urls import path
from .views import (
    PaymentGatewayStatusView,
    AdminPaymentListView,
    AdminPaymentStatusUpdateView,
    RazorpayCreateOrderView,
    RazorpayVerifyPaymentView,
    RazorpayWebhookView,
    AdminRefundPaymentView,
)

urlpatterns = [
    path('gateway-status/', PaymentGatewayStatusView.as_view(), name='payment_gateway_status'),
    path('admin/all/', AdminPaymentListView.as_view(), name='admin_payments'),
    path('admin/<int:pk>/status/', AdminPaymentStatusUpdateView.as_view(), name='admin_payment_status_update'),
    path('admin/<int:pk>/refund/', AdminRefundPaymentView.as_view(), name='admin_payment_refund'),
    path('razorpay/create-order/', RazorpayCreateOrderView.as_view(), name='razorpay_create_order'),
    path('razorpay/verify/', RazorpayVerifyPaymentView.as_view(), name='razorpay_verify'),
    path('razorpay/webhook/', RazorpayWebhookView.as_view(), name='razorpay_webhook'),
]
