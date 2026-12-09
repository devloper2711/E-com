import io
from PIL import Image
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomerProfile
from brands.models import Brand
from categories.models import Category
from products.models import Product


class CatalogProductTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('prodadmin', 'pa@techbazaar.in', 'AdminPass@123')
        CustomerProfile.objects.create(user=self.admin, role='super_admin', is_profile_complete=True)

        self.customer = User.objects.create_user('buyer1', 'buyer1@example.com', 'BuyerPass@123')
        CustomerProfile.objects.create(user=self.customer, role='customer', is_profile_complete=True)

        self.brand = Brand.objects.create(name='Sony', slug='sony', is_featured=True, is_active=True)
        self.category = Category.objects.create(name='TWS Earbuds', slug='tws-earbuds', is_active=True)

        self.product = Product.objects.create(
            name='Sony WF-1000XM5',
            brand=self.brand,
            category=self.category,
            sku='SONY-XM5-01',
            description='Flagship ANC earbuds',
            original_price='24999.00',
            discounted_price='19999.00',
            discount_percentage=20,
            stock_quantity=10,
            is_featured=True,
            status='published',
            is_active=True,
        )

    def test_public_listing_search_filters_and_suggestions(self):
        res = self.client.get('/api/products/?featured=true&in_stock=true&sort=price_low')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['count'], 1)

        sug = self.client.get('/api/products/suggestions/?q=Sony')
        self.assertEqual(sug.status_code, status.HTTP_200_OK)
        self.assertEqual(len(sug.data['products']), 1)

        det = self.client.get(f'/api/products/detail/{self.product.slug}/')
        self.assertEqual(det.status_code, status.HTTP_200_OK)
        self.assertNotIn('purchase_price', det.data)

    def test_draft_product_hidden_from_public(self):
        draft = Product.objects.create(
            name='Secret Prototype',
            brand=self.brand,
            category=self.category,
            sku='SONY-DRAFT-01',
            description='Draft only',
            original_price='9999.00',
            status='draft',
            is_active=False,
        )
        self.assertEqual(self.client.get(f'/api/products/detail/{draft.id}/').status_code, status.HTTP_404_NOT_FOUND)
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.get(f'/api/products/detail/{draft.id}/').status_code, status.HTTP_200_OK)

    def test_admin_product_crud_image_upload_and_variants(self):
        self.client.force_authenticate(user=self.admin)

        # Create product with selling price auto discount
        create_res = self.client.post('/api/products/admin/all/', {
            'name': 'Sony LinkBuds S',
            'brand': self.brand.id,
            'category': self.category.id,
            'sku': 'SONY-LINK-01',
            'description': 'Compact ANC earbuds',
            'original_price': 10000,
            'discounted_price': 7500,
            'use_selling_price': True,
            'stock_quantity': 20,
        }, format='json')
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_res.data['discount_percentage'], 25)
        new_id = create_res.data['id']

        # Upload real PNG image file
        img_buf = io.BytesIO()
        Image.new('RGB', (60, 60), color='gold').save(img_buf, format='PNG')
        img_buf.seek(0)
        uploaded = SimpleUploadedFile('earbuds.png', img_buf.read(), content_type='image/png')
        img_res = self.client.post(
            f'/api/products/admin/{new_id}/upload-image/',
            {'image_file': uploaded, 'alt_text': 'Front View', 'is_primary': 'true'},
            format='multipart',
        )
        self.assertEqual(img_res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(img_res.data['url'].startswith('/media/products/'))

        # Add variant
        var_res = self.client.post(f'/api/products/admin/{new_id}/variants/', {
            'name': 'Desert Sand',
            'sku': 'SONY-LINK-01-SND',
            'price_modifier': 500,
            'stock_quantity': 8,
            'is_active': True,
        }, format='json')
        self.assertEqual(var_res.status_code, status.HTTP_201_CREATED)

        # Toggle active & delete
        tog = self.client.post(f'/api/products/admin/{new_id}/toggle-active/')
        self.assertEqual(tog.status_code, status.HTTP_200_OK)
        self.assertFalse(tog.data['is_active'])

        del_res = self.client.delete(f'/api/products/admin/{new_id}/')
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)

    def test_category_and_brand_delete_protection(self):
        self.client.force_authenticate(user=self.admin)
        cat_del = self.client.delete(f'/api/categories/{self.category.id}/')
        self.assertEqual(cat_del.status_code, status.HTTP_400_BAD_REQUEST)
        brand_del = self.client.delete(f'/api/brands/{self.brand.id}/')
        self.assertEqual(brand_del.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_image_upload_rejected(self):
        self.client.force_authenticate(user=self.admin)
        bad_png = SimpleUploadedFile('spoofed.png', b'not a real png image', content_type='image/png')
        res1 = self.client.post(
            f'/api/products/admin/{self.product.id}/upload-image/',
            {'image_file': bad_png},
            format='multipart',
        )
        self.assertEqual(res1.status_code, status.HTTP_400_BAD_REQUEST)

        bad_ext = SimpleUploadedFile('payload.exe', b'MZ...', content_type='application/octet-stream')
        res2 = self.client.post(
            f'/api/products/admin/{self.product.id}/upload-image/',
            {'image_file': bad_ext},
            format='multipart',
        )
        self.assertEqual(res2.status_code, status.HTTP_400_BAD_REQUEST)
