from decimal import Decimal
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from brands.models import Brand
from categories.models import Category
from products.models import Product, ProductVariant
from coupons.models import Coupon
from dashboard.models import WebsiteSetting
from inventory.models import StockMovement


class CartCheckoutOrderWorkflowTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('ordadmin', 'oa@techbazaar.in', 'AdminPass@123')
        CustomerProfile.objects.create(user=self.admin, role='super_admin', is_profile_complete=True)

        self.user1 = User.objects.create_user('shopper1', 'shopper1@example.com', 'Shopper@123')
        CustomerProfile.objects.create(user=self.user1, role='customer', is_profile_complete=True)

        self.user2 = User.objects.create_user('shopper2', 'shopper2@example.com', 'Shopper@123')
        CustomerProfile.objects.create(user=self.user2, role='customer', is_profile_complete=True)

        WebsiteSetting.objects.create(
            id=1,
            site_name='TechBazaar',
            store_state='Karnataka',
            cod_enabled=True,
            razorpay_enabled=False,
            free_shipping_threshold=Decimal('499.00'),
            standard_shipping_rate=Decimal('49.00'),
        )

        self.brand = Brand.objects.create(name='boAt', slug='boat')
        self.category = Category.objects.create(name='Wireless Headphones', slug='wireless-headphones')
        self.product = Product.objects.create(
            name='boAt Rockerz 550',
            brand=self.brand,
            category=self.category,
            sku='BOAT-R550-BLK',
            description='Over-ear wireless headphones',
            original_price=Decimal('5000.00'),
            discounted_price=Decimal('2000.00'),
            discount_percentage=60,
            stock_quantity=10,
            status='published',
            is_active=True,
        )
        self.variant = ProductVariant.objects.create(
            product=self.product,
            name='Army Green',
            sku='BOAT-R550-GRN',
            price_modifier=Decimal('100.00'),
            stock_quantity=5,
            is_active=True,
        )
        self.coupon = Coupon.objects.create(
            code='WELCOME10',
            discount_type='percentage',
            discount_value=Decimal('10.00'),
            min_purchase=Decimal('499.00'),
            max_discount=Decimal('500.00'),
            is_active=True,
        )

    def test_cart_variant_coupon_and_cod_checkout(self):
        self.client.force_authenticate(user=self.user1)

        # Add variant to cart
        add_res = self.client.post('/api/cart/add/', {
            'product_id': self.product.id,
            'variant_id': self.variant.id,
            'quantity': 2,
        }, format='json')
        self.assertEqual(add_res.status_code, status.HTTP_200_OK)

        # Exceeding variant stock fails
        over_res = self.client.post('/api/cart/add/', {
            'product_id': self.product.id,
            'variant_id': self.variant.id,
            'quantity': 10,
        }, format='json')
        self.assertEqual(over_res.status_code, status.HTTP_400_BAD_REQUEST)

        # Verify server-computed cart totals (2 * (2000 + 100) = 4200)
        cart_res = self.client.get('/api/cart/')
        self.assertEqual(cart_res.status_code, status.HTTP_200_OK)
        self.assertEqual(cart_res.data['subtotal'], 4200.0)
        self.assertEqual(cart_res.data['items'][0]['variant']['name'], 'Army Green')

        # Apply coupon
        cp_res = self.client.post('/api/coupons/apply/', {'code': 'WELCOME10', 'subtotal': 4200.0}, format='json')
        self.assertEqual(cp_res.status_code, status.HTTP_200_OK)
        self.assertEqual(cp_res.data['discount'], 420.0)

        # Checkout summary preview (intra-state Karnataka vs inter-state Maharashtra + express)
        sum_intra = self.client.post('/api/orders/checkout/summary/', {
            'state': 'Karnataka',
            'shipping_method': 'standard',
            'coupon_code': 'WELCOME10',
        }, format='json')
        self.assertEqual(sum_intra.status_code, status.HTTP_200_OK)
        self.assertTrue(sum_intra.data['stock_valid'])
        self.assertEqual(sum_intra.data['grand_total'], 3780.0)
        self.assertGreater(sum_intra.data['cgst_amount'], 0)
        self.assertEqual(sum_intra.data['igst_amount'], 0.0)

        sum_inter = self.client.post('/api/orders/checkout/summary/', {
            'state': 'Maharashtra',
            'shipping_method': 'express',
            'coupon_code': 'WELCOME10',
        }, format='json')
        self.assertEqual(sum_inter.status_code, status.HTTP_200_OK)
        self.assertTrue(sum_inter.data['is_interstate'])
        self.assertEqual(sum_inter.data['delivery_charge'], 99.0)
        self.assertEqual(sum_inter.data['grand_total'], 3879.0)
        self.assertGreater(sum_inter.data['igst_amount'], 0)

        # COD checkout (intra-state Karnataka -> CGST + SGST)
        chk = self.client.post('/api/orders/checkout/', {
            'full_name': 'Shopper One',
            'phone': '+919876543210',
            'street_address': '42 Indiranagar',
            'city': 'Bengaluru',
            'state': 'Karnataka',
            'postal_code': '560038',
            'shipping_method': 'standard',
            'payment_method': 'cod',
            'coupon_code': 'WELCOME10',
        }, format='json')
        self.assertEqual(chk.status_code, status.HTTP_201_CREATED)
        order_data = chk.data['order']
        self.assertEqual(order_data['status'], 'confirmed')
        self.assertEqual(order_data['payment_status'], 'pending')
        self.assertEqual(float(order_data['grand_total']), 3780.0)
        self.assertGreater(float(order_data['cgst_amount']), 0)
        self.assertEqual(float(order_data['igst_amount']), 0.0)
        self.assertEqual(len(order_data['billing_documents']), 3)

        # Verify stock deduction & cart cleared
        self.product.refresh_from_db()
        self.variant.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 8)
        self.assertEqual(self.variant.stock_quantity, 3)
        self.assertEqual(self.client.get('/api/cart/').data['total_items'], 0)
        self.assertTrue(StockMovement.objects.filter(product=self.product, movement_type='order_fulfilled').exists())

        # User 2 cannot view User 1's order
        self.client.force_authenticate(user=self.user2)
        self.assertEqual(
            self.client.get(f"/api/orders/detail/{order_data['order_number']}/").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        # Admin updates status to delivered, User 1 requests return, Admin processes refund
        self.client.force_authenticate(user=self.admin)
        st_res = self.client.put(f"/api/orders/admin/{order_data['id']}/status/", {'status': 'delivered'}, format='json')
        self.assertEqual(st_res.status_code, status.HTTP_200_OK)

        self.client.force_authenticate(user=self.user1)
        ret_res = self.client.post(f"/api/orders/detail/{order_data['order_number']}/return/", {
            'reason': 'Defective unit',
            'description': 'Left earcup has static noise.',
        }, format='json')
        self.assertEqual(ret_res.status_code, status.HTTP_201_CREATED)

    def test_online_payment_excluded_and_never_faked(self):
        self.client.force_authenticate(user=self.user1)
        self.client.post('/api/cart/add/', {'product_id': self.product.id, 'quantity': 1}, format='json')

        chk = self.client.post('/api/orders/checkout/', {
            'full_name': 'Shopper One',
            'phone': '+919876543210',
            'street_address': '42 MG Road',
            'city': 'Mumbai',
            'state': 'Maharashtra',
            'postal_code': '400001',
            'payment_method': 'upi',
        }, format='json')
        self.assertEqual(chk.status_code, status.HTTP_201_CREATED)
        ord_data = chk.data['order']
        self.assertEqual(ord_data['status'], 'pending')
        self.assertEqual(ord_data['payment_status'], 'pending')

        # Gateway endpoints must reject with 503 when not configured
        self.assertEqual(
            self.client.post('/api/payments/razorpay/create-order/', {'order_number': ord_data['order_number']}, format='json').status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )
        self.assertEqual(
            self.client.post('/api/payments/razorpay/webhook/', {'event': 'order.paid'}, format='json').status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )

        # Cancel restores stock
        can = self.client.post(f"/api/orders/detail/{ord_data['order_number']}/cancel/")
        self.assertEqual(can.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 10)
