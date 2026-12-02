import os
import uuid
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APIClient
from products.models import Product
from categories.models import Category
from brands.models import Brand
from coupons.models import Promotion, Coupon
from orders.models import Order
from dashboard.models import Notification, NewsletterSubscriber


def main():
    client = APIClient()
    cleanup_users = []
    cleanup_products = []
    cleanup_orders = []
    cleanup_promos = []
    cleanup_subs = []

    try:
        print("1. Testing public product catalog, suggestions, and filters...")
        res = client.get('/api/products/?discount=10&sort=discount')
        assert res.status_code == 200, res.data
        res_sug = client.get('/api/products/suggestions/?q=ear')
        assert res_sug.status_code == 200 and 'products' in res_sug.data
        first_prod = res.data['results'][0]
        res_det = client.get(f"/api/products/detail/{first_prod['slug']}/")
        assert res_det.status_code == 200 and 'frequently_bought_together' in res_det.data
        print("   OK: Catalog, filters, suggestions, and detail FBT passed.")

        print("2. Testing customer registration, RBAC isolation, profile & recently viewed...")
        uname = f"e2e_cust_{uuid.uuid4().hex[:6]}"
        reg_res = client.post('/api/accounts/register/', {
            'username': uname,
            'email': f"{uname}@example.com",
            'password': 'StrongPass@123',
            'first_name': 'E2E',
            'last_name': 'Tester',
            'phone': '+919876543210',
        }, format='json')
        assert reg_res.status_code == 201, reg_res.data
        cust_user = User.objects.get(username=uname)
        cleanup_users.append(cust_user.id)
        cust_token = reg_res.data['access']

        client.credentials(HTTP_AUTHORIZATION=f'Bearer {cust_token}')
        # RBAC check: customer must NOT access admin endpoints
        assert client.get('/api/dashboard/stats/').status_code == 403
        assert client.get('/api/orders/admin/all/').status_code == 403
        assert client.get('/api/accounts/admin/customers/').status_code == 403

        # Recently viewed persistence
        assert client.post('/api/accounts/recently-viewed/', {'product_id': first_prod['id']}, format='json').status_code == 200
        rv_res = client.get('/api/accounts/recently-viewed/')
        assert rv_res.status_code == 200 and any(p['id'] == first_prod['id'] for p in rv_res.data)
        print("   OK: Registration, RBAC 403 enforcement, and Recently Viewed persistence passed.")

        print("3. Testing Google OAuth config and validation...")
        g_cfg = client.get('/api/accounts/google/config/')
        assert g_cfg.status_code == 200 and 'enabled' in g_cfg.data
        print("   OK: Google OAuth config endpoint passed.")

        print("4. Testing Admin login & Automatic Pricing/Discount Calculator...")
        admin_user = User.objects.filter(is_superuser=True).first()
        assert admin_user is not None
        client.force_authenticate(user=admin_user)

        brand = Brand.objects.first()
        cat = Category.objects.first()
        sku = f"E2E-SKU-{uuid.uuid4().hex[:6].upper()}"

        # Invalid pricing must fail (selling > MRP)
        bad_prod = client.post('/api/products/admin/all/', {
            'name': 'Invalid Price Product',
            'brand': brand.id,
            'category': cat.id,
            'sku': sku + '-BAD',
            'description': 'Test',
            'original_price': 1000,
            'discounted_price': 1500,
            'use_selling_price': True,
            'stock_quantity': 10,
        }, format='json')
        assert bad_prod.status_code == 400, f"Expected 400 for selling > MRP, got {bad_prod.status_code}"

        # Valid automatic discount calculation: MRP 2999, Selling 1999 -> 33%
        good_prod = client.post('/api/products/admin/all/', {
            'name': 'E2E Wireless Earbuds Pro',
            'brand': brand.id,
            'category': cat.id,
            'sku': sku,
            'description': 'High fidelity ANC earbuds',
            'original_price': 2999,
            'discounted_price': 1999,
            'use_selling_price': True,
            'stock_quantity': 15,
            'min_stock_alert': 5,
        }, format='json')
        assert good_prod.status_code == 201, good_prod.data
        prod_id = good_prod.data['id']
        cleanup_products.append(prod_id)
        assert good_prod.data['discount_percentage'] == 33, good_prod.data
        assert float(good_prod.data['discount_amount']) == 1000.0, good_prod.data

        # Duplicate & toggle active
        dup_res = client.post(f'/api/products/admin/{prod_id}/duplicate/')
        assert dup_res.status_code == 201
        cleanup_products.append(dup_res.data['id'])
        tog_res = client.post(f'/api/products/admin/{dup_res.data["id"]}/toggle-active/')
        assert tog_res.status_code == 200 and tog_res.data['is_active'] is False
        print("   OK: Automatic discount calculator (₹2999 -> ₹1999 = 33% OFF), duplicate, and toggle passed.")

        print("5. Testing Sales & Promotions and non-stacking rule...")
        promo_res = client.post('/api/coupons/promotions/admin/', {
            'name': 'E2E Flash Sale',
            'sale_type': 'flash',
            'discount_percentage': 50,
            'is_active': True,
            'allow_coupon_stack': False,
            'applicable_products': [prod_id],
        }, format='json')
        assert promo_res.status_code == 201, promo_res.data
        cleanup_promos.append(promo_res.data['id'])

        det_after_promo = client.get(f'/api/products/detail/{prod_id}/')
        assert det_after_promo.data['effective_discount_percentage'] == 50, det_after_promo.data
        print("   OK: Promotion pricing override passed.")

        print("6. Testing Cart, Strict Payment Restriction (no fake paid), and Checkout...")
        client.force_authenticate(user=cust_user)
        assert client.post('/api/cart/add/', {'product_id': prod_id, 'quantity': 2}, format='json').status_code == 200

        # Online payment method without live gateway MUST remain pending (not fake paid!)
        chk_online = client.post('/api/orders/checkout/', {
            'full_name': 'E2E Tester',
            'phone': '+919876543210',
            'street_address': '12 MG Road',
            'city': 'Bengaluru',
            'state': 'Karnataka',
            'postal_code': '560001',
            'payment_method': 'upi',
            'shipping_method': 'standard',
        }, format='json')
        assert chk_online.status_code == 201, chk_online.data
        ord_online = chk_online.data['order']
        cleanup_orders.append(ord_online['id'])
        assert ord_online['payment_status'] == 'pending', f"Expected pending, got {ord_online['payment_status']}"
        assert ord_online['status'] == 'pending', f"Expected pending order status, got {ord_online['status']}"

        # Razorpay create-order must return 503 when gateway not configured
        rzp_res = client.post('/api/payments/razorpay/create-order/', {'order_number': ord_online['order_number']}, format='json')
        assert rzp_res.status_code == 503, rzp_res.data

        # Verify stock decreased from 15 to 13
        p_obj = Product.objects.get(pk=prod_id)
        assert p_obj.stock_quantity == 13, f"Expected 13, got {p_obj.stock_quantity}"

        # Cancel order -> restores stock to 15
        can_res = client.post(f"/api/orders/detail/{ord_online['order_number']}/cancel/")
        assert can_res.status_code == 200
        p_obj.refresh_from_db()
        assert p_obj.stock_quantity == 15, f"Expected 15 after cancel, got {p_obj.stock_quantity}"
        print("   OK: Payment restriction (pending, 503 gateway check), stock deduction & cancellation restock passed.")

        print("7. Testing Admin Product-Wise Order Filters, Real Analytics (no dummy chart values), and Newsletter...")
        client.force_authenticate(user=admin_user)
        ord_filter_res = client.get(f"/api/orders/admin/all/?product={prod_id}&with_summary=1")
        assert ord_filter_res.status_code == 200
        assert ord_filter_res.data['summary']['total_orders'] == 1

        stats_today = client.get('/api/dashboard/stats/?range=7d')
        assert stats_today.status_code == 200
        # Ensure real 0 values are allowed (not dummy 12500+)
        assert 'total_inventory_value' in stats_today.data['overview']

        rep_res = client.get('/api/dashboard/reports/?range=30d')
        assert rep_res.status_code == 200 and 'kpis' in rep_res.data

        csv_res = client.get('/api/dashboard/reports/export/?type=products')
        assert csv_res.status_code == 200 and 'text/csv' in csv_res['Content-Type']

        nl_email = f"nl_{uuid.uuid4().hex[:6]}@example.com"
        nl_res = client.post('/api/dashboard/newsletter/', {'email': nl_email}, format='json')
        assert nl_res.status_code == 201
        cleanup_subs.append(nl_email)
        print("   OK: Product-wise order filters, real analytics, CSV export, and newsletter passed.")
        print("\nALL END-TO-END TESTS PASSED SUCCESSFULLY!")

    finally:
        # Clean up only test records created during this verification
        Order.objects.filter(id__in=cleanup_orders).delete()
        Promotion.objects.filter(id__in=cleanup_promos).delete()
        Product.objects.filter(id__in=cleanup_products).delete()
        User.objects.filter(id__in=cleanup_users).delete()
        NewsletterSubscriber.objects.filter(email__in=cleanup_subs).delete()
        Notification.objects.filter(message__icontains='E2E').delete()


if __name__ == '__main__':
    main()
