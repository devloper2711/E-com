from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from brands.models import Brand


class BrandApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('brand_admin', 'ba@techbazaar.in', 'AdminPass@123')
        CustomerProfile.objects.create(user=self.admin, role='super_admin', is_profile_complete=True)
        self.customer = User.objects.create_user('brand_cust', 'bc@example.com', 'CustPass@123')
        CustomerProfile.objects.create(user=self.customer, role='customer', is_profile_complete=True)
        self.brand = Brand.objects.create(name='Sony', slug='sony', is_active=True)

    def test_brand_list_and_detail_by_id_or_slug(self):
        res = self.client.get('/api/brands/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get(f'/api/brands/{self.brand.id}/').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/api/brands/sony/').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/api/brands/nonexistent/').status_code, status.HTTP_404_NOT_FOUND)

    def test_brand_crud_permissions_and_duplicate(self):
        # Customer forbidden
        self.client.force_authenticate(user=self.customer)
        self.assertEqual(self.client.post('/api/brands/', {'name': 'JBL', 'slug': 'jbl'}).status_code, status.HTTP_403_FORBIDDEN)

        # Admin create, update, duplicate check, delete
        self.client.force_authenticate(user=self.admin)
        created = self.client.post('/api/brands/', {'name': 'JBL', 'slug': 'jbl', 'is_active': True}, format='json')
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        brand_id = created.data['id']

        dup = self.client.post('/api/brands/', {'name': 'JBL', 'slug': 'jbl'}, format='json')
        self.assertEqual(dup.status_code, status.HTTP_400_BAD_REQUEST)

        upd = self.client.put(f'/api/brands/{brand_id}/', {'name': 'JBL Audio', 'slug': 'jbl'}, format='json')
        self.assertEqual(upd.status_code, status.HTTP_200_OK)
        self.assertEqual(upd.data['name'], 'JBL Audio')

        delete_res = self.client.delete(f'/api/brands/{brand_id}/')
        self.assertEqual(delete_res.status_code, status.HTTP_204_NO_CONTENT)
