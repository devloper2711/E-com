import os
import django
import uuid
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from accounts.models import CustomerProfile
from dashboard.models import HomepageBanner, WebsiteSetting
from orders.models import Order, Shipment

def upgrade_seed():
    print("Seeding upgraded admin roles, CMS banners, and website settings...")

    # 1. Ensure Super Admin
    admin_user = User.objects.filter(username='admin').first()
    if admin_user:
        admin_user.is_superuser = True
        admin_user.is_staff = True
        admin_user.save()
        prof, _ = CustomerProfile.objects.get_or_create(user=admin_user)
        prof.role = 'super_admin'
        prof.save()
        print("✓ 'admin' set as Super Admin (unrestricted access)")

    # 2. Create sample staff users for testing RBAC
    staff_accounts = [
        ('prod_mgr', 'Manager@123', 'product_manager', 'Product', 'Manager', 'prodmgr@ecom-audio.demo'),
        ('order_mgr', 'Manager@123', 'order_manager', 'Order', 'Manager', 'ordermgr@ecom-audio.demo'),
        ('support_agent', 'Support@123', 'customer_support', 'Support', 'Agent', 'support@ecom-audio.demo'),
    ]

    for uname, pwd, role, fname, lname, email in staff_accounts:
        u, _ = User.objects.get_or_create(username=uname, defaults={
            'email': email,
            'first_name': fname,
            'last_name': lname,
            'is_staff': True
        })
        u.set_password(pwd)
        u.is_staff = True
        u.save()
        prof, _ = CustomerProfile.objects.get_or_create(user=u)
        prof.role = role
        prof.save()
        print(f"✓ Staff user '{uname}' created with role: {role}")

    # 3. Create default Website Settings
    setting, _ = WebsiteSetting.objects.get_or_create(id=1, defaults={
        'site_name': 'SonicAudio',
        'site_tagline': 'Premium Audiophile Sound Store',
        'contact_email': 'support@ecom-audio.demo',
        'contact_phone': '+91 1800-DEMO-AUDIO',
        'business_address': 'MG Road, Bengaluru, Karnataka, India',
        'currency_symbol': '₹',
        'free_shipping_threshold': Decimal('499.00'),
        'standard_shipping_rate': Decimal('49.00'),
        'gst_percentage': Decimal('18.00'),
        'return_window_days': 7,
        'return_policy': '7 days replacement warranty for any manufacturing defects or transit damage.',
    })
    print(f"✓ Website settings initialized: {setting.site_name}")

    # 4. Create Dynamic Homepage Banners
    if not HomepageBanner.objects.exists():
        banners_data = [
            {
                'title': 'Immerse in Studio Pure Acoustic Clarity',
                'subtitle': 'Flagship active noise cancellation and spatial sound tuned by industry masters.',
                'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=1200&auto=format&fit=crop&q=80',
                'button_text': 'Explore Flagship Audio',
                'button_link': '/products',
                'display_order': 1,
                'is_active': True
            },
            {
                'title': 'Next-Gen True Wireless ANC Earbuds',
                'subtitle': 'LDAC lossless streaming, 50dB active noise cancellation, and up to 48H battery.',
                'image_url': 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=1200&auto=format&fit=crop&q=80',
                'button_text': 'Shop TWS Earbuds',
                'button_link': '/products?category=tws-earbuds',
                'display_order': 2,
                'is_active': True
            },
            {
                'title': 'Outdoor Waterproof Party Sound',
                'subtitle': 'Unleash thunderous concert-grade bass and synchronized 360 RGB lightshows.',
                'image_url': 'https://images.unsplash.com/photo-1545454675-3531b543be5d?w=1200&auto=format&fit=crop&q=80',
                'button_text': 'Shop Bluetooth Speakers',
                'button_link': '/products?category=bluetooth-speakers',
                'display_order': 3,
                'is_active': True
            }
        ]
        for bdata in banners_data:
            HomepageBanner.objects.create(**bdata)
        print(f"✓ Created {len(banners_data)} dynamic homepage banners")

    # 5. Ensure all existing orders have shipment records
    for ord in Order.objects.all():
        if not hasattr(ord, 'shipment'):
            Shipment.objects.create(
                order=ord,
                courier_name='BlueDart Demo Express',
                tracking_number=f"BD-{uuid.uuid4().hex[:10].upper()}",
                status='in_transit' if ord.status == 'shipped' else ('delivered' if ord.status == 'delivered' else 'pending')
            )
    print("✓ All orders linked with tracking and shipment records")

if __name__ == '__main__':
    upgrade_seed()
