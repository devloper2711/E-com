from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from dashboard.models import WebsiteSetting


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
