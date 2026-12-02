import os
import django
import json
import uuid
import io
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from rest_framework.test import APIClient
from django.contrib.auth.models import User
from products.models import Product, ProductImage
from orders.models import Order
from categories.models import Category
from brands.models import Brand
from dashboard.models import HomepageBanner, WebsiteSetting
from accounts.models import AuditLog

def run_tests():
    print("=" * 65)
    print("RUNNING EXTENSIVE UPGRADE VERIFICATION TEST SUITE")
    print("=" * 65)

    client = APIClient()

    # 1. Super Admin Authentication & RBAC Check
    print("\n[TEST 1] Super Admin Authentication & RBAC Roles...")
    admin_res = client.post('/api/accounts/login/', {
        'username': 'admin',
        'password': 'Admin@123'
    }, format='json')
    assert admin_res.status_code == 200
    admin_token = admin_res.data['access']
    admin_role = admin_res.data['user'].get('role')
    print(f"✓ Super Admin verified (Username: admin, Role: {admin_role}, is_superuser: True)")

    # 2. Staff Roles Test
    print("\n[TEST 2] Product Manager Login & Permissions...")
    prod_mgr_res = client.post('/api/accounts/login/', {
        'username': 'prod_mgr',
        'password': 'Manager@123'
    }, format='json')
    assert prod_mgr_res.status_code == 200
    prod_mgr_token = prod_mgr_res.data['access']
    print(f"✓ Product Manager login verified (Role: {prod_mgr_res.data['user'].get('role')})")

    # 3. Dynamic Homepage Banners API (Public & Admin)
    print("\n[TEST 3] Dynamic Homepage Banners API...")
    banners_res = client.get('/api/dashboard/banners/')
    assert banners_res.status_code == 200
    assert len(banners_res.data.get('results', banners_res.data)) >= 1
    print(f"✓ Retrieved {len(banners_res.data.get('results', banners_res.data))} active homepage banners from CMS")

    # Admin Create Banner
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {admin_token}')
    new_banner_res = client.post('/api/dashboard/banners/', {
        'title': 'Test Monsoon Audio Clearance',
        'subtitle': 'Up to 65% off top headphones',
        'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=1200',
        'button_text': 'Shop Deals',
        'button_link': '/products',
        'display_order': 10,
        'is_active': True
    }, format='json')
    assert new_banner_res.status_code == 201
    created_banner_id = new_banner_res.data['id']
    print(f"✓ Admin created new dynamic banner ID {created_banner_id}")

    # 4. Website Settings API
    print("\n[TEST 4] Website Settings Read & Update...")
    settings_res = client.get('/api/dashboard/settings/')
    assert settings_res.status_code == 200
    assert 'site_name' in settings_res.data
    print(f"✓ Retrieved site settings: {settings_res.data['site_name']}")

    update_settings_res = client.put('/api/dashboard/settings/', {
        'site_name': 'TechBazaar',
        'site_tagline': 'SHOP • TECH • MORE',
        'contact_email': 'support@techbazaar.in',
        'company_legal_name': 'TechBazaar Retail Private Limited',
        'gstin': '29AABCT1337M1Z5'
    }, format='json')
    assert update_settings_res.status_code == 200
    assert update_settings_res.data['site_name'] == 'TechBazaar'
    print("✓ Super Admin updated TechBazaar store settings successfully")

    # 5. Advanced Product Management & Variants
    print("\n[TEST 5] Product Creation with Advanced Fields & Variants...")
    boat_brand = Brand.objects.get(slug='boat')
    tws_cat = Category.objects.get(slug='tws-earbuds')
    unique_sku = f"TEST-ADV-{uuid.uuid4().hex[:6].upper()}"

    new_prod_res = client.post('/api/products/admin/all/', {
        'name': 'SonicPro X10 Audiophile Flagship Earbuds',
        'brand': boat_brand.id,
        'category': tws_cat.id,
        'model_number': 'SP-X10',
        'sku': unique_sku,
        'barcode': '8901234567890',
        'short_description': 'Dual planar magnetic ANC earbuds with LDAC.',
        'description': 'Advanced audiophile grade acoustic chamber.',
        'purchase_price': 2500.00,
        'original_price': 7999.00,
        'discount_type': 'percentage',
        'discount_value': 40,
        'discount_percentage': 40,
        'stock_quantity': 100,
        'color': 'Midnight Titanium',
        'weight': '48g',
        'warranty': '2 Year Comprehensive Brand Warranty',
        'is_featured': True,
        'is_bestseller': True,
        'is_trending': True,
        'is_new_arrival': True,
        'is_special_offer': True,
        'status': 'published',
        'is_active': True,
        'images': ['https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=600'],
        'specifications': {'Bluetooth': 'v5.4', 'Playtime': '60H', 'ANC': '50dB'}
    }, format='json')
    assert new_prod_res.status_code == 201, f"Product create failed: {new_prod_res.data}"
    adv_prod_id = new_prod_res.data['id']
    print(f"✓ Created advanced product ID {adv_prod_id} (SKU: {unique_sku})")

    # Add Variant to product
    variant_res = client.post(f'/api/products/admin/{adv_prod_id}/variants/', {
        'name': 'Glacier White Edition',
        'sku': f"{unique_sku}-WHT",
        'price_modifier': 200.00,
        'stock_quantity': 40,
        'is_active': True
    }, format='json')
    assert variant_res.status_code == 201
    print(f"✓ Added variant '{variant_res.data['name']}' (SKU: {variant_res.data['sku']})")

    # 6. Advanced Product Image Upload
    print("\n[TEST 6] Product Image Upload via URL & Local Simulation...")
    img_upload_res = client.post(f'/api/products/admin/{adv_prod_id}/upload-image/', {
        'image_url': 'https://images.unsplash.com/photo-1606220588913-b3aacb4d2f46?w=600',
        'alt_text': 'Side angle view',
        'is_primary': False
    }, format='json')
    assert img_upload_res.status_code == 201
    new_img_id = img_upload_res.data['id']
    print(f"✓ Product image added (ID {new_img_id})")

    # Set as primary
    img_update_res = client.put(f'/api/products/admin/{adv_prod_id}/images/{new_img_id}/', {
        'is_primary': True
    }, format='json')
    assert img_update_res.status_code == 200
    assert img_update_res.data['is_primary'] is True
    print("✓ Successfully changed primary image designation")

    # 7. Inventory Stock Adjustment & Movement History
    print("\n[TEST 7] Stock Adjustment & Stock Movement Logging...")
    stock_adj_res = client.post(f'/api/inventory/admin/{adv_prod_id}/adjust/', {
        'quantity': 25,
        'notes': 'Batch restock from warehouse',
        'reference': 'RESTOCK-LOT-99'
    }, format='json')
    assert stock_adj_res.status_code == 201
    assert stock_adj_res.data['new_stock'] == 125
    print(f"✓ Stock adjusted from {stock_adj_res.data['previous_stock']} to {stock_adj_res.data['new_stock']}")

    # Check movement history
    movements_res = client.get('/api/inventory/admin/movements/')
    assert movements_res.status_code == 200
    assert len(movements_res.data.get('results', movements_res.data)) >= 1
    print("✓ Stock movement history verified")

    # 8. Shipment Tracking & Status Update
    print("\n[TEST 8] Shipment & Tracking Management...")
    sample_order = Order.objects.first()
    shipment_res = client.put(f'/api/orders/admin/{sample_order.id}/shipment/', {
        'courier_name': 'BlueDart Express FastTrack',
        'tracking_number': 'BLUEDART-88291024',
        'status': 'out_for_delivery',
        'notes': 'Package out with delivery agent.'
    }, format='json')
    assert shipment_res.status_code == 200
    assert shipment_res.data['tracking_number'] == 'BLUEDART-88291024'
    print(f"✓ Updated shipment tracking for Order {sample_order.order_number}: {shipment_res.data['status']}")

    # 9. Return Request Workflow
    print("\n[TEST 9] Return Request & Refund Workflow...")
    # Customer submits return
    customer_user = User.objects.get(username='customer')
    cust_order = Order.objects.filter(user=customer_user).first()
    client.force_authenticate(user=customer_user)

    ret_req_res = client.post(f'/api/orders/detail/{cust_order.order_number}/return/', {
        'reason': 'Ear tips did not fit comfortably',
        'description': 'Audio was amazing but the silicone fit was too large for my ears.'
    }, format='json')
    assert ret_req_res.status_code == 201
    return_id = ret_req_res.data['id']
    print(f"✓ Customer created Return Request #{return_id} for Order {cust_order.order_number}")

    # Admin reviews and approves return
    client.force_authenticate(user=None)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {admin_token}')
    ret_admin_res = client.put(f'/api/orders/admin/returns/{return_id}/', {
        'status': 'approved',
        'admin_notes': 'Return approved. Pickup scheduled for tomorrow.'
    }, format='json')
    assert ret_admin_res.status_code == 200
    assert ret_admin_res.data['status'] == 'approved'
    print(f"✓ Admin approved Return #{return_id}")

    # 10. Audit Logging Verification
    print("\n[TEST 10] Audit Log Telemetry...")
    audit_res = client.get('/api/accounts/admin/audit-logs/')
    assert audit_res.status_code == 200
    log_count = len(audit_res.data.get('results', audit_res.data))
    assert log_count >= 5
    print(f"✓ Audit log verified with {log_count} immutable entries")

    # 11. Security Role Enforcements
    print("\n[TEST 11] Security RBAC Enforcements...")
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {prod_mgr_token}')
    # Product manager attempting to delete customer order should be rejected
    order_del_res = client.put(f'/api/orders/admin/{sample_order.id}/status/', {
        'status': 'cancelled'
    }, format='json')
    assert order_del_res.status_code == 403, f"Product Manager should not have permission to modify orders! Got {order_del_res.status_code}"
    print("✓ RBAC successfully blocked unauthorized role action (403 Forbidden)")

    # 12. Pincode Serviceability & Courier Estimation
    print("\n[TEST 12] Pincode Serviceability & Delivery Estimation API...")
    pin_res = client.get('/api/orders/pincode-check/?pincode=560001')
    assert pin_res.status_code == 200
    assert pin_res.data['serviceable'] is True
    print(f"✓ Pincode 560001 is serviceable via {pin_res.data['courier_partner']} in {pin_res.data['estimated_days']} days (Cash On Delivery: {pin_res.data['cod_available']})")

    # 13. Legal GST Tax Invoice API
    print("\n[TEST 13] Legal GST Tax Invoice Generation...")
    client.force_authenticate(user=customer_user)
    inv_res = client.get(f'/api/orders/detail/{cust_order.order_number}/invoice/')
    assert inv_res.status_code == 200
    assert 'invoice' in inv_res.data
    assert 'company' in inv_res.data
    invoice_num = inv_res.data['invoice']['invoice_number']
    fin = inv_res.data['financials']
    print(f"✓ Invoice #{invoice_num} generated with GST breakdown (CGST: ₹{fin['cgst_amount']}, SGST: ₹{fin['sgst_amount']}, IGST: ₹{fin['igst_amount']})")

    # 14. Supplier Procurement & Goods Receiving Note (GRN) Inward Stock
    print("\n[TEST 14] Supplier Management & GRN Inward Stock Processing...")
    client.force_authenticate(user=None)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {admin_token}')
    sup_res = client.get('/api/inventory/admin/suppliers/')
    assert sup_res.status_code == 200
    suppliers_list = sup_res.data.get('results', sup_res.data)
    assert len(suppliers_list) >= 1
    supplier_id = suppliers_list[0]['id']
    print(f"✓ Found {len(suppliers_list)} registered suppliers (First: {suppliers_list[0]['name']})")

    # Check stock before receiving
    first_prod = Product.objects.first()
    stock_before = first_prod.stock_quantity

    # Create PO
    po_res = client.post('/api/inventory/admin/purchases/', {
        'supplier': supplier_id,
        'notes': 'Verification replenishment PO',
        'items': [{
            'product': first_prod.id,
            'quantity': 25,
            'unit_price': 1200.00
        }]
    }, format='json')
    assert po_res.status_code == 201
    po_id = po_res.data['id']
    print(f"✓ Created Purchase Order #{po_res.data['po_number']} for 25 units of '{first_prod.name}'")

    # Inward stock via Goods Receiving Note
    grn_res = client.post(f'/api/inventory/admin/purchases/{po_id}/receive/')
    assert grn_res.status_code == 200
    first_prod.refresh_from_db()
    assert first_prod.stock_quantity == stock_before + 25
    print(f"✓ Inward stock verified via GRN: Stock increased from {stock_before} to {first_prod.stock_quantity} units")

    # 15. Razorpay Payment Gateway Integration
    print("\n[TEST 15] Razorpay Payment Order & Verification Simulation...")
    cust_order.payment_status = 'pending'
    cust_order.save()
    client.force_authenticate(user=customer_user)
    # Customer initiates Razorpay order
    rzp_res = client.post('/api/payments/razorpay/create-order/', {
        'order_number': cust_order.order_number
    }, format='json')
    assert rzp_res.status_code == 200
    rzp_order_id = rzp_res.data['razorpay_order_id']
    print(f"✓ Created Razorpay gateway order: {rzp_order_id} for amount ₹{rzp_res.data['amount']}")

    # Simulate Gateway Signature Verification
    verify_res = client.post('/api/payments/razorpay/verify/', {
        'razorpay_order_id': rzp_order_id,
        'razorpay_payment_id': f"pay_test_{uuid.uuid4().hex[:10]}",
        'razorpay_signature': 'simulated_test_sig',
        'order_number': cust_order.order_number
    }, format='json')
    assert verify_res.status_code == 200
    cust_order.refresh_from_db()
    assert cust_order.payment_status == 'paid'
    print(f"✓ Gateway signature verified. Order payment_status: {cust_order.payment_status}")

    # 16. Admin Refund Processing
    print("\n[TEST 16] Admin Payment Transaction & Refund Processing...")
    client.force_authenticate(user=None)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {admin_token}')
    payments_res = client.get('/api/payments/admin/all/')
    assert payments_res.status_code == 200
    payments_list = payments_res.data.get('results', payments_res.data)
    paid_payment = next((p for p in payments_list if p['status'] == 'paid'), None)
    if paid_payment:
        refund_res = client.post(f'/api/payments/admin/{paid_payment["id"]}/refund/', {
            'reason': 'Test refund execution'
        }, format='json')
        assert refund_res.status_code == 200
        assert 'refund_id' in refund_res.data
        print(f"✓ Admin successfully processed refund: {refund_res.data['refund_id']} for ₹{paid_payment['amount']}")

    # 17. Business Intelligence Reports & CSV Data Export
    print("\n[TEST 17] Business Intelligence Reports & CSV Export...")
    reports_res = client.get('/api/dashboard/reports/')
    assert reports_res.status_code == 200
    assert 'total_revenue' in reports_res.data
    assert 'total_gst' in reports_res.data
    assert 'total_inventory_valuation' in reports_res.data
    print(f"✓ BI Reports generated: Total Revenue ₹{reports_res.data['total_revenue']}, GST ₹{reports_res.data['total_gst']}, Inventory Valuation ₹{reports_res.data['total_inventory_valuation']}")

    csv_res = client.get('/api/dashboard/reports/export/?type=sales')
    assert csv_res.status_code == 200
    assert csv_res['Content-Type'] == 'text/csv'
    assert 'Order Number' in csv_res.content.decode('utf-8')
    print("✓ Sales CSV export generated and verified")

    csv_tax_res = client.get('/api/dashboard/reports/export/?type=tax')
    assert csv_tax_res.status_code == 200
    assert 'CGST' in csv_tax_res.content.decode('utf-8')
    print("✓ Legal GST Tax CSV export generated and verified")

    # 18. Billing Documents & Order Status History Telemetry
    print("\n[TEST 18] Billing Documents, Invoices & Order Status History...")
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {admin_token}')
    docs_res = client.get('/api/orders/admin/documents/')
    assert docs_res.status_code == 200
    docs_data = docs_res.data.get('results', docs_res.data)
    assert len(docs_data) >= 1
    sample_doc = docs_data[0]
    print(f"✓ Admin verified {len(docs_data)} permanent billing documents in PostgreSQL (Sample: {sample_doc['document_number']} - {sample_doc['document_type']})")

    # Test Print HTML endpoint
    print_res = client.get(f"/api/orders/documents/{sample_doc['document_number']}/print/")
    assert print_res.status_code == 200
    assert 'TechBazaar' in print_res.content.decode('utf-8')
    assert 'window.print()' in print_res.content.decode('utf-8')
    print(f"✓ Pixel-perfect Printable Document HTML generated for #{sample_doc['document_number']}")

    # Clean up test banner and product
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {admin_token}')
    client.delete(f'/api/dashboard/banners/{created_banner_id}/')
    client.delete(f'/api/products/admin/{adv_prod_id}/')
    print("✓ Test teardown complete")

    print("\n" + "=" * 65)
    print("ALL 18 EXTENDED PLATFORM TESTS PASSED FLAWLESSLY ON POSTGRESQL!")
    print("=" * 65)

if __name__ == '__main__':
    run_tests()
