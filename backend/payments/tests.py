import hashlib
import hmac
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from dashboard.models import WebsiteSetting
from orders.models import Order
from payments.models import Payment, PaymentTransaction


class PaymentGatewayStatusTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('pay_admin', 'pa@techbazaar.in', 'AdminPass@123')
        CustomerProfile.objects.create(user=self.admin, role='super_admin', is_profile_complete=True)
        self.customer = User.objects.create_user('pay_cust', 'pc@example.com', 'CustPass@123')
        CustomerProfile.objects.create(user=self.customer, role='customer', is_profile_complete=True)
        WebsiteSetting.objects.create(id=1, site_name='TechBazaar', cod_enabled=True, razorpay_enabled=False)

    def test_gateway_status_and_disabled_online_endpoints(self):
        res = self.client.get('/api/payments/gateway-status/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertFalse(res.data['online_payments_active'])
        self.assertTrue(res.data['cod_enabled'])

        self.client.force_authenticate(user=self.customer)
        self.assertEqual(self.client.get('/api/payments/admin/all/').status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(
            self.client.post('/api/payments/razorpay/create-order/', {'order_number': 'ORD-NONE'}, format='json').status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )
        self.assertEqual(
            self.client.post('/api/payments/razorpay/verify/', {'order_number': 'ORD-NONE'}, format='json').status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    def test_viewer_rbac_refund_and_verify_idempotency(self):
        viewer = User.objects.create_user('pay_viewer', 'pv@techbazaar.in', 'ViewerPass@123', is_staff=True)
        CustomerProfile.objects.create(user=viewer, role='viewer', is_profile_complete=True)

        order = Order.objects.create(
            user=self.customer,
            order_number='ORD-PAY-1001',
            shipping_full_name='Pay Customer',
            shipping_phone='+919876543210',
            shipping_street_address='10 Church St',
            shipping_city='Bengaluru',
            shipping_state='Karnataka',
            shipping_postal_code='560001',
            subtotal=Decimal('1000.00'),
            grand_total=Decimal('1000.00'),
            payment_method='razorpay',
            payment_status='pending',
            status='pending',
        )
        payment = Payment.objects.create(
            order=order,
            method='razorpay',
            gateway_name='razorpay',
            amount=Decimal('1000.00'),
            status='pending',
        )

        # Viewer can read admin payments list, but cannot mutate payment status or refund
        self.client.force_authenticate(user=viewer)
        self.assertEqual(self.client.get('/api/payments/admin/all/').status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.client.put(f'/api/payments/admin/{payment.id}/status/', {'status': 'paid'}, format='json').status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.post(f'/api/payments/admin/{payment.id}/refund/', {'reason': 'Test'}, format='json').status_code,
            status.HTTP_403_FORBIDDEN,
        )

        # Verify HMAC payment idempotently
        setting = WebsiteSetting.objects.get(id=1)
        setting.razorpay_enabled = True
        setting.save(update_fields=['razorpay_enabled'])

        rzp_order_id = 'order_test_123'
        rzp_payment_id = 'pay_test_456'
        sig = hmac.new(b'rzp_secret_test', f'{rzp_order_id}|{rzp_payment_id}'.encode(), hashlib.sha256).hexdigest()

        with override_settings(RAZORPAY_KEY_ID='rzp_test_id', RAZORPAY_KEY_SECRET='rzp_secret_test'):
            self.client.force_authenticate(user=self.customer)
            res1 = self.client.post('/api/payments/razorpay/verify/', {
                'order_number': order.order_number,
                'razorpay_order_id': rzp_order_id,
                'razorpay_payment_id': rzp_payment_id,
                'razorpay_signature': sig,
            }, format='json')
            self.assertEqual(res1.status_code, status.HTTP_200_OK)

            res2 = self.client.post('/api/payments/razorpay/verify/', {
                'order_number': order.order_number,
                'razorpay_order_id': rzp_order_id,
                'razorpay_payment_id': rzp_payment_id,
                'razorpay_signature': sig,
            }, format='json')
            self.assertEqual(res2.status_code, status.HTTP_200_OK)
            self.assertEqual(PaymentTransaction.objects.filter(payment=payment, transaction_type='capture').count(), 1)

        # Super admin can refund once; second refund call is rejected idempotently
        self.client.force_authenticate(user=self.admin)
        ref1 = self.client.post(f'/api/payments/admin/{payment.id}/refund/', {'reason': 'Returned'}, format='json')
        self.assertEqual(ref1.status_code, status.HTTP_200_OK)
        ref2 = self.client.post(f'/api/payments/admin/{payment.id}/refund/', {'reason': 'Duplicate'}, format='json')
        self.assertEqual(ref2.status_code, status.HTTP_400_BAD_REQUEST)
