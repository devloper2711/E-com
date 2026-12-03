from decimal import Decimal
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from brands.models import Brand
from categories.models import Category
from products.models import Product


class ReviewApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('rev_admin', 'ra@techbazaar.in', 'AdminPass@123')
        CustomerProfile.objects.create(user=self.admin, role='super_admin', is_profile_complete=True)
        self.user1 = User.objects.create_user('rev_user1', 'ru1@example.com', 'CustPass@123')
        CustomerProfile.objects.create(user=self.user1, role='customer', is_profile_complete=True)
        self.user2 = User.objects.create_user('rev_user2', 'ru2@example.com', 'CustPass@123')
        CustomerProfile.objects.create(user=self.user2, role='customer', is_profile_complete=True)

        self.brand = Brand.objects.create(name='OnePlus', slug='oneplus')
        self.cat = Category.objects.create(name='Earbuds', slug='earbuds')
        self.product = Product.objects.create(
            name='OnePlus Buds Pro 2',
            brand=self.brand,
            category=self.cat,
            sku='OP-BP2',
            description='Spatial audio earbuds',
            original_price=Decimal('11999.00'),
            discounted_price=Decimal('9999.00'),
            stock_quantity=10,
            status='published',
            is_active=True,
        )

    def test_review_create_validation_update_delete_and_isolation(self):
        self.client.force_authenticate(user=self.user1)

        # Invalid rating & missing comment
        self.assertEqual(
            self.client.post(f'/api/reviews/product/{self.product.id}/create/', {'rating': 7, 'comment': 'Bad'}, format='json').status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.post(f'/api/reviews/product/{self.product.id}/create/', {'rating': 5, 'comment': ''}, format='json').status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        # Create review
        res = self.client.post(f'/api/reviews/product/{self.product.id}/create/', {
            'rating': 4,
            'title': 'Great sound',
            'comment': 'Very crisp vocals.',
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        rev_id = res.data['id']
        self.assertFalse(res.data['is_verified_purchase'])

        self.product.refresh_from_db()
        self.assertEqual(float(self.product.rating), 4.0)
        self.assertEqual(self.product.review_count, 1)

        # User 2 cannot edit or delete User 1's review
        self.client.force_authenticate(user=self.user2)
        self.assertEqual(self.client.put(f'/api/reviews/{rev_id}/', {'rating': 1, 'comment': 'Hacked'}, format='json').status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.delete(f'/api/reviews/{rev_id}/').status_code, status.HTTP_404_NOT_FOUND)

        # User 1 updates own review
        self.client.force_authenticate(user=self.user1)
        upd = self.client.put(f'/api/reviews/{rev_id}/', {'rating': 5, 'title': 'Amazing', 'comment': 'Updated review'}, format='json')
        self.assertEqual(upd.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(float(self.product.rating), 5.0)

        # User 1 deletes own review
        del_res = self.client.delete(f'/api/reviews/{rev_id}/')
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)
        self.product.refresh_from_db()
        self.assertEqual(self.product.review_count, 0)
