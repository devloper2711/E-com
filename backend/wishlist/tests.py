from decimal import Decimal
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from brands.models import Brand
from categories.models import Category
from products.models import Product


class WishlistApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user('wish_user', 'wish@example.com', 'WishPass@123')
        CustomerProfile.objects.create(user=self.user, role='customer', is_profile_complete=True)
        self.brand = Brand.objects.create(name='realme', slug='realme')
        self.cat = Category.objects.create(name='Neckbands', slug='neckbands')
        self.product = Product.objects.create(
            name='realme Buds Wireless 3',
            brand=self.brand,
            category=self.cat,
            sku='REALME-W3',
            description='ANC neckband',
            original_price=Decimal('2999.00'),
            discounted_price=Decimal('1799.00'),
            discount_percentage=40,
            stock_quantity=5,
            status='published',
            is_active=True,
        )

    def test_wishlist_toggle_remove_and_move_to_cart(self):
        self.assertEqual(self.client.get('/api/wishlist/').status_code, status.HTTP_401_UNAUTHORIZED)

        self.client.force_authenticate(user=self.user)
        # Missing product_id
        self.assertEqual(self.client.post('/api/wishlist/toggle/', {}, format='json').status_code, status.HTTP_400_BAD_REQUEST)
        # Invalid product_id
        self.assertEqual(self.client.post('/api/wishlist/toggle/', {'product_id': 999999}, format='json').status_code, status.HTTP_404_NOT_FOUND)

        # Add to wishlist
        res = self.client.post('/api/wishlist/toggle/', {'product_id': self.product.id}, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['status'], 'added')

        wl = self.client.get('/api/wishlist/')
        self.assertEqual(wl.data['count'], 1)
        item_id = wl.data['items'][0]['id']

        # Move to cart atomically
        mv = self.client.post(f'/api/wishlist/item/{item_id}/move-to-cart/')
        self.assertEqual(mv.status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/api/wishlist/').data['count'], 0)
        self.assertEqual(self.client.get('/api/cart/').data['total_items'], 1)
