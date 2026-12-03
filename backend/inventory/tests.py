from decimal import Decimal
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from brands.models import Brand
from categories.models import Category
from products.models import Product


class InventoryProcurementApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('inv_admin', 'ia@techbazaar.in', 'AdminPass@123')
        CustomerProfile.objects.create(user=self.admin, role='super_admin', is_profile_complete=True)
        self.customer = User.objects.create_user('inv_cust', 'ic@example.com', 'CustPass@123')
        CustomerProfile.objects.create(user=self.customer, role='customer', is_profile_complete=True)
        self.brand = Brand.objects.create(name='Samsung', slug='samsung')
        self.cat = Category.objects.create(name='Earbuds', slug='earbuds')
        self.product = Product.objects.create(
            name='Galaxy Buds 3',
            brand=self.brand,
            category=self.cat,
            sku='SAM-GB3',
            description='Wireless buds',
            original_price=Decimal('14999.00'),
            discounted_price=Decimal('12999.00'),
            stock_quantity=10,
            status='published',
            is_active=True,
        )

    def test_stock_adjustment_supplier_po_and_grn(self):
        self.client.force_authenticate(user=self.customer)
        self.assertEqual(self.client.get('/api/inventory/admin/').status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.admin)
        adj = self.client.post(f'/api/inventory/admin/{self.product.id}/adjust/', {'quantity': 5, 'movement_type': 'stock_in'}, format='json')
        self.assertEqual(adj.status_code, status.HTTP_201_CREATED)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 15)

        sup = self.client.post('/api/inventory/admin/suppliers/', {
            'name': 'TechDistributors India',
            'phone': '+919900001111',
            'email': 'supply@techdist.in',
        }, format='json')
        self.assertEqual(sup.status_code, status.HTTP_201_CREATED)

        po = self.client.post('/api/inventory/admin/purchases/', {
            'supplier': sup.data['id'],
            'items': [{'product': self.product.id, 'quantity': 10, 'unit_price': 8000}],
        }, format='json')
        self.assertEqual(po.status_code, status.HTTP_201_CREATED)

        grn = self.client.post(f"/api/inventory/admin/purchases/{po.data['id']}/receive/")
        self.assertEqual(grn.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 25)
