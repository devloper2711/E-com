from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from categories.models import Category


class CategoryApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('cat_admin', 'ca@techbazaar.in', 'AdminPass@123')
        CustomerProfile.objects.create(user=self.admin, role='super_admin', is_profile_complete=True)
        self.customer = User.objects.create_user('cat_cust', 'cc@example.com', 'CustPass@123')
        CustomerProfile.objects.create(user=self.customer, role='customer', is_profile_complete=True)
        self.cat = Category.objects.create(name='TWS Earbuds', slug='tws-earbuds', is_active=True)

    def test_category_list_and_detail_by_id_or_slug(self):
        res = self.client.get('/api/categories/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get(f'/api/categories/{self.cat.id}/').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/api/categories/tws-earbuds/').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/api/categories/does-not-exist/').status_code, status.HTTP_404_NOT_FOUND)

    def test_category_crud_permissions_and_subcategory(self):
        self.client.force_authenticate(user=self.customer)
        self.assertEqual(self.client.post('/api/categories/', {'name': 'ANC', 'slug': 'anc'}).status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.admin)
        sub = self.client.post('/api/categories/', {
            'name': 'ANC Earbuds',
            'slug': 'anc-earbuds',
            'parent': self.cat.id,
            'is_active': True,
        }, format='json')
        self.assertEqual(sub.status_code, status.HTTP_201_CREATED)
        self.assertEqual(sub.data['parent'], self.cat.id)

        upd = self.client.put(f"/api/categories/{sub.data['id']}/", {'name': 'Premium ANC', 'slug': 'anc-earbuds'}, format='json')
        self.assertEqual(upd.status_code, status.HTTP_200_OK)
        self.assertEqual(upd.data['name'], 'Premium ANC')

        del_res = self.client.delete(f"/api/categories/{sub.data['id']}/")
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)
