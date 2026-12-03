from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile, Address


class AccountsAndSecurityTests(APITestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username='admin_test',
            email='admin_test@techbazaar.in',
            password='AdminPass@123',
        )
        CustomerProfile.objects.create(user=self.admin_user, role='super_admin', is_profile_complete=True)

        self.prod_mgr = User.objects.create_user(
            username='prod_mgr_test',
            email='pm@techbazaar.in',
            password='ManagerPass@123',
            is_staff=True,
        )
        CustomerProfile.objects.create(user=self.prod_mgr, role='product_manager', is_profile_complete=True)

        self.customer = User.objects.create_user(
            username='cust_test',
            email='cust@example.com',
            password='CustPass@123',
            first_name='Aarav',
            last_name='Sharma',
        )
        CustomerProfile.objects.create(user=self.customer, role='customer', phone='+919876543210', is_profile_complete=True)

    def test_register_login_refresh_profile_password_logout(self):
        # Register
        reg = self.client.post('/api/accounts/register/', {
            'username': 'newbuyer',
            'email': 'newbuyer@example.com',
            'password': 'StrongPassword@123',
            'first_name': 'Neha',
            'last_name': 'Patel',
            'phone': '+919988776655',
        }, format='json')
        self.assertEqual(reg.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', reg.data)
        self.assertIn('refresh', reg.data)

        # Login
        login = self.client.post('/api/accounts/login/', {
            'username': 'newbuyer',
            'password': 'StrongPassword@123',
        }, format='json')
        self.assertEqual(login.status_code, status.HTTP_200_OK)
        access = login.data['access']
        refresh = login.data['refresh']

        # Refresh token
        ref_res = self.client.post('/api/accounts/refresh/', {'refresh': refresh}, format='json')
        self.assertEqual(ref_res.status_code, status.HTTP_200_OK)
        self.assertIn('access', ref_res.data)

        # Profile get & update
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        prof = self.client.get('/api/accounts/profile/')
        self.assertEqual(prof.status_code, status.HTTP_200_OK)
        self.assertEqual(prof.data['username'], 'newbuyer')

        upd = self.client.put('/api/accounts/profile/', {
            'first_name': 'NehaUpdated',
            'phone': '+919111222333',
        }, format='json')
        self.assertEqual(upd.status_code, status.HTTP_200_OK)
        self.assertEqual(upd.data['first_name'], 'NehaUpdated')

        # Change password
        chg = self.client.post('/api/accounts/change-password/', {
            'current_password': 'StrongPassword@123',
            'new_password': 'EvenStronger@456',
        }, format='json')
        self.assertEqual(chg.status_code, status.HTTP_200_OK)

        # Logout
        out = self.client.post('/api/accounts/logout/')
        self.assertEqual(out.status_code, status.HTTP_200_OK)

    def test_addresses_crud_and_isolation(self):
        self.client.force_authenticate(user=self.customer)
        create = self.client.post('/api/accounts/addresses/', {
            'full_name': 'Aarav Sharma',
            'phone': '+919876543210',
            'street_address': '100 Residency Rd',
            'city': 'Bengaluru',
            'state': 'Karnataka',
            'postal_code': '560025',
            'is_default': True,
        }, format='json')
        self.assertEqual(create.status_code, status.HTTP_201_CREATED)
        addr_id = create.data['id']

        # Another user cannot delete customer's address
        self.client.force_authenticate(user=self.prod_mgr)
        self.assertEqual(self.client.delete(f'/api/accounts/addresses/{addr_id}/').status_code, status.HTTP_404_NOT_FOUND)

        self.client.force_authenticate(user=self.customer)
        self.assertEqual(self.client.delete(f'/api/accounts/addresses/{addr_id}/').status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Address.objects.count(), 0)

    def test_rbac_blocks_customers_from_admin_endpoints(self):
        admin_get_endpoints = [
            '/api/products/admin/all/',
            '/api/inventory/admin/',
            '/api/inventory/admin/suppliers/',
            '/api/inventory/admin/purchases/',
            '/api/orders/admin/all/',
            '/api/accounts/admin/customers/',
            '/api/accounts/admin/audit-logs/',
            '/api/dashboard/stats/',
            '/api/dashboard/reports/',
            '/api/dashboard/admin/contact/',
            '/api/coupons/admin/',
            '/api/payments/admin/all/',
            '/api/reviews/admin/all/',
        ]

        # Unauthenticated -> 401
        for url in admin_get_endpoints:
            res = self.client.get(url)
            self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED, f"Expected 401 on {url}, got {res.status_code}")

        # Customer -> 403
        self.client.force_authenticate(user=self.customer)
        for url in admin_get_endpoints:
            res = self.client.get(url)
            self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN, f"Expected 403 on {url}, got {res.status_code}")

        # Product manager can view/create products, but cannot access audit logs or orders
        self.client.force_authenticate(user=self.prod_mgr)
        self.assertEqual(self.client.get('/api/products/admin/all/').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/api/orders/admin/all/').status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get('/api/accounts/admin/audit-logs/').status_code, status.HTTP_403_FORBIDDEN)

        # Super admin can access audit logs & customer list
        self.client.force_authenticate(user=self.admin_user)
        self.assertEqual(self.client.get('/api/accounts/admin/audit-logs/').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/api/accounts/admin/customers/').status_code, status.HTTP_200_OK)

    def test_expired_jwt_rejected(self):
        from datetime import timedelta
        from rest_framework_simplejwt.tokens import AccessToken
        token = AccessToken.for_user(self.customer)
        token.set_exp(lifetime=-timedelta(minutes=5))
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {str(token)}')
        res = self.client.get('/api/accounts/profile/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
