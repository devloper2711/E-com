from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from brands.models import Brand
from categories.models import Category
from products.models import Product
from dashboard.models import ContactMessage


class DashboardHealthContactAndReviewsTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('dashadmin', 'da@techbazaar.in', 'AdminPass@123')
        CustomerProfile.objects.create(user=self.admin, role='super_admin', is_profile_complete=True)
        self.customer = User.objects.create_user('dashcust', 'dc@example.com', 'CustPass@123')
        CustomerProfile.objects.create(user=self.customer, role='customer', is_profile_complete=True)

        self.brand = Brand.objects.create(name='JBL', slug='jbl')
        self.category = Category.objects.create(name='Bluetooth Speakers', slug='bluetooth-speakers')
        self.product = Product.objects.create(
            name='JBL Flip 6',
            brand=self.brand,
            category=self.category,
            sku='JBL-FLIP6-BLK',
            description='Portable waterproof speaker',
            original_price='11999.00',
            discounted_price='8999.00',
            stock_quantity=15,
            status='published',
            is_active=True,
        )

    def test_health_check_and_pincode(self):
        health = self.client.get('/api/health/')
        self.assertEqual(health.status_code, status.HTTP_200_OK)
        self.assertEqual(health.data if hasattr(health, 'data') else health.json(), {'status': 'ok', 'database': 'connected'})

        pin = self.client.get('/api/orders/pincode-check/?pincode=560001')
        self.assertEqual(pin.status_code, status.HTTP_200_OK)
        self.assertTrue(pin.data['serviceable'])

    def test_contact_ticket_and_admin_management(self):
        res = self.client.post('/api/dashboard/contact/', {
            'name': 'Rohan Mehta',
            'email': 'rohan@example.com',
            'phone': '+919800000001',
            'subject': 'Warranty Claim',
            'message': 'Need help downloading GST invoice for warranty.',
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        ticket_id = res.data['ticket']['id']
        self.assertTrue(res.data['ticket_number'].startswith('TKT-'))

        # Customer cannot view all support tickets
        self.client.force_authenticate(user=self.customer)
        self.assertEqual(self.client.get('/api/dashboard/admin/contact/').status_code, status.HTTP_403_FORBIDDEN)

        # Admin lists and resolves ticket
        self.client.force_authenticate(user=self.admin)
        lst = self.client.get('/api/dashboard/admin/contact/')
        self.assertEqual(lst.status_code, status.HTTP_200_OK)
        upd = self.client.put(f'/api/dashboard/admin/contact/{ticket_id}/', {'status': 'resolved'}, format='json')
        self.assertEqual(upd.status_code, status.HTTP_200_OK)
        self.assertEqual(ContactMessage.objects.get(pk=ticket_id).status, 'resolved')

    def test_wishlist_review_newsletter_and_reports(self):
        self.client.force_authenticate(user=self.customer)

        # Wishlist toggle
        w1 = self.client.post('/api/wishlist/toggle/', {'product_id': self.product.id}, format='json')
        self.assertEqual(w1.status_code, status.HTTP_200_OK)
        self.assertEqual(w1.data['status'], 'added')

        # Create review
        rev = self.client.post(f'/api/reviews/product/{self.product.id}/create/', {
            'rating': 5,
            'title': 'Punchy bass!',
            'comment': 'Great outdoor clarity.',
        }, format='json')
        self.assertEqual(rev.status_code, status.HTTP_201_CREATED)

        # Newsletter
        nl = self.client.post('/api/dashboard/newsletter/', {'email': 'fan@example.com'}, format='json')
        self.assertEqual(nl.status_code, status.HTTP_201_CREATED)
        nl2 = self.client.post('/api/dashboard/newsletter/', {'email': 'fan@example.com'}, format='json')
        self.assertEqual(nl2.status_code, status.HTTP_200_OK)

        # Admin analytics & CSV export
        self.client.force_authenticate(user=self.admin)
        stats_res = self.client.get('/api/dashboard/stats/?range=30d')
        self.assertEqual(stats_res.status_code, status.HTTP_200_OK)
        rep_res = self.client.get('/api/dashboard/reports/?range=30d')
        self.assertEqual(rep_res.status_code, status.HTTP_200_OK)
        csv_res = self.client.get('/api/dashboard/reports/export/?type=inventory')
        self.assertEqual(csv_res.status_code, status.HTTP_200_OK)
        self.assertIn('JBL-FLIP6-BLK', csv_res.content.decode('utf-8'))
