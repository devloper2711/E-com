import hmac
import hashlib
import uuid
from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import serializers, generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Payment, PaymentTransaction
from orders.models import Order, Refund
from orders.views import is_online_gateway_configured
from dashboard.models import WebsiteSetting
from dashboard.notifications import dispatch_notification
from accounts.audit import log_action
from accounts.permissions import CanManageOrders, IsAdminOrViewer, IsSuperAdminUser


class PaymentTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentTransaction
        fields = ['id', 'gateway', 'transaction_type', 'status', 'reference_id', 'amount', 'notes', 'created_at']


class PaymentSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    customer_username = serializers.CharField(source='order.user.username', read_only=True)
    customer_name = serializers.CharField(source='order.shipping_full_name', read_only=True)
    transactions = PaymentTransactionSerializer(many=True, read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'order', 'order_number', 'customer_username', 'customer_name',
            'method', 'gateway_name', 'currency', 'status', 'transaction_id',
            'razorpay_order_id', 'razorpay_payment_id', 'amount',
            'refund_id', 'refund_status', 'paid_at', 'updated_at', 'notes', 'transactions',
        ]


class PaymentGatewayStatusView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        setting = WebsiteSetting.objects.first()
        env_rzp_id = getattr(settings, 'RAZORPAY_KEY_ID', '').strip()
        env_rzp_sec = getattr(settings, 'RAZORPAY_KEY_SECRET', '').strip()
        env_stripe = getattr(settings, 'STRIPE_SECRET_KEY', '').strip()

        rzp_active = bool(
            (env_rzp_id and env_rzp_sec)
            or (
                setting and setting.razorpay_enabled
                and setting.razorpay_key_id and setting.razorpay_key_secret
                and not setting.razorpay_key_id.startswith('rzp_test_techbazaar')
                and not setting.razorpay_key_secret.startswith('sec_test_techbazaar')
            )
        )
        stripe_active = bool(setting and setting.stripe_enabled and setting.stripe_publishable_key and env_stripe)

        return Response({
            'online_payments_active': rzp_active or stripe_active,
            'razorpay_configured': rzp_active,
            'stripe_configured': stripe_active,
            'cod_enabled': setting.cod_enabled if setting else True,
            'message': (
                'Online payment gateway is active.'
                if (rzp_active or stripe_active)
                else 'No live payment gateway is currently connected. Online payment methods are disabled until Razorpay or Stripe credentials are configured.'
            ),
        })


class AdminPaymentListView(generics.ListAPIView):
    permission_classes = [IsAdminOrViewer]
    serializer_class = PaymentSerializer

    def get_queryset(self):
        qs = Payment.objects.select_related('order', 'order__user').prefetch_related('transactions').all().order_by('-paid_at')
        st = self.request.query_params.get('status')
        if st:
            qs = qs.filter(status=st)
        method = self.request.query_params.get('method')
        if method:
            qs = qs.filter(method=method)
        q = self.request.query_params.get('search')
        if q:
            qs = qs.filter(
                Q(order__order_number__icontains=q) |
                Q(transaction_id__icontains=q) |
                Q(razorpay_payment_id__icontains=q) |
                Q(order__user__username__icontains=q)
            )
        return qs


