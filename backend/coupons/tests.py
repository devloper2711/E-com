from datetime import timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from coupons.models import Coupon


class CouponApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('cp_admin', 'cpa@techbazaar.in', 'AdminPass@123')
        CustomerProfile.objects.create(user=self.admin, role='super_admin', is_profile_complete=True)
        self.user = User.objects.create_user('cp_user', 'cpu@example.com', 'CustPass@123')
        CustomerProfile.objects.create(user=self.user, role='customer', is_profile_complete=True)

        self.valid_coupon = Coupon.objects.create(
            code='TECH10',
            discount_type='percentage',
            discount_value=Decimal('10.00'),
            min_purchase=Decimal('999.00'),
            max_discount=Decimal('500.00'),
            expiry_date=timezone.now() + timedelta(days=30),
            is_active=True,
        )
        self.expired_coupon = Coupon.objects.create(
            code='EXPIRED50',
            discount_type='percentage',
            discount_value=Decimal('50.00'),
            min_purchase=Decimal('100.00'),
            max_discount=Decimal('500.00'),
            expiry_date=timezone.now() - timedelta(days=1),
            is_active=True,
        )

    def test_available_validate_apply_and_remove_coupons(self):
        avail = self.client.get('/api/coupons/available/')
        self.assertEqual(avail.status_code, status.HTTP_200_OK)
        codes = [c['code'] for c in avail.data]
        self.assertIn('TECH10', codes)
        self.assertNotIn('EXPIRED50', codes)

        self.client.force_authenticate(user=self.user)
        # Below minimum purchase
        low = self.client.post('/api/coupons/validate/', {'code': 'TECH10', 'subtotal': 500}, format='json')
        self.assertEqual(low.status_code, status.HTTP_400_BAD_REQUEST)

        # Expired coupon rejected
        exp = self.client.post('/api/coupons/apply/', {'code': 'EXPIRED50', 'subtotal': 2000}, format='json')
        self.assertEqual(exp.status_code, status.HTTP_400_BAD_REQUEST)

        # Valid coupon
        ok = self.client.post('/api/coupons/apply/', {'code': 'TECH10', 'subtotal': 2000}, format='json')
        self.assertEqual(ok.status_code, status.HTTP_200_OK)
        self.assertEqual(ok.data['discount'], 200.0)

        # Remove coupon
        rem = self.client.post('/api/coupons/remove/')
        self.assertEqual(rem.status_code, status.HTTP_200_OK)
        self.assertEqual(rem.data['discount'], 0.0)
