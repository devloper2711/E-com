from decimal import Decimal
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from brands.models import Brand
from categories.models import Category
from products.models import Product


class CartApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user('cart_user', 'cart@example.com', 'CartPass@123')
        CustomerProfile.objects.create(user=self.user, role='customer', is_profile_complete=True)
        self.brand = Brand.objects.create(name='Noise', slug='noise')
        self.cat = Category.objects.create(name='Smart Audio', slug='smart-audio')
        self.product = Product.objects.create(
            name='Noise Buds VS104',
            brand=self.brand,
            category=self.cat,
            sku='NOISE-104',
            description='True wireless earbuds',
            original_price=Decimal('2000.00'),
            discounted_price=Decimal('1000.00'),
            discount_percentage=50,
            stock_quantity=4,
            status='published',
            is_active=True,
        )

    def test_cart_requires_auth_and_full_crud(self):
        self.assertEqual(self.client.get('/api/cart/').status_code, status.HTTP_401_UNAUTHORIZED)

        self.client.force_authenticate(user=self.user)
        # Missing product_id / bad quantity
        self.assertEqual(self.client.post('/api/cart/add/', {'quantity': 1}, format='json').status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(self.client.post('/api/cart/add/', {'product_id': 999999, 'quantity': 1}, format='json').status_code, status.HTTP_404_NOT_FOUND)

        # Add valid
        add = self.client.post('/api/cart/add/', {'product_id': self.product.id, 'quantity': 2}, format='json')
        self.assertEqual(add.status_code, status.HTTP_200_OK)

        cart = self.client.get('/api/cart/')
        self.assertEqual(cart.status_code, status.HTTP_200_OK)
        self.assertEqual(cart.data['total_items'], 2)
        self.assertEqual(cart.data['subtotal'], 2000.0)
        item_id = cart.data['items'][0]['id']

        # Update quantity beyond stock fails
        self.assertEqual(self.client.put(f'/api/cart/item/{item_id}/', {'quantity': 10}, format='json').status_code, status.HTTP_400_BAD_REQUEST)
        # Valid update
        self.assertEqual(self.client.put(f'/api/cart/item/{item_id}/', {'quantity': 3}, format='json').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/api/cart/').data['total_items'], 3)

        # Delete item
        self.assertEqual(self.client.delete(f'/api/cart/item/{item_id}/delete/').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/api/cart/').data['total_items'], 0)

        # Clear cart
        self.client.post('/api/cart/add/', {'product_id': self.product.id, 'quantity': 1}, format='json')
        self.assertEqual(self.client.post('/api/cart/clear/').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/api/cart/').data['total_items'], 0)