class AdminPaymentStatusUpdateView(APIView):
    permission_classes = [CanManageOrders | IsSuperAdminUser]

    @transaction.atomic
    def put(self, request, pk):
        try:
            payment = Payment.objects.select_for_update().select_related('order', 'order__user').get(pk=pk)
        except Payment.DoesNotExist:
            return Response({'error': 'Payment record not found'}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get('status')
        notes = request.data.get('notes', '')
        allowed = {'pending', 'paid', 'completed', 'failed', 'refunded', 'cancelled'}
        if new_status not in allowed:
            return Response({'error': f'Invalid status. Allowed: {sorted(allowed)}'}, status=status.HTTP_400_BAD_REQUEST)

        payment.status = new_status
        if notes:
            payment.notes = notes
        payment.save()

        order = payment.order
        order.payment_status = 'paid' if new_status == 'completed' else new_status
        if order.payment_status == 'paid' and order.status == 'pending':
            order.status = 'confirmed'
        order.save(update_fields=['payment_status', 'status'])

        PaymentTransaction.objects.create(
            payment=payment,
            gateway=payment.gateway_name,
            transaction_type='admin_status_update',
            status=new_status,
            reference_id=f"ADM-{uuid.uuid4().hex[:8].upper()}",
            amount=payment.amount,
            notes=notes or f"Admin updated payment status to {new_status}",
        )

        dispatch_notification(
            recipient=order.user,
            audience='customer',
            notification_type='payment_update',
            title=f"Payment Update for {order.order_number}",
            message=f"Payment status for order {order.order_number} is now {order.payment_status.upper()}.",
            related_url='/orders',
        )

        log_action(request.user, 'UPDATE_PAYMENT_STATUS', 'Payments', payment.id, order.order_number, f"Set payment status to {new_status}", request)
        return Response(PaymentSerializer(payment).data)


class RazorpayCreateOrderView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        setting = WebsiteSetting.objects.first()
        if not is_online_gateway_configured(setting):
            return Response({
                'error': 'Online payment gateway is not configured yet. Please use Cash on Delivery or configure Razorpay/Stripe credentials.',
                'gateway_configured': False,
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        order_number = request.data.get('order_number')
        if not order_number:
            return Response({'error': 'Order number is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            order = Order.objects.get(order_number=order_number, user=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        if order.payment_status == 'paid':
            return Response({'error': 'Order is already paid'}, status=status.HTTP_400_BAD_REQUEST)

        key_id = getattr(settings, 'RAZORPAY_KEY_ID', '').strip() or setting.razorpay_key_id
        amount_paise = int(order.grand_total * 100)
        rp_order_id = f"order_{uuid.uuid4().hex[:14]}"

        payment, _ = Payment.objects.get_or_create(
            order=order,
            defaults={'method': 'razorpay', 'gateway_name': 'razorpay', 'amount': order.grand_total, 'status': 'pending'}
        )
        payment.razorpay_order_id = rp_order_id
        payment.method = 'razorpay'
        payment.gateway_name = 'razorpay'
        payment.amount = order.grand_total
        payment.save()

        PaymentTransaction.objects.create(
            payment=payment,
            gateway='razorpay',
            transaction_type='create_order',
            status='pending',
            reference_id=rp_order_id,
            amount=order.grand_total,
            notes='Razorpay order initiated',
        )

        return Response({
            'key_id': key_id,
            'razorpay_order_id': rp_order_id,
            'amount': amount_paise,
            'currency': 'INR',
            'order_number': order.order_number,
            'customer_name': order.shipping_full_name,
            'customer_email': request.user.email or '',
            'customer_phone': order.shipping_phone,
            'gateway_configured': True,
        })


class RazorpayVerifyPaymentView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        setting = WebsiteSetting.objects.first()
        if not is_online_gateway_configured(setting):
            return Response({
                'error': 'Online payment gateway is not configured on this server.',
                'gateway_configured': False,
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        order_number = request.data.get('order_number')
        razorpay_order_id = request.data.get('razorpay_order_id')
        razorpay_payment_id = request.data.get('razorpay_payment_id')
        razorpay_signature = request.data.get('razorpay_signature', '')

        if not order_number or not razorpay_payment_id or not razorpay_signature:
            return Response({'error': 'Missing required payment verification parameters'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            order = Order.objects.select_for_update().get(order_number=order_number, user=request.user)
            payment = Payment.objects.select_for_update().get(order=order)
        except (Order.DoesNotExist, Payment.DoesNotExist):
            return Response({'error': 'Order or payment record not found'}, status=status.HTTP_404_NOT_FOUND)

        if payment.status in ('paid', 'completed') or order.payment_status == 'paid':
            return Response({
                'message': 'Payment already verified.',
                'order_number': order.order_number,
                'payment_status': order.payment_status,
                'transaction_id': payment.transaction_id,
            })

        key_secret = getattr(settings, 'RAZORPAY_KEY_SECRET', '').strip() or setting.razorpay_key_secret
        msg = f"{razorpay_order_id}|{razorpay_payment_id}".encode()
        expected_sig = hmac.new(key_secret.encode(), msg, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected_sig, razorpay_signature):
            payment.status = 'failed'
            payment.save()
            order.payment_status = 'failed'
            order.save(update_fields=['payment_status'])
            PaymentTransaction.objects.create(
                payment=payment,
                gateway='razorpay',
                transaction_type='verify_failed',
                status='failed',
                reference_id=razorpay_payment_id,
                amount=order.grand_total,
                notes='HMAC signature mismatch',
            )
            return Response({'error': 'Payment signature verification failed.'}, status=status.HTTP_400_BAD_REQUEST)

        payment.status = 'paid'
        payment.razorpay_payment_id = razorpay_payment_id
        payment.razorpay_signature = razorpay_signature
        payment.transaction_id = razorpay_payment_id
        payment.paid_at = timezone.now()
        payment.notes = 'Server-side HMAC verified online transaction'
        payment.save()

        order.payment_status = 'paid'
        if order.status == 'pending':
            order.status = 'confirmed'
        order.save(update_fields=['payment_status', 'status'])

        PaymentTransaction.objects.create(
            payment=payment,
            gateway='razorpay',
            transaction_type='capture',
            status='paid',
            reference_id=razorpay_payment_id,
            amount=order.grand_total,
            notes='Payment captured and verified',
        )

        dispatch_notification(
            recipient=request.user,
            audience='customer',
            notification_type='payment_confirmed',
            title=f"Payment Confirmed for {order.order_number}",
            message=f"Your payment of ₹{order.grand_total} (Ref: {razorpay_payment_id}) succeeded.",
            related_url='/orders',
        )

        log_action(request.user, 'VERIFY_PAYMENT', 'Payments', payment.id, order.order_number, f"Verified payment ID: {razorpay_payment_id} for ₹{order.grand_total}", request)

        return Response({
            'message': 'Payment successfully verified!',
            'order_number': order.order_number,
            'payment_status': order.payment_status,
            'transaction_id': payment.transaction_id,
        })


class RazorpayWebhookView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        setting = WebsiteSetting.objects.first()
        if not is_online_gateway_configured(setting):
            return Response(
                {'error': 'Online payment gateway is not configured on this server.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        webhook_secret = (
            getattr(settings, 'RAZORPAY_WEBHOOK_SECRET', '').strip()
            or getattr(settings, 'RAZORPAY_KEY_SECRET', '').strip()
            or (setting.razorpay_key_secret.strip() if setting else '')
        )
        received_sig = request.headers.get('X-Razorpay-Signature', '')
        if not webhook_secret or not received_sig:
            return Response({'error': 'Missing webhook signature.'}, status=status.HTTP_400_BAD_REQUEST)

        expected_sig = hmac.new(webhook_secret.encode(), request.body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected_sig, received_sig):
            return Response({'error': 'Invalid webhook signature.'}, status=status.HTTP_400_BAD_REQUEST)

        payload = request.data
        event = payload.get('event')

        if event == 'order.paid':
            entity = payload.get('payload', {}).get('order', {}).get('entity', {})
            rp_order_id = entity.get('id')
            if rp_order_id:
                try:
                    payment = Payment.objects.get(razorpay_order_id=rp_order_id)
                    if payment.status not in ('paid', 'completed'):
                        payment.status = 'paid'
                        payment.save()
                        payment.order.payment_status = 'paid'
                        payment.order.save(update_fields=['payment_status'])
                        PaymentTransaction.objects.create(
                            payment=payment,
                            gateway='razorpay',
                            transaction_type='webhook',
                            status='paid',
                            reference_id=rp_order_id,
                            amount=payment.amount,
                            raw_payload=payload,
                            notes='Webhook order.paid acknowledged',
                        )
                except Payment.DoesNotExist:
                    pass

        return Response({'status': 'webhook_acknowledged'})


class AdminRefundPaymentView(APIView):
    permission_classes = [CanManageOrders | IsSuperAdminUser]

    @transaction.atomic
    def post(self, request, pk):
        try:
            payment = Payment.objects.select_for_update().select_related('order', 'order__user').get(pk=pk)
            order = Order.objects.select_for_update().get(pk=payment.order_id)
        except Payment.DoesNotExist:
            return Response({'error': 'Payment record not found'}, status=status.HTTP_404_NOT_FOUND)

        if payment.status == 'refunded' or payment.refund_status == 'processed':
            return Response({'error': 'Payment has already been refunded.'}, status=status.HTTP_400_BAD_REQUEST)
        if payment.status not in ('paid', 'completed'):
            return Response({'error': 'Only paid payments can be refunded.'}, status=status.HTTP_400_BAD_REQUEST)

        refund_reason = request.data.get('reason', 'Customer requested return / cancellation')
        refund_id = f"RFND-{uuid.uuid4().hex[:10].upper()}"

        payment.refund_id = refund_id
        payment.refund_status = 'processed'
        payment.status = 'refunded'
        payment.notes = (payment.notes + f" | Refund processed: {refund_reason} (ID: {refund_id})").strip(' |')
        payment.save()

        order.payment_status = 'refunded'
        order.status = 'cancelled'
        order.save(update_fields=['payment_status', 'status'])

        Refund.objects.create(
            order=order,
            user=order.user,
            amount=payment.amount,
            status='processed',
            reason=refund_reason,
            refund_reference=refund_id,
            processed_by=request.user,
        )

        PaymentTransaction.objects.create(
            payment=payment,
            gateway=payment.gateway_name,
            transaction_type='refund',
            status='refunded',
            reference_id=refund_id,
            amount=payment.amount,
            notes=refund_reason,
        )

        dispatch_notification(
            recipient=order.user,
            audience='customer',
            notification_type='refund_update',
            title=f"Refund Processed for {order.order_number}",
            message=f"A refund of ₹{payment.amount} (Ref: {refund_id}) has been processed for order {order.order_number}.",
            related_url='/orders',
        )

        log_action(request.user, 'PROCESS_REFUND', 'Payments', payment.id, order.order_number, f"Refund {refund_id} processed for ₹{payment.amount}", request)

        return Response({
            'message': f"Refund processed successfully for ₹{payment.amount}",
            'refund_id': refund_id,
            'payment': PaymentSerializer(payment).data,
        })
