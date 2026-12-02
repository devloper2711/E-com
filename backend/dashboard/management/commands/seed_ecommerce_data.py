import os
import random
import uuid
from decimal import Decimal
from datetime import timedelta, date

from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Avg, Sum, Count

from accounts.models import CustomerProfile, Address, AuditLog
from categories.models import Category
from brands.models import Brand
from products.models import Product, ProductImage, ProductSpecification, ProductVariant
from inventory.models import Inventory, StockMovement, Supplier, PurchaseOrder, PurchaseOrderItem
from orders.models import Order, OrderItem, Shipment, ReturnRequest, OrderStatusHistory, BillingDocument
from payments.models import Payment
from coupons.models import Coupon
from reviews.models import Review
from dashboard.models import HomepageBanner, WebsiteSetting


class Command(BaseCommand):
    help = "Seeds comprehensive, realistic, and professionally structured business data for TechBazaar in PostgreSQL."

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear-seed',
            action='store_true',
            help='Clear previously seeded orders, payments, shipments, reviews, and customers before reseeding.'
        )
        parser.add_argument(
            '--if-empty',
            action='store_true',
            help='Only seed when no products exist yet (safe for idempotent first-boot startup).'
        )

    def handle(self, *args, **options):
        if options.get('if_empty') and Product.objects.exists():
            self.stdout.write(self.style.SUCCESS("Database already contains products; skipping initial seed."))
            return

        self.stdout.write(self.style.MIGRATE_HEADING("================================================================="))
        self.stdout.write(self.style.MIGRATE_HEADING("   TECHBAZAAR ENTERPRISE E-COMMERCE SEED SYSTEM (POSTGRESQL)    "))
        self.stdout.write(self.style.MIGRATE_HEADING("================================================================="))

        with transaction.atomic():
            self.seed_website_settings()
            self.seed_homepage_banners()
            self.seed_staff_users()
            self.seed_categories()
            self.seed_brands()
            self.seed_coupons()
            self.seed_additional_products()
            self.seed_suppliers()
            self.seed_purchase_orders()
            customers = self.seed_customers()
            orders = self.seed_orders(customers)
            self.seed_returns_and_refunds(orders)
            self.seed_product_reviews(customers)
            self.seed_stock_movements(orders)

        self.stdout.write(self.style.SUCCESS("\n✓ ALL BUSINESS DATA SUCCESSFULLY POPULATED INTO POSTGRESQL!"))
        self.stdout.write(self.style.SUCCESS("Run 'python manage.py verify_ecommerce_data' to inspect full statistics.\n"))

    # -------------------------------------------------------------------------
    # 1. Website Settings
    # -------------------------------------------------------------------------
    def seed_website_settings(self):
        self.stdout.write("1. Configuring Website Settings & Company Legal Identity...")
        setting, _ = WebsiteSetting.objects.get_or_create(id=1)
        setting.site_name = 'TechBazaar'
        setting.site_tagline = 'SHOP • TECH • MORE'
        setting.company_legal_name = 'TechBazaar Retail Private Limited'
        setting.gstin = '29AABCT1337M1Z5'
        setting.pan_number = 'AABCT1337M'
        setting.contact_email = 'support@techbazaar.in'
        setting.contact_phone = '+91 80 4912 7000'
        setting.business_address = 'TechBazaar Towers, 4th Cross, Koramangala 5th Block, Bengaluru, Karnataka 560095'
        setting.store_state = 'Karnataka'
        setting.razorpay_key_id = 'rzp_test_techbazaar'
        setting.razorpay_key_secret = 'sec_test_techbazaar'
        setting.razorpay_enabled = True
        setting.shiprocket_enabled = True
        setting.shipping_partner_name = 'BlueDart Express & Delhivery'
        setting.currency_symbol = '₹'
        setting.free_shipping_threshold = Decimal('499.00')
        setting.standard_shipping_rate = Decimal('49.00')
        setting.gst_percentage = Decimal('18.00')
        setting.return_window_days = 7
        setting.return_policy = (
            "We offer a 7-day hassle-free replacement or refund guarantee on all genuine electronics. "
            "Products must be returned with all original accessories, warranty cards, and intact packaging."
        )
        setting.privacy_policy = (
            "TechBazaar values your privacy. We process payments via secure 256-bit SSL encrypted gateways and "
            "never store unencrypted customer card details. All data is managed within Indian data compliance frameworks."
        )
        setting.terms_conditions = (
            "All electronic items sold on TechBazaar carry authentic 1-2 Year manufacturer warranties honored across "
            "all authorized brand service centers in India."
        )
        setting.social_facebook = 'https://facebook.com/techbazaar.in'
        setting.social_twitter = 'https://twitter.com/techbazaar_in'
        setting.social_instagram = 'https://instagram.com/techbazaar.official'
        setting.social_youtube = 'https://youtube.com/@techbazaar_india'
        setting.save()
        self.stdout.write(self.style.SUCCESS(f"   ✓ Website settings updated: {setting.site_name} (GSTIN: {setting.gstin})"))

    # -------------------------------------------------------------------------
    # 2. Dynamic Homepage Banners
    # -------------------------------------------------------------------------
    def seed_homepage_banners(self):
        self.stdout.write("2. Seeding Dynamic Homepage Hero Banners...")
        banners_data = [
            {
                'id': 1,
                'title': 'Next-Gen Acoustic Dominance',
                'subtitle': 'Flagship active noise cancellation, lossless LDAC audio, and 48-hour endurance.',
                'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=1600&auto=format&fit=crop&q=80',
                'button_text': 'Explore Flagship Audio',
                'button_link': '/products',
                'display_order': 1,
                'is_active': True,
            },
            {
                'id': 2,
                'title': 'True Wireless ANC Freedom',
                'subtitle': 'Industry-leading 50dB Hybrid ANC with dual drivers and spatial sound tracking.',
                'image_url': 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=1600&auto=format&fit=crop&q=80',
                'button_text': 'Shop TWS Earbuds',
                'button_link': '/products?category=tws-earbuds',
                'display_order': 2,
                'is_active': True,
            },
            {
                'id': 3,
                'title': 'Outdoor Waterproof Party Sound',
                'subtitle': 'Thunderous bass, IP67 rugged protection, and synchronized 360-degree party lights.',
                'image_url': 'https://images.unsplash.com/photo-1545454675-3531b543be5d?w=1600&auto=format&fit=crop&q=80',
                'button_text': 'Shop Bluetooth Speakers',
                'button_link': '/products?category=bluetooth-speakers',
                'display_order': 3,
                'is_active': True,
            },
            {
                'id': 4,
                'title': 'High-Speed GaN Power & Fast Chargers',
                'subtitle': 'Charge up to 65W & 80W with smart thermal protection and military-grade braided cables.',
                'image_url': 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?w=1600&auto=format&fit=crop&q=80',
                'button_text': 'Explore Power Accessories',
                'button_link': '/products?category=charging-accessories',
                'display_order': 4,
                'is_active': True,
            },
        ]
        for b in banners_data:
            obj, _ = HomepageBanner.objects.get_or_create(id=b['id'], defaults=b)
            for k, v in b.items():
                setattr(obj, k, v)
            obj.save()
        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured {len(banners_data)} homepage promo banners"))

    # -------------------------------------------------------------------------
    # 3. Staff Accounts with RBAC
    # -------------------------------------------------------------------------
    def seed_staff_users(self):
        self.stdout.write("3. Seeding RBAC Staff & Admin Accounts...")
        staff_data = [
            ('admin', 'Admin@123', 'super_admin', 'Siddharth', 'Nair', 'admin@techbazaar.in', '+91 9876543210', True),
            ('prod_mgr', 'Manager@123', 'product_manager', 'Meera', 'Rao', 'prodmgr@techbazaar.in', '+91 9876543211', False),
            ('inventory_mgr', 'Manager@123', 'inventory_manager', 'Vikram', 'Shetty', 'inventorymgr@techbazaar.in', '+91 9876543212', False),
            ('purchase_mgr', 'Manager@123', 'inventory_manager', 'Arjun', 'Iyer', 'purchasemgr@techbazaar.in', '+91 9876543213', False),
            ('order_mgr', 'Manager@123', 'order_manager', 'Neha', 'Patel', 'ordermgr@techbazaar.in', '+91 9876543214', False),
            ('support_agent', 'Support@123', 'customer_support', 'Rohan', 'Sharma', 'support@techbazaar.in', '+91 9876543215', False),
            ('finance_mgr', 'Manager@123', 'order_manager', 'Ananya', 'Menon', 'finance@techbazaar.in', '+91 9876543216', False),
            ('viewer', 'Viewer@123', 'viewer', 'Karthik', 'Deshmukh', 'viewer@techbazaar.in', '+91 9876543217', False),
        ]

        for uname, pwd, role, fname, lname, email, phone, is_super in staff_data:
            user, _ = User.objects.get_or_create(username=uname, defaults={
                'email': email,
                'first_name': fname,
                'last_name': lname,
                'is_staff': True,
                'is_superuser': is_super,
            })
            user.set_password(pwd)
            user.first_name = fname
            user.last_name = lname
            user.email = email
            user.is_staff = True
            user.is_superuser = is_super
            user.save()

            profile, _ = CustomerProfile.objects.get_or_create(user=user)
            profile.role = role
            profile.phone = phone
            profile.save()

        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured {len(staff_data)} role-based staff accounts"))

    # -------------------------------------------------------------------------
    # 4. Categories & Parent-Child Hierarchy
    # -------------------------------------------------------------------------
    def seed_categories(self):
        self.stdout.write("4. Seeding Category & Subcategory Hierarchy...")
        # 1. Top-level Parent Categories
        audio_parent, _ = Category.objects.get_or_create(
            slug='audio',
            defaults={
                'name': 'Audio',
                'description': 'Flagship true wireless earbuds, audiophile headphones, neckbands, and portable Bluetooth speakers.',
                'icon': 'Headphones',
                'display_order': 1,
                'is_active': True,
            }
        )

        acc_parent, _ = Category.objects.get_or_create(
            slug='accessories',
            defaults={
                'name': 'Accessories',
                'description': 'High-power GaN chargers, durable braided cables, power banks, and audio gear accessories.',
                'icon': 'Zap',
                'display_order': 2,
                'is_active': True,
            }
        )

        # 2. Subcategories with parent connections
        subcats = [
            {
                'slug': 'tws-earbuds',
                'name': 'TWS Earbuds',
                'parent': audio_parent,
                'description': 'True wireless earbuds with active noise cancellation, deep bass, and ultra-long playback.',
                'image': 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=600&auto=format&fit=crop&q=80',
                'icon': 'Ear',
                'display_order': 1,
            },
            {
                'slug': 'bluetooth-neckbands',
                'name': 'Bluetooth Neckbands',
                'parent': audio_parent,
                'description': 'Ergonomic neckbands designed for gym, workouts, sports, and all-day audio comfort.',
                'image': 'https://images.unsplash.com/photo-1572536147248-ac59a8abfa4b?w=600&auto=format&fit=crop&q=80',
                'icon': 'Activity',
                'display_order': 2,
            },
            {
                'slug': 'wireless-headphones',
                'name': 'Wireless Headphones',
                'parent': audio_parent,
                'description': 'Over-ear and on-ear audiophile headphones with premium spatial audio and studio clarity.',
                'image': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop&q=80',
                'icon': 'Headphones',
                'display_order': 3,
            },
            {
                'slug': 'bluetooth-speakers',
                'name': 'Bluetooth Speakers',
                'parent': audio_parent,
                'description': 'Rugged waterproof wireless party speakers with thumping bass and long battery life.',
                'image': 'https://images.unsplash.com/photo-1545454675-3531b543be5d?w=600&auto=format&fit=crop&q=80',
                'icon': 'Volume2',
                'display_order': 4,
            },
            {
                'slug': 'charging-accessories',
                'name': 'Charging & Power Accessories',
                'parent': acc_parent,
                'description': 'High-speed GaN adapters, durable braided cables, wireless charging pads, and power banks.',
                'image': 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?w=600&auto=format&fit=crop&q=80',
                'icon': 'Zap',
                'display_order': 5,
            },
            {
                'slug': 'audio-accessories',
                'name': 'Audio Accessories',
                'parent': acc_parent,
                'description': 'Carrying cases, replacement silicone ear tips, auxiliary audio cables, and cleaning kits.',
                'image': 'https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=600&auto=format&fit=crop&q=80',
                'icon': 'Cable',
                'display_order': 6,
            },
        ]

        for sc in subcats:
            cat, _ = Category.objects.get_or_create(slug=sc['slug'], defaults=sc)
            cat.name = sc['name']
            cat.parent = sc['parent']
            cat.description = sc['description']
            cat.image = sc['image']
            cat.icon = sc['icon']
            cat.display_order = sc['display_order']
            cat.is_active = True
            cat.save()

        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured 2 parent categories and 6 specialized subcategories"))

    # -------------------------------------------------------------------------
    # 5. Brands
    # -------------------------------------------------------------------------
    def seed_brands(self):
        self.stdout.write("5. Seeding Verified Electronic Brands...")
        brands_data = [
            ('boAt', 'boat', 'Leading Indian consumer audio brand famous for signature thumping bass and accessible lifestyle audio.', 1),
            ('Sony', 'sony', 'Legendary Japanese audio pioneer renowned for industry-leading LDAC, 1000X ANC series, and studio headphones.', 2),
            ('JBL', 'jbl', 'World-famous American audio titan engineered for deep JBL Pure Bass sound, portable party speakers, and stadium-grade acoustics.', 3),
            ('OnePlus', 'oneplus', 'Fast & Smooth premium personal tech brand featuring SUPERVOOC fast charging and Dynaudio acoustic engineering.', 4),
            ('Samsung', 'samsung', 'Global tech giant offering AKG-tuned Galaxy Buds, 45W Super Fast 2.0 charging, and seamless ecosystem connectivity.', 5),
            ('realme', 'realme', 'Youth-oriented powerhouse delivering flagship-grade ANC, hi-res wireless audio, and Dart charging at accessible price points.', 6),
            ('Noise', 'noise', 'Fastest-growing Indian smart accessories brand delivering feature-packed Tru Bass earbuds and lifestyle electronics.', 7),
        ]

        for name, slug, desc, order in brands_data:
            b, _ = Brand.objects.get_or_create(slug=slug, defaults={
                'name': name,
                'description': desc,
                'display_order': order,
                'is_featured': True,
                'is_active': True,
            })
            b.name = name
            b.description = desc
            b.display_order = order
            b.is_featured = True
            b.is_active = True
            b.save()

        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured {len(brands_data)} official partner brands"))

    # -------------------------------------------------------------------------
    # 6. Promotional Discount Coupons
    # -------------------------------------------------------------------------
    def seed_coupons(self):
        self.stdout.write("6. Seeding Promotional Discount Coupons...")
        now = timezone.now()
        coupons = [
            {
                'code': 'WELCOME10',
                'discount_type': 'percentage',
                'discount_value': Decimal('10.00'),
                'min_purchase': Decimal('499.00'),
                'max_discount': Decimal('300.00'),
                'start_date': now - timedelta(days=60),
                'expiry_date': now + timedelta(days=365),
                'usage_limit': 5000,
                'is_active': True,
            },
            {
                'code': 'AUDIO15',
                'discount_type': 'percentage',
                'discount_value': Decimal('15.00'),
                'min_purchase': Decimal('1499.00'),
                'max_discount': Decimal('750.00'),
                'start_date': now - timedelta(days=60),
                'expiry_date': now + timedelta(days=365),
                'usage_limit': 2000,
                'is_active': True,
            },
            {
                'code': 'FIRSTORDER',
                'discount_type': 'fixed',
                'discount_value': Decimal('200.00'),
                'min_purchase': Decimal('999.00'),
                'max_discount': Decimal('200.00'),
                'start_date': now - timedelta(days=60),
                'expiry_date': now + timedelta(days=365),
                'usage_limit': 10000,
                'is_active': True,
            },
            {
                'code': 'FESTIVE20',
                'discount_type': 'percentage',
                'discount_value': Decimal('20.00'),
                'min_purchase': Decimal('2499.00'),
                'max_discount': Decimal('1200.00'),
                'start_date': now - timedelta(days=60),
                'expiry_date': now + timedelta(days=365),
                'usage_limit': 1500,
                'is_active': True,
            },
            {
                'code': 'FREESHIP',
                'discount_type': 'fixed',
                'discount_value': Decimal('49.00'),
                'min_purchase': Decimal('299.00'),
                'max_discount': Decimal('49.00'),
                'start_date': now - timedelta(days=60),
                'expiry_date': now + timedelta(days=365),
                'usage_limit': 5000,
                'is_active': True,
            },
            {
                'code': 'TECH10',
                'discount_type': 'percentage',
                'discount_value': Decimal('10.00'),
                'min_purchase': Decimal('999.00'),
                'max_discount': Decimal('500.00'),
                'start_date': now - timedelta(days=60),
                'expiry_date': now + timedelta(days=365),
                'usage_limit': 3000,
                'is_active': True,
            },
        ]

        for cdata in coupons:
            c, _ = Coupon.objects.get_or_create(code=cdata['code'], defaults=cdata)
            for k, v in cdata.items():
                setattr(c, k, v)
            c.save()

        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured {len(coupons)} verified checkout discount coupons"))

    # -------------------------------------------------------------------------
    # 7. Additional Products & Catalog Enrichment
    # -------------------------------------------------------------------------
    def seed_additional_products(self):
        self.stdout.write("7. Seeding Verified Additional Electronics Products...")
        charging_cat = Category.objects.get(slug='charging-accessories')
        audio_acc_cat = Category.objects.get(slug='audio-accessories')
        speakers_cat = Category.objects.get(slug='bluetooth-speakers')

        oneplus = Brand.objects.get(slug='oneplus')
        samsung = Brand.objects.get(slug='samsung')
        boat = Brand.objects.get(slug='boat')
        realme = Brand.objects.get(slug='realme')
        noise = Brand.objects.get(slug='noise')
        sony = Brand.objects.get(slug='sony')
        jbl = Brand.objects.get(slug='jbl')

        additional_prods = [
            {
                'name': 'OnePlus SUPERVOOC 65W Power Adapter with Type-C Cable',
                'brand': oneplus,
                'category': charging_cat,
                'sku': '1P-65W-SUPERVOOC-WHT',
                'model_number': 'WC065A31JH',
                'barcode': '8901234560111',
                'hsn_code': '85044090',
                'short_description': 'Official 65W Warp/SUPERVOOC high-speed flash charger with intelligent heat dissipation.',
                'description': 'Engineered specifically for high-drain flagship devices, the OnePlus SUPERVOOC 65W Power Adapter delivers rapid, safe power delivery. Equipped with 10 layers of safety protection, active voltage monitoring, and a premium 1m red silicone Type-C cable.',
                'purchase_price': Decimal('1350.00'),
                'original_price': Decimal('2499.00'),
                'discounted_price': Decimal('1999.00'),
                'discount_value': Decimal('20.00'),
                'discount_percentage': 20,
                'color': 'Arctic White',
                'weight': '125g',
                'dimensions': '5.5 x 5.5 x 3.2 cm',
                'warranty': '1 Year Official OnePlus India Warranty',
                'stock_quantity': 45,
                'is_featured': True,
                'is_bestseller': True,
                'image_url': 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Max Output Power', '65W Max'),
                    ('Input Voltage', '100-240V ~ 50/60Hz 1.8A'),
                    ('Cable Included', '1.0m USB-C to USB-C Signature Cable'),
                    ('Thermal Management', 'GaN Core Active Dissipation'),
                ]
            },
            {
                'name': 'OnePlus SUPERVOOC 80W Dual-Port GaN Power Adapter',
                'brand': oneplus,
                'category': charging_cat,
                'sku': '1P-80W-SUPERVOOC-RED',
                'model_number': 'WC080A41JH',
                'barcode': '8901234560114',
                'hsn_code': '85044090',
                'short_description': 'High-efficiency 80W GaN dual-port charger (USB-C + USB-A) with PD fast charging support.',
                'description': 'Compact GaN third-generation semiconductor architecture powers up dual devices simultaneously. Supports SUPERVOOC 80W, USB PD 65W, and QC 4.0 protocols with ultra-compact form factor.',
                'purchase_price': Decimal('1800.00'),
                'original_price': Decimal('3299.00'),
                'discounted_price': Decimal('2799.00'),
                'discount_value': Decimal('15.00'),
                'discount_percentage': 15,
                'color': 'Flagship White',
                'weight': '138g',
                'dimensions': '5.8 x 5.8 x 3.1 cm',
                'warranty': '1 Year Official OnePlus Warranty',
                'stock_quantity': 38,
                'is_featured': True,
                'is_trending': True,
                'image_url': 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Dual Output', 'USB-C (80W) + USB-A (18W)'),
                    ('Fast Protocols', 'SUPERVOOC, PD 3.0, PPS, QC 4.0'),
                    ('Architecture', 'GaN III Semiconductor'),
                ]
            },
            {
                'name': 'Samsung 45W Power Adapter Duo with 5A Braided Type-C Cable',
                'brand': samsung,
                'category': charging_cat,
                'sku': 'SAM-45W-DUO-BLK',
                'model_number': 'EP-T4510XBNGIN',
                'barcode': '8901234560112',
                'hsn_code': '85044090',
                'short_description': 'Super Fast Charging 2.0 with GaN technology for Galaxy S series, laptops, and tablets.',
                'description': 'Super Fast Charging 2.0 delivers up to 45W of optimized power. GaN technology ensures a compact form factor with zero overheating. Includes an ultra-durable 5A rated 1.8m braided USB-C to USB-C cable supporting Power Delivery 3.0 (PPS).',
                'purchase_price': Decimal('2100.00'),
                'original_price': Decimal('3499.00'),
                'discounted_price': Decimal('2899.00'),
                'discount_value': Decimal('17.00'),
                'discount_percentage': 17,
                'color': 'Phantom Black',
                'weight': '105g',
                'dimensions': '4.8 x 4.8 x 2.8 cm',
                'warranty': '1 Year Samsung India Warranty',
                'stock_quantity': 35,
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1622445268462-348574043161?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Max Wattage', '45W Super Fast Charging 2.0'),
                    ('Cable Spec', '1.8m 5A USB-C E-Mark Braided'),
                    ('Protection', 'Over-current, Short-circuit, Temperature'),
                ]
            },
            {
                'name': 'Samsung 25W USB-C Super Fast Travel Adapter',
                'brand': samsung,
                'category': charging_cat,
                'sku': 'SAM-25W-TA800-WHT',
                'model_number': 'EP-TA800NBEGIN',
                'barcode': '8901234560115',
                'hsn_code': '85044090',
                'short_description': 'Compact 25W wall charger with Power Delivery 3.0 (PPS) for Samsung Galaxy phones.',
                'description': 'Give your Galaxy smartphone the powerful charging support it deserves. The Wall Charger for Super Fast Charging (25W) provides Super Fast Charging at up to 25W for capable devices.',
                'purchase_price': Decimal('750.00'),
                'original_price': Decimal('1699.00'),
                'discounted_price': Decimal('1299.00'),
                'discount_value': Decimal('24.00'),
                'discount_percentage': 24,
                'color': 'Crystal White',
                'weight': '50g',
                'dimensions': '4.7 x 4.7 x 2.6 cm',
                'warranty': '6 Months Samsung Warranty',
                'stock_quantity': 60,
                'is_bestseller': True,
                'image_url': 'https://images.unsplash.com/photo-1622445268462-348574043161?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Max Output', '25W PD 3.0 PPS'),
                    ('Connector', 'Type-C Reversible Port'),
                ]
            },
            {
                'name': 'Samsung 15W Wireless Charger Duo Pad',
                'brand': samsung,
                'category': charging_cat,
                'sku': 'SAM-15W-WIRELESS-DUO',
                'model_number': 'EP-P5400BBEGIN',
                'barcode': '8901234560116',
                'hsn_code': '85044090',
                'short_description': 'Dual fast inductive wireless charging pad with built-in active cooling fan.',
                'description': 'Power up two devices simultaneously. Conveniently charge your Galaxy smartphone and Galaxy Watch or Galaxy Buds together with high-efficiency 15W Fast Wireless Charging.',
                'purchase_price': Decimal('2400.00'),
                'original_price': Decimal('4999.00'),
                'discounted_price': Decimal('3699.00'),
                'discount_value': Decimal('26.00'),
                'discount_percentage': 26,
                'color': 'Dark Gray',
                'weight': '170g',
                'dimensions': '15.6 x 9.1 x 1.6 cm',
                'warranty': '1 Year Samsung India Warranty',
                'stock_quantity': 25,
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1622445268462-348574043161?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Wireless Wattage', '15W Fast Qi Induction'),
                    ('Cooling', 'Built-in active cooling fan system'),
                    ('LED Indicator', 'Subtle status illumination'),
                ]
            },
            {
                'name': 'boAt Deuce 300 3-in-1 Braided Fast Charging Cable (1.5m)',
                'brand': boat,
                'category': charging_cat,
                'sku': 'BOAT-DEUCE-300-RD',
                'model_number': 'DEUCE-300',
                'barcode': '8901234560113',
                'hsn_code': '85444299',
                'short_description': 'Triple-head universal charging cable with Type-C, Lightning, and Micro USB 3A fast charging.',
                'description': 'Charge any phone or accessory with one cable. Premium nylon braided jacket tested for 10,000+ bends, aluminum alloy casing, 480Mbps data sync speed, and 3.0A high-speed output.',
                'purchase_price': Decimal('180.00'),
                'original_price': Decimal('799.00'),
                'discounted_price': Decimal('399.00'),
                'discount_value': Decimal('50.00'),
                'discount_percentage': 50,
                'color': 'Raging Red',
                'weight': '48g',
                'dimensions': '150 cm length',
                'warranty': '2 Years boAt India Warranty',
                'stock_quantity': 80,
                'is_bestseller': True,
                'image_url': 'https://images.unsplash.com/photo-1585338107529-13afc5f02586?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Output Current', '3.0A Max Fast Charging'),
                    ('Jacket Material', 'Military Grade Nylon Braided'),
                    ('Connector Types', 'Type-C, Micro-USB, Lightning'),
                    ('Bend Lifespan', '10,000+ Bends Durability Tested'),
                ]
            },
            {
                'name': 'boAt EnergyShroom PB300 10000mAh Power Bank',
                'brand': boat,
                'category': charging_cat,
                'sku': 'BOAT-PB-10K-BLK',
                'model_number': 'PB-300',
                'barcode': '8901234560117',
                'hsn_code': '85044090',
                'short_description': 'Ultra-slim 10,000mAh external battery pack with 22.5W two-way fast charging.',
                'description': 'Equipped with 22.5W quick charge output, dual USB-A output, and Type-C two-way Power Delivery port. Features a high-density lithium-polymer battery with smart IC multi-layer surge protection.',
                'purchase_price': Decimal('650.00'),
                'original_price': Decimal('1999.00'),
                'discounted_price': Decimal('1099.00'),
                'discount_value': Decimal('45.00'),
                'discount_percentage': 45,
                'color': 'Midnight Black',
                'weight': '225g',
                'dimensions': '14.0 x 6.8 x 1.6 cm',
                'warranty': '1 Year boAt Warranty',
                'stock_quantity': 55,
                'is_featured': True,
                'is_bestseller': True,
                'image_url': 'https://images.unsplash.com/photo-1609592807906-8152e0081024?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Capacity', '10000 mAh Li-Polymer'),
                    ('Fast Charge Output', '22.5W Max Power Delivery'),
                    ('Ports', '2 x USB-A + 1 x Type-C Reversible'),
                ]
            },
            {
                'name': 'boAt EnergyShroom PB400 20000mAh 22.5W Fast Charging Power Bank',
                'brand': boat,
                'category': charging_cat,
                'sku': 'BOAT-PB-20K-BLU',
                'model_number': 'PB-400',
                'barcode': '8901234560118',
                'hsn_code': '85044090',
                'short_description': 'Massive 20,000mAh battery reserve with 22.5W rapid charging for multi-day travel.',
                'description': 'Never run out of power. Massive 20,000mAh capacity provides up to 4.5 full charges for modern flagship smartphones. Features digital LED percentage display and aircraft-safe certifications.',
                'purchase_price': Decimal('1100.00'),
                'original_price': Decimal('2999.00'),
                'discounted_price': Decimal('1799.00'),
                'discount_value': Decimal('40.00'),
                'discount_percentage': 40,
                'color': 'Steel Blue',
                'weight': '420g',
                'dimensions': '14.8 x 7.2 x 2.8 cm',
                'warranty': '1 Year boAt Warranty',
                'stock_quantity': 40,
                'is_bestseller': True,
                'image_url': 'https://images.unsplash.com/photo-1609592807906-8152e0081024?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Capacity', '20000 mAh High-Density Li-Po'),
                    ('Max Output', '22.5W QC 3.0 & PD Fast Output'),
                    ('Display', 'Digital Battery Level Indicator'),
                ]
            },
            {
                'name': 'realme 30W Dart Charge 10000mAh Two-Way Power Bank',
                'brand': realme,
                'category': charging_cat,
                'sku': 'REALME-30W-DART-PB',
                'model_number': 'RMA156',
                'barcode': '8901234560119',
                'hsn_code': '85044090',
                'short_description': '30W two-way Dart Charge power bank featuring carbon-fiber textured ergonomic chassis.',
                'description': '30W Dart Charge powers your phone from 0 to 65% in just 30 minutes. 15 layers of circuit protection and low-current mode for safely charging smartwatches and TWS audio earbuds.',
                'purchase_price': Decimal('1150.00'),
                'original_price': Decimal('2499.00'),
                'discounted_price': Decimal('1899.00'),
                'discount_value': Decimal('24.00'),
                'discount_percentage': 24,
                'color': 'Carbon Yellow',
                'weight': '230g',
                'dimensions': '14.4 x 7.0 x 1.5 cm',
                'warranty': '1 Year realme India Warranty',
                'stock_quantity': 32,
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1609592807906-8152e0081024?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Charging Protocol', '30W Dart, VOOC, PD 3.0, QC'),
                    ('Battery Capacity', '10000 mAh Dual 3.7V Cells'),
                ]
            },
            {
                'name': 'Noise Power Elite 10000mAh Compact Power Bank',
                'brand': noise,
                'category': charging_cat,
                'sku': 'NOISE-PWR-10K-GRY',
                'model_number': 'NWPB-01',
                'barcode': '8901234560120',
                'hsn_code': '85044090',
                'short_description': 'Pocket-sized aluminum power bank with 20W Power Delivery and dual output.',
                'description': 'Sleek brushed aluminum anodized shell protects high-performance battery cells. Weighing under 200g, it slips effortlessly into your pocket or laptop bag.',
                'purchase_price': Decimal('680.00'),
                'original_price': Decimal('1899.00'),
                'discounted_price': Decimal('1199.00'),
                'discount_value': Decimal('37.00'),
                'discount_percentage': 37,
                'color': 'Space Gray',
                'weight': '195g',
                'dimensions': '13.5 x 6.5 x 1.4 cm',
                'warranty': '1 Year Noise Warranty',
                'stock_quantity': 45,
                'is_trending': True,
                'image_url': 'https://images.unsplash.com/photo-1609592807906-8152e0081024?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Output Specs', '20W PD Type-C + 18W QC USB-A'),
                    ('Housing', 'Anodized Aluminum Alloy'),
                ]
            },
            {
                'name': 'Sony Premium EVA Hard Carrying Case for WH Series',
                'brand': sony,
                'category': audio_acc_cat,
                'sku': 'SONY-EVA-CASE-01',
                'model_number': 'ACC-WH-CASE',
                'barcode': '8901234560121',
                'hsn_code': '39269099',
                'short_description': 'Shockproof waterproof hard EVA protective travel case for over-ear headphones.',
                'description': 'Engineered to fit Sony WH-1000XM4, WH-1000XM5, WH-CH720N, and JBL Tune 760NC. Soft velvet interior prevents scratches, with dedicated internal mesh pocket for cables and airline adapter.',
                'purchase_price': Decimal('550.00'),
                'original_price': Decimal('1990.00'),
                'discounted_price': Decimal('1290.00'),
                'discount_value': Decimal('35.00'),
                'discount_percentage': 35,
                'color': 'Matte Black',
                'weight': '180g',
                'dimensions': '22.0 x 19.5 x 6.5 cm',
                'warranty': '6 Months Warranty',
                'stock_quantity': 40,
                'is_bestseller': True,
                'image_url': 'https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Material', 'High-Density EVA + 1680D Waterproof Fabric'),
                    ('Compatibility', 'Universal fold-flat headphones up to 21cm'),
                ]
            },
            {
                'name': 'SpinFit CP360 Medical Grade Silicone Ear Tips (3 Pairs)',
                'brand': sony,
                'category': audio_acc_cat,
                'sku': 'SPINFIT-CP360-MED',
                'model_number': 'CP360-SML',
                'barcode': '8901234560122',
                'hsn_code': '39269099',
                'short_description': 'Patented ergonomic 3D swivel medical-grade silicone ear tips for true wireless earbuds.',
                'description': 'SpinFit CP360 features a patented 3D axis that bends to conform specifically to the contours of your ear canal. Delivers enhanced bass response, superior noise isolation, and zero ear fatigue.',
                'purchase_price': Decimal('420.00'),
                'original_price': Decimal('1499.00'),
                'discounted_price': Decimal('999.00'),
                'discount_value': Decimal('33.00'),
                'discount_percentage': 33,
                'color': 'Translucent Cyan / Clear',
                'weight': '12g',
                'dimensions': 'Pack of 3 Pairs (S/M/L)',
                'warranty': 'Replacement on manufacturing defect',
                'stock_quantity': 65,
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Sizes Included', 'Small, Medium, Large (3 Pairs)'),
                    ('Material', 'ISO10993 Certified Medical Silicone'),
                    ('Nozzle Diameter', '3.6mm to 4.5mm universal earbud bore'),
                ]
            },
            {
                'name': 'JBL Go 4 Ultra-Portable Waterproof Bluetooth Speaker',
                'brand': jbl,
                'category': speakers_cat,
                'sku': 'JBL-GO4-BLK',
                'model_number': 'JBLGO4BLK',
                'barcode': '8901234560123',
                'hsn_code': '85182100',
                'short_description': 'Grab-and-go IP67 dustproof and waterproof speaker with punchy JBL Pro Sound.',
                'description': 'Take big JBL Pro Sound wherever you go. The bold, colorful JBL Go 4 portable Bluetooth speaker fits in the palm of your hand, delivering clear, loud JBL Pro Sound with rich, punchy bass. Up to 7 hours of playtime.',
                'purchase_price': Decimal('2100.00'),
                'original_price': Decimal('3999.00'),
                'discounted_price': Decimal('3299.00'),
                'discount_value': Decimal('18.00'),
                'discount_percentage': 18,
                'color': 'Midnight Black',
                'weight': '190g',
                'dimensions': '9.4 x 7.8 x 4.2 cm',
                'warranty': '1 Year JBL India Official Warranty',
                'stock_quantity': 50,
                'is_featured': True,
                'is_bestseller': True,
                'image_url': 'https://images.unsplash.com/photo-1545454675-3531b543be5d?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Output Power', '4.2W RMS'),
                    ('Waterproof Rating', 'IP67 Waterproof & Dustproof'),
                    ('Battery Life', 'Up to 7 Hours Continuous Playback'),
                    ('Bluetooth', 'Bluetooth v5.3 with Auracast'),
                ]
            },
            {
                'name': 'Sony SRS-XB100 Compact Wireless Bluetooth Speaker',
                'brand': sony,
                'category': speakers_cat,
                'sku': 'SONY-SRS-XB100-BLU',
                'model_number': 'SRSXB100L',
                'barcode': '8901234560124',
                'hsn_code': '85182100',
                'short_description': 'Compact, durable wireless speaker with powerful Extra Bass and Sound Diffusion Processor.',
                'description': 'Enjoy big sound on the go. The SRS-XB100 packs impressive clear sound with an Extra Bass sound profile into a compact, highly portable body. Built with an IP67 water and dustproof design, 16 hours of battery life, and hands-free microphone.',
                'purchase_price': Decimal('2600.00'),
                'original_price': Decimal('4990.00'),
                'discounted_price': Decimal('3990.00'),
                'discount_value': Decimal('20.00'),
                'discount_percentage': 20,
                'color': 'Ocean Blue',
                'weight': '274g',
                'dimensions': '7.6 x 7.6 x 9.5 cm',
                'warranty': '1 Year Sony India Warranty',
                'stock_quantity': 35,
                'is_featured': True,
                'is_trending': True,
                'image_url': 'https://images.unsplash.com/photo-1545454675-3531b543be5d?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Battery Life', '16 Hours Playback'),
                    ('Protection', 'IP67 Waterproof, Dustproof, UV Protected'),
                    ('Sound Processing', 'Sound Diffusion Processor with Extra Bass'),
                ]
            },
            {
                'name': 'boAt Dual Port Rapid 36W QC3.0 Car Charger',
                'brand': boat,
                'category': charging_cat,
                'sku': 'BOAT-CAR-RAPID-36W',
                'model_number': 'RAPID-36W',
                'barcode': '8901234560125',
                'hsn_code': '85044090',
                'short_description': '36W dual USB-A quick charger with Smart IC for all 12V-24V car cigarette sockets.',
                'description': 'Power two tablets or smartphones simultaneously at full speed on your daily commute. Features dual Qualcomm Quick Charge 3.0 ports, metallic aluminum ring, and multi-layer transient voltage protection.',
                'purchase_price': Decimal('350.00'),
                'original_price': Decimal('1299.00'),
                'discounted_price': Decimal('699.00'),
                'discount_value': Decimal('46.00'),
                'discount_percentage': 46,
                'color': 'Metallic Charcoal',
                'weight': '32g',
                'dimensions': '6.2 x 2.8 x 2.8 cm',
                'warranty': '1 Year boAt Warranty',
                'stock_quantity': 75,
                'is_bestseller': True,
                'image_url': 'https://images.unsplash.com/photo-1585338107529-13afc5f02586?w=600&auto=format&fit=crop&q=80',
                'specs': [
                    ('Total Output', '36W Dual QC 3.0 (18W + 18W)'),
                    ('Input Range', '12V-24V DC Universal Car Socket'),
                ]
            },
        ]

        for pdata in additional_prods:
            specs = pdata.pop('specs', [])
            img_url = pdata.pop('image_url', '')

            prod, created = Product.objects.get_or_create(sku=pdata['sku'], defaults=pdata)
            if not created:
                for k, v in pdata.items():
                    setattr(prod, k, v)
                prod.save()

            # Ensure inventory record
            inv, _ = Inventory.objects.get_or_create(product=prod)
            inv.stock_quantity = prod.stock_quantity
            inv.low_stock_threshold = 5
            inv.save()

            # Ensure image
            if img_url:
                ProductImage.objects.get_or_create(
                    product=prod,
                    image_url=img_url,
                    defaults={
                        'alt_text': f"{prod.name} High Resolution Image",
                        'is_primary': True,
                        'display_order': 0,
                    }
                )

            # Ensure specs
            for key, val in specs:
                ProductSpecification.objects.get_or_create(
                    product=prod,
                    key=key,
                    defaults={'value': val}
                )

        # Ensure comprehensive multi-image galleries for every single product
        gallery_bank = {
            'tws-earbuds': [
                ('https://images.unsplash.com/photo-1606220588913-b3aacb4d2f46?w=600&auto=format&fit=crop&q=80', 'Charging Case Open View'),
                ('https://images.unsplash.com/photo-1572569511254-d8f925fe2cbf?w=600&auto=format&fit=crop&q=80', 'In-Ear Ergonomic Fit View'),
            ],
            'bluetooth-neckbands': [
                ('https://images.unsplash.com/photo-1599669454699-248893623440?w=600&auto=format&fit=crop&q=80', 'Magnetic Clasp Detail View'),
                ('https://images.unsplash.com/photo-1572536147248-ac59a8abfa4b?w=600&auto=format&fit=crop&q=80', 'Flexible Silicone Neckband Profile'),
            ],
            'wireless-headphones': [
                ('https://images.unsplash.com/photo-1524678606370-a47ad25cb82a?w=600&auto=format&fit=crop&q=80', 'Folded Travel Angle View'),
                ('https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop&q=80', 'Plush Ear Cushion Acoustic Isolation'),
            ],
            'bluetooth-speakers': [
                ('https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=600&auto=format&fit=crop&q=80', 'Passive Radiator & Control Buttons'),
                ('https://images.unsplash.com/photo-1545454675-3531b543be5d?w=600&auto=format&fit=crop&q=80', 'Outdoor Rugged Lifestyle View'),
            ],
            'charging-accessories': [
                ('https://images.unsplash.com/photo-1585338107529-13afc5f02586?w=600&auto=format&fit=crop&q=80', 'Precision Connector & Cable Relief'),
                ('https://images.unsplash.com/photo-1622445268462-348574043161?w=600&auto=format&fit=crop&q=80', 'Dual Port Output & Safety IC View'),
            ],
            'audio-accessories': [
                ('https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=600&auto=format&fit=crop&q=80', 'Internal Mesh & Accessory Storage'),
                ('https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop&q=80', 'Ergonomic Replacement Tip Layout'),
            ],
        }

        for p in Product.objects.all():
            cat_slug = p.category.slug if p.category else 'audio'
            add_imgs = gallery_bank.get(cat_slug, gallery_bank['charging-accessories'])
            current_count = p.images.count()
            if current_count < 2:
                # Add secondary gallery image
                url2, alt2 = add_imgs[0]
                ProductImage.objects.get_or_create(
                    product=p,
                    image_url=url2,
                    defaults={
                        'alt_text': f"{p.name} - {alt2}",
                        'is_primary': False,
                        'display_order': 1,
                    }
                )
            if current_count < 3 and len(add_imgs) > 1:
                # Add tertiary gallery image
                url3, alt3 = add_imgs[1]
                ProductImage.objects.get_or_create(
                    product=p,
                    image_url=url3,
                    defaults={
                        'alt_text': f"{p.name} - {alt3}",
                        'is_primary': False,
                        'display_order': 2,
                    }
                )

        # Make 4 products low stock and 1 out of stock for realistic alerts
        low_stock_skus = ['BOAT-RCK255-03', 'NOISE-TNCHG-10', '1P-65W-SUPERVOOC-WHT', 'SONY-EVA-CASE-01']
        for sku in low_stock_skus:
            p = Product.objects.filter(sku=sku).first()
            if p:
                p.stock_quantity = random.randint(2, 4)
                p.save(update_fields=['stock_quantity'])
                inv, _ = Inventory.objects.get_or_create(product=p)
                inv.stock_quantity = p.stock_quantity
                inv.save()

        out_stock_prod = Product.objects.filter(sku='BOAT-ACC-07').first()
        if out_stock_prod:
            out_stock_prod.stock_quantity = 0
            out_stock_prod.save(update_fields=['stock_quantity'])
            inv, _ = Inventory.objects.get_or_create(product=out_stock_prod)
            inv.stock_quantity = 0
            inv.save()

        total_prods = Product.objects.count()
        self.stdout.write(self.style.SUCCESS(f"   ✓ Total active products in catalogue: {total_prods}"))

    # -------------------------------------------------------------------------
    # 8. Suppliers
    # -------------------------------------------------------------------------
    def seed_suppliers(self):
        self.stdout.write("8. Seeding Authorized Electronic Suppliers & Distributors...")
        suppliers_data = [
            ('Apex Electronics Distribution India Pvt Ltd', 'Ramesh Varma', '+91 9845012345', 'ramesh@apex-electronics.in', 'Warehouse Complex #4, Peenya Industrial Area 2nd Stage, Bengaluru, Karnataka 560058', '29AAACA1234F1Z1'),
            ('Kaveri Telematics & Gadgets Wholesale', 'Suresh Hegde', '+91 9880198765', 'orders@kaveri-telematics.com', 'Plot 88, Electronic City Phase 1, Bengaluru, Karnataka 560100', '29AABCK9988G1Z2'),
            ('Sahyadri Audio Logistix LLP', 'Deepak Patil', '+91 9820011223', 'deepak@sahyadri-audio.in', 'Unit 12, Bhiwandi Logistics Hub, Thane, Mumbai, Maharashtra 421302', '27AABCS5544H1Z3'),
            ('Ganga Tech Hub Pvt Ltd', 'Alok Srivastava', '+91 9811099887', 'alok@gangatechhub.com', 'Sector 63, Block B, Noida, Uttar Pradesh 201301', '09AACCG8877J1Z4'),
            ('Vanguard Component Supplies', 'K. Venkat Rao', '+91 9849033445', 'venkat@vanguard-supplies.in', 'Plot 45, Auto Nagar, Gachibowli Outer, Hyderabad, Telangana 500072', '36AABCV6655K1Z5'),
            ('Zenith Audio Importers & Co', 'S. Chandrasekar', '+91 9840055667', 'chandra@zenith-importers.in', 'Old Trunk Road, Guindy Industrial Estate, Chennai, Tamil Nadu 600032', '33AACCZ4433L1Z6'),
            ('Deccan Smart Accessories', 'Nitin Kulkarni', '+91 9822077889', 'sales@deccan-smart.in', 'Hingewadi Phase 2, Pune, Maharashtra 411057', '27AABCD3322M1Z7'),
            ('Western India Digital Distributors', 'Jignesh Shah', '+91 9825099001', 'jignesh@western-digital-dist.com', 'Sarkhej-Bavla Road, Sanand Industrial Zone, Ahmedabad, Gujarat 382210', '24AABCW2211N1Z8'),
            ('Malabar Consumer Electronics Ltd', 'K. Mohandas', '+91 9847012121', 'mohandas@malabar-electronics.com', 'Kinfra Hi-Tech Park, Kalamassery, Kochi, Kerala 683503', '32AACCM1100P1Z9'),
            ('NorthStar Gadget Supply Network', 'Virender Tanwar', '+91 9810088776', 'virender@northstar-gadgets.com', 'Udyog Vihar Phase 4, Gurugram, Haryana 122016', '06AACCN9900Q1Z0'),
            ('Royal Bengal Audio Distribution', 'Debashis Roy', '+91 9830044556', 'debashis@royalbengalaudio.in', 'Sector V, Salt Lake Electronics Complex, Kolkata, West Bengal 700091', '19AACCR8811R1Z1'),
            ('Rajasthan Sound & Power Trade', 'Mahesh Purohit', '+91 9829066778', 'mahesh@rajasthan-soundtrade.com', 'VKI Industrial Area, Road No 14, Jaipur, Rajasthan 302013', '08AACCR7722S1Z2'),
        ]

        for name, contact, phone, email, addr, gstin in suppliers_data:
            s, _ = Supplier.objects.get_or_create(name=name, defaults={
                'contact_person': contact,
                'phone': phone,
                'email': email,
                'address': addr,
                'gstin': gstin,
                'status': 'active',
            })
            s.contact_person = contact
            s.phone = phone
            s.email = email
            s.address = addr
            s.gstin = gstin
            s.status = 'active'
            s.save()

        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured {len(suppliers_data)} authorized Indian suppliers"))

    # -------------------------------------------------------------------------
    # 9. Purchase Orders (Procurement)
    # -------------------------------------------------------------------------
    def seed_purchase_orders(self):
        self.stdout.write("9. Seeding Historical Purchase Orders (POs) & Inward Batches...")
        suppliers = list(Supplier.objects.all())
        products = list(Product.objects.all())
        admin_user = User.objects.filter(is_superuser=True).first()

        now = timezone.now()
        statuses = ['received', 'received', 'received', 'received', 'partially_received', 'ordered', 'draft']

        for i in range(1, 36):
            po_num = f"PO-2026-{1000 + i}"
            supp = suppliers[i % len(suppliers)]
            order_days_ago = random.randint(15, 300)
            po_date = now - timedelta(days=order_days_ago)
            po_status = statuses[i % len(statuses)]

            po, created = PurchaseOrder.objects.get_or_create(
                po_number=po_num,
                defaults={
                    'supplier': supp,
                    'status': po_status,
                    'created_by': admin_user,
                    'expected_delivery': (po_date + timedelta(days=7)).date(),
                    'received_date': (po_date + timedelta(days=5)) if po_status == 'received' else None,
                    'notes': f"Commercial inventory procurement batch #{i} from authorized distributor {supp.name}.",
                }
            )

            # Select 2 to 4 products for this PO
            sample_prods = random.sample(products, random.randint(2, 4))
            po_subtotal = Decimal('0.00')
            po_tax = Decimal('0.00')

            for p in sample_prods:
                qty_ordered = random.randint(15, 60)
                qty_received = qty_ordered if po_status == 'received' else (qty_ordered // 2 if po_status == 'partially_received' else 0)
                unit_cost = p.purchase_price if p.purchase_price > 0 else Decimal('1000.00')
                line_sub = unit_cost * qty_ordered
                line_tax = (line_sub * Decimal('0.18'))
                line_total = line_sub + line_tax

                po_subtotal += line_sub
                po_tax += line_tax

                PurchaseOrderItem.objects.get_or_create(
                    purchase_order=po,
                    product=p,
                    defaults={
                        'quantity_ordered': qty_ordered,
                        'quantity_received': qty_received,
                        'purchase_price': unit_cost,
                        'tax_rate': Decimal('18.00'),
                        'item_total': line_total,
                    }
                )

            po.total_amount = po_subtotal
            po.tax_amount = po_tax
            po.grand_total = po_subtotal + po_tax
            po.status = po_status
            po.save()

        po_count = PurchaseOrder.objects.count()
        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured {po_count} procurement purchase orders with line items"))

    # -------------------------------------------------------------------------
    # 10. Customers & Addresses
    # -------------------------------------------------------------------------
    def seed_customers(self):
        self.stdout.write("10. Seeding Realistic Indian Synthetic Customer Profiles...")
        indian_customers = [
            ('Alex', 'Johnson', 'alex.johnson', 'alex.j@example.com', '+91 9123456780', 'Flat 402, Skyline Towers, MG Road', 'Bengaluru', 'Karnataka', '560001', 'Premium Customer - High frequency audio buyer'),
            ('Rahul', 'Sharma', 'rahul.sharma', 'rahul.s@example.com', '+91 9988776655', 'Plot 18, Cyber Enclave, Hitech City', 'Hyderabad', 'Telangana', '500081', 'Regular Customer - TWS Enthusiast'),
            ('Priya', 'Nair', 'priya.nair', 'priya.n@example.com', '+91 9845011223', '302 Palm Meadows, Whitefield Main Road', 'Bengaluru', 'Karnataka', '560066', 'Premium Customer - Audiophile ANC gear'),
            ('Ananya', 'Iyer', 'ananya.iyer', 'ananya.i@example.com', '+91 9711223344', 'B-12, Green Park Extension', 'New Delhi', 'Delhi', '110016', 'Regular Customer - Studio Headphones'),
            ('Vikram', 'Aditya', 'vikram.aditya', 'vikram.a@example.com', '+91 9820055443', 'Flat 1404, Sea Mist Towers, Bandra West', 'Mumbai', 'Maharashtra', '400050', 'Premium Customer - Sony & Samsung Flagships'),
            ('Rajesh', 'Patel', 'rajesh.patel', 'rajesh.p@example.com', '+91 9825066778', '401 Dev Aurum, Prahlad Nagar', 'Ahmedabad', 'Gujarat', '380015', 'Regular Customer - Fast Chargers & Power Banks'),
            ('Sneha', 'Kulkarni', 'sneha.kulkarni', 'sneha.k@example.com', '+91 9822088990', 'B-403, Rohan Nilay, Aundh', 'Pune', 'Maharashtra', '411007', 'Regular Customer - boAt lifestyle products'),
            ('Rohan', 'Mehta', 'rohan.mehta', 'rohan.m@example.com', '+91 9819077665', '1202 Marathon Heights, Lower Parel', 'Mumbai', 'Maharashtra', '400013', 'Premium Customer - Fast GaN adapters & wireless earbuds'),
            ('Kavita', 'Verma', 'kavita.verma', 'kavita.v@example.com', '+91 9810033221', 'E-45, Greater Kailash Part 2', 'New Delhi', 'Delhi', '110048', 'Regular Customer - Workout neckbands'),
            ('Arjun', 'Reddy', 'arjun.reddy', 'arjun.r@example.com', '+91 9849044556', 'Plot 89, Road No 10, Jubilee Hills', 'Hyderabad', 'Telangana', '500033', 'Premium Customer - Party speakers & flagship buds'),
            ('Sunita', 'Deshmukh', 'sunita.deshmukh', 'sunita.d@example.com', '+91 9823011998', 'Flat 501, Kothrud Elite, Paud Road', 'Pune', 'Maharashtra', '411038', 'Regular Customer - Replacement ear tips & accessories'),
            ('Manish', 'Gupta', 'manish.gupta', 'manish.g@example.com', '+91 9831022334', 'Flat 8A, Silver Spring, EM Bypass', 'Kolkata', 'West Bengal', '700105', 'Regular Customer - High power fast chargers'),
            ('Deepak', 'Chopra', 'deepak.chopra', 'deepak.c@example.com', '+91 9814033445', 'Sector 18-C, Madhya Marg', 'Chandigarh', 'Punjab', '160018', 'Regular Customer - JBL speakers'),
            ('Neha', 'Singhania', 'neha.singhania', 'neha.s@example.com', '+91 9829044556', 'B-14, Malviya Nagar', 'Jaipur', 'Rajasthan', '302017', 'New Customer - First time headphone buyer'),
            ('Amit', 'Trivedi', 'amit.trivedi', 'amit.t@example.com', '+91 9879055667', 'Flat 303, Satyagrah Chhavani, Satellite', 'Ahmedabad', 'Gujarat', '380054', 'Regular Customer - Neckbands for running'),
            ('Divya', 'Krishnan', 'divya.krishnan', 'divya.k@example.com', '+91 9840066778', 'Plot 12, Besant Nagar 2nd Avenue', 'Chennai', 'Tamil Nadu', '600090', 'Premium Customer - Audiophile studio monitoring'),
            ('Pooja', 'Hegde', 'pooja.hegde', 'pooja.h@example.com', '+91 9886077889', 'Villa 45, Adarsh Palm Retreat, Bellandur', 'Bengaluru', 'Karnataka', '560103', 'Premium Customer - Samsung Galaxy audio ecosystem'),
            ('Siddharth', 'Sen', 'siddharth.sen', 'siddharth.s@example.com', '+91 9830088990', 'Flat 3B, New Alipore Block O', 'Kolkata', 'West Bengal', '700053', 'Regular Customer - boAt speakers and ear tips'),
            ('Sandeep', 'Joshi', 'sandeep.joshi', 'sandeep.j@example.com', '+91 9820099001', 'Flat 602, Vasant Vihar, Pokhran Road 2', 'Thane', 'Maharashtra', '400610', 'Regular Customer - OnePlus accessory user'),
            ('Ritu', 'Saxena', 'ritu.saxena', 'ritu.s@example.com', '+91 9415011223', 'Flat 204, Gomti Nagar Phase 2', 'Lucknow', 'Uttar Pradesh', '226010', 'New Customer - TWS earbuds buyer'),
            ('Karthik', 'Swaminathan', 'karthik.swami', 'karthik.s@example.com', '+91 9841022334', 'No 28, Harrington Road, Chetpet', 'Chennai', 'Tamil Nadu', '600031', 'Premium Customer - High fidelity DAC & headphones'),
            ('Meera', 'Nambiar', 'meera.nambiar', 'meera.n@example.com', '+91 9847033445', 'Panampilly Nagar Main Avenue', 'Kochi', 'Kerala', '682036', 'Regular Customer - Wireless earphones'),
            ('Harish', 'Rao', 'harish.rao', 'harish.r@example.com', '+91 9845044556', 'Flat 102, 11th Main, Malleshwaram', 'Bengaluru', 'Karnataka', '560003', 'Regular Customer - Family multi-pack cables & chargers'),
            ('Swati', 'Mukherjee', 'swati.mukherjee', 'swati.m@example.com', '+91 9831055667', 'Salt Lake Sector 1, Block BD', 'Kolkata', 'West Bengal', '700064', 'New Customer - boAt Airdopes'),
            ('Vivek', 'Bansal', 'vivek.bansal', 'vivek.b@example.com', '+91 9810066778', 'House 56, Sector 15', 'Noida', 'Uttar Pradesh', '201301', 'Regular Customer - GaN chargers & power accessories'),
            ('Shalini', 'Pillai', 'shalini.pillai', 'shalini.p@example.com', '+91 9847077889', 'Flat 402, Kowdiar Heights', 'Thiruvananthapuram', 'Kerala', '695003', 'Regular Customer - Sony compact Bluetooth speakers'),
            ('Gaurav', 'Bhatia', 'gaurav.bhatia', 'gaurav.b@example.com', '+91 9811088990', 'C-4/12, Safdarjung Development Area', 'New Delhi', 'Delhi', '110016', 'Premium Customer - Flagship ANC headphones'),
            ('Tanvi', 'Shah', 'tanvi.shah', 'tanvi.s@example.com', '+91 9825099112', 'Flat 701, Iscon Platinum, Bopal', 'Ahmedabad', 'Gujarat', '380058', 'New Customer - Fashion earbuds'),
            ('Arvind', 'Raman', 'arvind.raman', 'arvind.r@example.com', '+91 9880011223', 'Flat 502, Prestige Lakeside Habitat, Varthur', 'Bengaluru', 'Karnataka', '560087', 'Regular Customer - Multi-port car chargers'),
            ('Shruti', 'Tiwari', 'shruti.tiwari', 'shruti.t@example.com', '+91 9829022334', 'Plot 45, Vaishali Nagar', 'Jaipur', 'Rajasthan', '302021', 'Regular Customer - Noise earbuds & neckbands'),
            ('Naveen', 'Kumar', 'naveen.kumar', 'naveen.k@example.com', '+91 9845033445', 'Flat 101, Indiranagar 100ft Road', 'Bengaluru', 'Karnataka', '560038', 'Regular Customer - boAt Rockerz user'),
            ('Anupama', 'Shenoy', 'anupama.shenoy', 'anupama.s@example.com', '+91 9886044556', 'Kadri Temple Road', 'Mangaluru', 'Karnataka', '575002', 'Regular Customer - Earbuds for commute'),
            ('Kishore', 'Menon', 'kishore.menon', 'kishore.m@example.com', '+91 9847055667', 'Flat 604, Skyline Imperial, Kaloor', 'Kochi', 'Kerala', '682017', 'Premium Customer - JBL Flip 6 owner'),
            ('Bhavna', 'Mishra', 'bhavna.mishra', 'bhavna.m@example.com', '+91 9415066778', 'Plot 18, Hazratganj Civil Lines', 'Lucknow', 'Uttar Pradesh', '226001', 'New Customer - OnePlus Bullets Wireless'),
            ('Tarun', 'Aggarwal', 'tarun.aggarwal', 'tarun.a@example.com', '+91 9810077889', 'House 142, Sector 21-A', 'Faridabad', 'Haryana', '121001', 'Regular Customer - 65W fast charger & power bank'),
            ('Preeti', 'Desai', 'preeti.desai', 'preeti.d@example.com', '+91 9820088990', 'Flat 1102, Hiranandani Estate, Ghodbunder', 'Thane', 'Maharashtra', '400607', 'Regular Customer - Travel carrying cases'),
            ('Girish', 'Babu', 'girish.babu', 'girish.b@example.com', '+91 9849099001', 'Plot 67, Madhapur Main Road', 'Hyderabad', 'Telangana', '500081', 'Regular Customer - Replacement audio accessories'),
            ('Lavanya', 'Sundaram', 'lavanya.sundaram', 'lavanya.s@example.com', '+91 9840011223', 'Flat 3A, Karpagam Gardens, Adyar', 'Chennai', 'Tamil Nadu', '600020', 'Regular Customer - TWS earbuds'),
            ('Nitin', 'Mahajan', 'nitin.mahajan', 'nitin.m@example.com', '+91 9822022334', 'Flat 401, Baner Pinnacle, Baner Road', 'Pune', 'Maharashtra', '411045', 'Regular Customer - Power banks and cables'),
            ('Pallavi', 'Soni', 'pallavi.soni', 'pallavi.s@example.com', '+91 9829033445', 'Plot 23, Shastri Nagar', 'Jodhpur', 'Rajasthan', '342003', 'New Customer - Pink color earbuds'),
            ('Rakesh', 'Prasad', 'rakesh.prasad', 'rakesh.p@example.com', '+91 9831044556', 'Flat 2C, Lake Town Block B', 'Kolkata', 'West Bengal', '700089', 'Regular Customer - Bluetooth speakers'),
            ('Smita', 'Gokhale', 'smita.gokhale', 'smita.g@example.com', '+91 9820055667', 'Flat 801, Raheja Vistas, Chandivali', 'Mumbai', 'Maharashtra', '400072', 'Premium Customer - Sony WH-1000XM4'),
            ('Ashwin', 'Murthy', 'ashwin.murthy', 'ashwin.m@example.com', '+91 9845066778', 'Flat 302, Sobha Morzaria, Bannerghatta', 'Bengaluru', 'Karnataka', '560076', 'Regular Customer - Samsung chargers & cables'),
            ('Geeta', 'Choudhary', 'geeta.choudhary', 'geeta.c@example.com', '+91 9811077889', 'Flat 504, Express Greens, Sector 1', 'Gurugram', 'Haryana', '122001', 'New Customer - Wireless neckbands'),
            ('Manoj', 'Pandey', 'manoj.pandey', 'manoj.p@example.com', '+91 9450088990', 'Flat 12, Sigra Commercial Complex', 'Varanasi', 'Uttar Pradesh', '221010', 'Regular Customer - boAt party speaker'),
            ('Archana', 'Nambisan', 'archana.nambisan', 'archana.a@example.com', '+91 9847099001', 'Hill Palace Road, Tripunithura', 'Kochi', 'Kerala', '682301', 'Regular Customer - Audio accessories'),
            ('Chetan', 'Bhagat', 'chetan.bhagat', 'chetan.b@example.com', '+91 9825011223', 'Flat 603, Bodakdev Royal, SG Highway', 'Ahmedabad', 'Gujarat', '380054', 'Regular Customer - GaN power adapter'),
            ('Deepa', 'Balakrishnan', 'deepa.balakrishnan', 'deepa.b@example.com', '+91 9840022334', 'Flat 4B, Ceebros Boulevard, OMR', 'Chennai', 'Tamil Nadu', '600097', 'Regular Customer - Noise VS102 earbuds'),
            ('Hemant', 'Somani', 'hemant.somani', 'hemant.s@example.com', '+91 9829044667', 'Civil Lines, Near Circuit House', 'Ajmer', 'Rajasthan', '305001', 'New Customer - Replacement silicone tips'),
            ('Indira', 'Subramanian', 'indira.subramanian', 'indira.sub@example.com', '+91 9880055778', 'Flat 201, Brigade Millennium, JP Nagar', 'Bengaluru', 'Karnataka', '560078', 'Regular Customer - Samsung Buds2'),
            ('Jaspreet', 'Singh', 'jaspreet.singh', 'jaspreet.s@example.com', '+91 9814066889', 'House 88, Model Town Phase 1', 'Ludhiana', 'Punjab', '141002', 'Regular Customer - Outdoor party speaker'),
            ('Komal', 'Kapoor', 'komal.kapoor', 'komal.k@example.com', '+91 9810077990', 'Flat 901, DLF Phase 5, Golf Course Road', 'Gurugram', 'Haryana', '122002', 'Premium Customer - Sony WH-1000XM5'),
            ('Lokesh', 'Reddy', 'lokesh.reddy', 'lokesh.l@example.com', '+91 9849088001', 'Plot 24, Kavuri Hills, Madhapur', 'Hyderabad', 'Telangana', '500081', 'Regular Customer - 3-in-1 fast cables'),
            ('Madhavi', 'Latha', 'madhavi.latha', 'madhavi.l@example.com', '+91 9848099112', 'Flat 302, Waltair Uplands', 'Visakhapatnam', 'Andhra Pradesh', '530003', 'Regular Customer - boAt Airdopes 141'),
            ('Nikhil', 'Kamath', 'nikhil.kamath', 'nikhil.k@example.com', '+91 9845011334', 'Flat 1602, Kingfisher Towers, Lavelle Road', 'Bengaluru', 'Karnataka', '560001', 'Premium Customer - High-end audio setups'),
            ('Pradeep', 'Rawat', 'pradeep.rawat', 'pradeep.r@example.com', '+91 9412022445', 'Rajpur Road, Near Jakhan', 'Dehradun', 'Uttarakhand', '248001', 'New Customer - Neckband earphones'),
            ('Radhika', 'Merchant', 'radhika.merchant', 'radhika.m@example.com', '+91 9820033556', 'Flat 2201, Lodha Bellissimo, Mahalaxmi', 'Mumbai', 'Maharashtra', '400011', 'Premium Customer - Noise-cancelling earbuds'),
            ('Sanjay', 'Bansal', 'sanjay.bansal', 'sanjay.bansal@example.com', '+91 9811044667', 'Flat 401, ATS Greens, Sector 93A', 'Noida', 'Uttar Pradesh', '201304', 'Regular Customer - 20000mAh Power bank'),
            ('Usha', 'Narayanan', 'usha.narayanan', 'usha.n@example.com', '+91 9840055778', 'No 15, Cenotaph Road, Teynampet', 'Chennai', 'Tamil Nadu', '600018', 'Regular Customer - JBL Go speaker'),
            ('Varun', 'Dhawan', 'varun.dhawan', 'varun.d@example.com', '+91 9820066889', 'Flat 802, Juhu Tara Road, Juhu', 'Mumbai', 'Maharashtra', '400049', 'Regular Customer - Gym workout neckbands'),
        ]

        created_customers = []

        for fname, lname, uname, email, phone, addr, city, state, pin, notes in indian_customers:
            u, created = User.objects.get_or_create(username=uname, defaults={
                'email': email,
                'first_name': fname,
                'last_name': lname,
                'is_staff': False,
                'is_superuser': False,
            })
            if created or not u.password:
                u.set_password('Customer@123')
                u.save()

            prof, _ = CustomerProfile.objects.get_or_create(user=u)
            prof.phone = phone
            prof.role = 'customer'
            prof.save()

            Address.objects.get_or_create(
                user=u,
                is_default=True,
                defaults={
                    'full_name': f"{fname} {lname}",
                    'phone': phone,
                    'street_address': addr,
                    'city': city,
                    'state': state,
                    'postal_code': pin,
                }
            )
            created_customers.append((u, fname, lname, phone, addr, city, state, pin))

        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured {len(created_customers)} Indian customer accounts with full addresses"))
        return created_customers

    # -------------------------------------------------------------------------
    # 11. Historical Orders (120 Orders over 10 Months)
    # -------------------------------------------------------------------------
    def seed_orders(self, customers):
        self.stdout.write("11. Seeding 120 Historical Sample Orders with Complete Financial Math...")
        products = list(Product.objects.filter(is_active=True))
        coupons = ['WELCOME10', 'AUDIO15', 'FIRSTORDER', 'TECH10', '']
        payment_methods = ['upi', 'card', 'netbanking', 'cod']
        couriers = ['BlueDart Express', 'Delhivery Express', 'DTDC Express', 'India Post Speed Post']

        # Status distribution:
        # 75 delivered, 12 shipped, 6 out_for_delivery, 8 processing, 4 packed, 5 confirmed, 3 pending, 7 cancelled = 120 orders
        order_status_pool = (
            ['delivered'] * 75 +
            ['shipped'] * 12 +
            ['out_for_delivery'] * 6 +
            ['processing'] * 8 +
            ['packed'] * 4 +
            ['confirmed'] * 5 +
            ['pending'] * 3 +
            ['cancelled'] * 7
        )
        random.shuffle(order_status_pool)

        now = timezone.now()
        seeded_orders = []

        for idx, target_status in enumerate(order_status_pool, start=1):
            cust_idx = idx % len(customers)
            user, fname, lname, phone, street, city, state, pin = customers[cust_idx]

            # Spread orders across the last 300 days
            days_ago = max(1, int(300 * (1 - (idx / len(order_status_pool))))) + random.randint(0, 5)
            order_time = now - timedelta(days=days_ago, hours=random.randint(1, 20), minutes=random.randint(1, 55))

            order_num = f"ORD-2026-{1000 + idx}"
            inv_num = f"INV-2026-{1000 + idx}"

            # Pick 1 to 3 products
            sample_items = random.sample(products, random.randint(1, 3))
            subtotal = Decimal('0.00')
            items_payload = []

            for p in sample_items:
                qty = random.randint(1, 2)
                price = p.discounted_price or p.original_price
                line_total = price * qty
                subtotal += line_total
                items_payload.append((p, qty, price, line_total))

            # Shipping charge logic (free over 499)
            shipping_charge = Decimal('0.00') if subtotal >= Decimal('499.00') else Decimal('49.00')

            # Coupon discount
            coupon_applied = coupons[idx % len(coupons)] if idx % 4 == 0 else ''
            discount_amount = Decimal('0.00')
            if coupon_applied == 'WELCOME10':
                discount_amount = min(Decimal('300.00'), (subtotal * Decimal('0.10')))
            elif coupon_applied == 'AUDIO15' and subtotal >= Decimal('1499.00'):
                discount_amount = min(Decimal('750.00'), (subtotal * Decimal('0.15')))
            elif coupon_applied == 'FIRSTORDER' and subtotal >= Decimal('999.00'):
                discount_amount = Decimal('200.00')
            elif coupon_applied == 'TECH10' and subtotal >= Decimal('999.00'):
                discount_amount = min(Decimal('500.00'), (subtotal * Decimal('0.10')))

            discount_amount = round(discount_amount, 2)
            grand_total = subtotal - discount_amount + shipping_charge

            # GST Math (18% inclusive in consumer selling price)
            taxable_subtotal = round(subtotal / Decimal('1.18'), 2)
            total_gst = subtotal - taxable_subtotal

            is_interstate = (state.lower() != 'karnataka')
            if is_interstate:
                cgst = Decimal('0.00')
                sgst = Decimal('0.00')
                igst = total_gst
            else:
                cgst = round(total_gst / Decimal('2.0'), 2)
                sgst = total_gst - cgst
                igst = Decimal('0.00')

            pay_method = payment_methods[idx % len(payment_methods)]

            # Payment status
            if target_status == 'cancelled':
                pay_status = 'refunded' if pay_method != 'cod' else 'failed'
            elif target_status == 'pending':
                pay_status = 'pending'
            else:
                pay_status = 'paid'

            order, created = Order.objects.get_or_create(
                order_number=order_num,
                defaults={
                    'user': user,
                    'status': target_status,
                    'subtotal': subtotal,
                    'discount_amount': discount_amount,
                    'delivery_charge': shipping_charge,
                    'gst_amount': total_gst,
                    'cgst_amount': cgst,
                    'sgst_amount': sgst,
                    'igst_amount': igst,
                    'is_interstate': is_interstate,
                    'invoice_number': inv_num,
                    'grand_total': grand_total,
                    'shipping_full_name': f"{fname} {lname}",
                    'shipping_phone': phone,
                    'shipping_street_address': street,
                    'shipping_city': city,
                    'shipping_state': state,
                    'shipping_postal_code': pin,
                    'billing_full_name': f"{fname} {lname}",
                    'billing_street_address': street,
                    'billing_city': city,
                    'billing_state': state,
                    'billing_postal_code': pin,
                    'payment_method': pay_method,
                    'payment_status': pay_status,
                    'coupon_code': coupon_applied,
                    'internal_notes': f"Seeded e-commerce transaction order #{idx} ({target_status})",
                }
            )

            # Fix creation timestamp to reflect realistic distribution
            Order.objects.filter(pk=order.pk).update(created_at=order_time, updated_at=order_time)

            # Create OrderItems
            for prod, q, unit_p, l_total in items_payload:
                OrderItem.objects.get_or_create(
                    order=order,
                    product=prod,
                    defaults={
                        'product_name': prod.name,
                        'product_image': prod.images.first().image_url if prod.images.exists() else '',
                        'unit_price': unit_p,
                        'hsn_code': prod.hsn_code or '8518',
                        'tax_rate': Decimal('18.00'),
                        'quantity': q,
                        'item_total': l_total,
                    }
                )

            # Create Payment Record
            txn_prefix = 'TXN-UPI' if pay_method == 'upi' else ('TXN-CARD' if pay_method == 'card' else 'TXN-NET')
            Payment.objects.get_or_create(
                order=order,
                defaults={
                    'method': pay_method,
                    'status': 'completed' if pay_status == 'paid' else ('refunded' if pay_status == 'refunded' else 'pending'),
                    'transaction_id': f"{txn_prefix}-{uuid.uuid4().hex[:10].upper()}",
                    'razorpay_payment_id': f"pay_{uuid.uuid4().hex[:14]}",
                    'amount': grand_total,
                    'notes': f"Payment gateway reconciliation for {order.order_number}",
                }
            )

            # Create Shipment
            if target_status in ['delivered', 'shipped', 'out_for_delivery', 'packed']:
                courier = couriers[idx % len(couriers)]
                tracking_no = f"{courier[:2].upper()}{random.randint(100000000, 999999999)}IN"
                ship_status = 'delivered' if target_status == 'delivered' else ('in_transit' if target_status == 'shipped' else target_status)
                Shipment.objects.get_or_create(
                    order=order,
                    defaults={
                        'courier_name': courier,
                        'tracking_number': tracking_no,
                        'tracking_url': f"https://track.techbazaar.in/?awb={tracking_no}",
                        'status': ship_status,
                        'dispatch_date': order_time + timedelta(hours=12),
                        'estimated_delivery': order_time + timedelta(days=3),
                        'delivered_date': (order_time + timedelta(days=2, hours=14)) if target_status == 'delivered' else None,
                        'notes': f"Dispatched via standard air express network. AWB {tracking_no}",
                    }
                )

            # Create Order Status History Progression
            history_milestones = ['confirmed']
            if target_status in ['processing', 'packed', 'shipped', 'out_for_delivery', 'delivered']:
                history_milestones.append('processing')
            if target_status in ['packed', 'shipped', 'out_for_delivery', 'delivered']:
                history_milestones.append('packed')
            if target_status in ['shipped', 'out_for_delivery', 'delivered']:
                history_milestones.append('shipped')
            if target_status in ['out_for_delivery', 'delivered']:
                history_milestones.append('out_for_delivery')
            if target_status == 'delivered':
                history_milestones.append('delivered')
            if target_status == 'cancelled':
                history_milestones.append('cancelled')

            prev_stat = ''
            for h_idx, m_status in enumerate(history_milestones):
                OrderStatusHistory.objects.get_or_create(
                    order=order,
                    to_status=m_status,
                    defaults={
                        'from_status': prev_stat,
                        'notes': f"Automated state change to {m_status} at logistics scan point.",
                    }
                )
                prev_stat = m_status

            # Create Comprehensive Billing Documents
            comp_snap = {
                'name': 'TechBazaar',
                'legal_name': 'TechBazaar Retail Private Limited',
                'gstin': '29AABCT1337M1Z5',
                'pan': 'AABCT1337M',
                'address': 'TechBazaar Towers, Koramangala 5th Block, Bengaluru, Karnataka 560095',
                'email': 'support@techbazaar.in',
                'phone': '+91 80 4912 7000',
                'logo_url': '/logo.png'
            }
            cust_snap = {
                'name': f"{fname} {lname}",
                'phone': phone,
                'shipping_address': f"{street}, {city}, {state} - {pin}",
                'billing_address': f"{street}, {city}, {state} - {pin}",
                'state': state,
                'is_interstate': is_interstate,
            }
            items_snap = [
                {
                    'product_name': it.product_name,
                    'hsn_code': it.hsn_code,
                    'quantity': it.quantity,
                    'unit_price': float(it.unit_price),
                    'tax_rate': float(it.tax_rate),
                    'item_total': float(it.item_total),
                    'taxable_value': round(float(it.item_total) / 1.18, 2),
                    'gst_amount': round(float(it.item_total) - (float(it.item_total) / 1.18), 2)
                } for it in order.items.all()
            ]

            # 1. Tax Invoice
            BillingDocument.objects.get_or_create(
                document_number=inv_num,
                defaults={
                    'document_type': 'tax_invoice',
                    'order': order,
                    'user': user,
                    'total_amount': grand_total,
                    'taxable_amount': taxable_subtotal,
                    'tax_amount': total_gst,
                    'cgst_amount': cgst,
                    'sgst_amount': sgst,
                    'igst_amount': igst,
                    'company_snapshot': comp_snap,
                    'customer_snapshot': cust_snap,
                    'items_snapshot': items_snap,
                    'notes': 'Official GST Tax Invoice issued under Rule 46 of CGST Rules 2017'
                }
            )

            # 2. Billing Slip
            BillingDocument.objects.get_or_create(
                document_number=f"BS-{order.order_number}",
                defaults={
                    'document_type': 'billing_slip',
                    'order': order,
                    'user': user,
                    'total_amount': grand_total,
                    'taxable_amount': taxable_subtotal,
                    'tax_amount': total_gst,
                    'company_snapshot': comp_snap,
                    'customer_snapshot': cust_snap,
                    'items_snapshot': items_snap,
                    'notes': 'Point of Sale Retail Billing Receipt'
                }
            )

            # 3. Packing Slip
            BillingDocument.objects.get_or_create(
                document_number=f"PS-{order.order_number}",
                defaults={
                    'document_type': 'packing_slip',
                    'order': order,
                    'user': user,
                    'total_amount': grand_total,
                    'company_snapshot': comp_snap,
                    'customer_snapshot': cust_snap,
                    'items_snapshot': items_snap,
                    'notes': 'Warehouse Logistics Fulfillment Packing Slip'
                }
            )

            # 4. Credit Note for Cancelled Orders
            if target_status == 'cancelled':
                BillingDocument.objects.get_or_create(
                    document_number=f"CRN-{order.order_number}",
                    defaults={
                        'document_type': 'credit_note',
                        'order': order,
                        'user': user,
                        'total_amount': grand_total,
                        'taxable_amount': taxable_subtotal,
                        'tax_amount': total_gst,
                        'cgst_amount': cgst,
                        'sgst_amount': sgst,
                        'igst_amount': igst,
                        'company_snapshot': comp_snap,
                        'customer_snapshot': cust_snap,
                        'items_snapshot': items_snap,
                        'notes': f"Credit Note issued against cancellation of Order #{order.order_number}"
                    }
                )

            seeded_orders.append(order)

        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured {len(seeded_orders)} orders with payments, shipments, and billing slips"))
        return seeded_orders

    # -------------------------------------------------------------------------
    # 12. Returns & Refunds
    # -------------------------------------------------------------------------
    def seed_returns_and_refunds(self, orders):
        self.stdout.write("12. Seeding Reverse Logistics Return Requests & Refunds...")
        delivered_orders = [o for o in orders if o.status == 'delivered']

        return_cases = [
            ("Sound imbalance in left earbud", "After 2 days of usage, the left bud volume dropped noticeably compared to the right.", "refund_processed", Decimal('1526.60'), "Item inspected. Audio imbalance verified. Full refund initiated."),
            ("Wrong color variant received", "Ordered Arctic White but received Carbon Black in the sealed package.", "refund_processed", Decimal('1999.00'), "Customer sent unboxing video. Sealed return accepted. Replacement voucher processed."),
            ("Intermittent Bluetooth disconnection", "Earbuds drop connection repeatedly when phone is in pocket.", "refund_processed", Decimal('2237.20'), "Defective Bluetooth 5.3 module confirmed by service center. Refund completed."),
            ("Charging port loose on speaker", "The USB-C cable doesn't click into the charging port firmly.", "refund_processed", Decimal('3495.00'), "Hardware loose connector confirmed. Refund credited to original payment method."),
            ("Uncomfortable ear fit", "The ear tips do not seal well in my ears even with large size tips.", "refund_processed", Decimal('1799.55'), "Customer return within 7 days return window. Item in pristine condition. Refund completed."),
            ("ANC whistling sound during outdoor wind", "A piercing whistling sound occurs when ANC is turned on in windy weather.", "item_inspected", Decimal('3989.43'), "Returned unit received at Bengaluru central returns hub. Acoustic testing in progress."),
            ("Bass distortion at high volume", "At volumes above 80%, low frequency sounds crackle.", "item_inspected", Decimal('1999.60'), "Physical unit received. Awaiting acoustic lab frequency sweep testing."),
            ("Box seal tampered during transit", "The outer brand holographic seal was cut when courier handed it over.", "item_picked_up", Decimal('2899.00'), "Reverse pickup completed by BlueDart Express. In transit to warehouse."),
            ("Purchased wrong model by mistake", "Wanted over-ear headphones but accidentally ordered on-ear.", "item_picked_up", Decimal('1516.20'), "Reverse pickup scheduled with courier. Awaiting warehouse receipt."),
            ("Battery does not hold rated charge", "Discharges within 3 hours instead of advertised 8 hours.", "approved", Decimal('1499.50'), "Return request approved. Courier pickup assigned."),
            ("Gift duplicate item", "Received duplicate gift for birthday, requesting unopened return.", "approved", Decimal('1999.00'), "Approved under 7-day unopened policy. Pickup in progress."),
            ("Customer reported damaged after water immersion", "Dropped in swimming pool, claiming IP68 waterproof rating failed.", "rejected", Decimal('0.00'), "Inspection revealed deep chlorine corrosion beyond certified IP limits. Warranty voided."),
        ]

        for idx, (reason, desc, ret_status, ref_amt, adm_notes) in enumerate(return_cases):
            if idx < len(delivered_orders):
                ord_obj = delivered_orders[idx]
                ret_req, _ = ReturnRequest.objects.get_or_create(
                    order=ord_obj,
                    defaults={
                        'user': ord_obj.user,
                        'reason': reason,
                        'description': desc,
                        'status': ret_status,
                        'admin_notes': adm_notes,
                        'refund_amount': ref_amt,
                    }
                )

                if ret_status == 'refund_processed' and ref_amt > 0:
                    BillingDocument.objects.get_or_create(
                        document_number=f"REF-{ord_obj.order_number}",
                        defaults={
                            'document_type': 'refund_receipt',
                            'order': ord_obj,
                            'user': ord_obj.user,
                            'total_amount': ref_amt,
                            'notes': f"Official refund voucher for return #{ret_req.id}. {adm_notes}"
                        }
                    )

        ret_count = ReturnRequest.objects.count()
        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured {ret_count} reverse logistics return cases and refund slips"))

    # -------------------------------------------------------------------------
    # 13. Product Reviews & Ratings (140+ Authentic Reviews)
    # -------------------------------------------------------------------------
    def seed_product_reviews(self, customers):
        self.stdout.write("13. Seeding Realistic Verified Customer Reviews & Star Ratings...")
        products = list(Product.objects.filter(is_active=True))

        review_templates = [
            (5, "Outstanding soundstage and thumping bass!", "I have been using these for over 3 weeks now. The bass is deep, tight, and does not muddy the vocals. Battery life is easily 35+ hours with the case. Absolutely worth every rupee."),
            (5, "Best purchase of the year for remote work", "Call clarity is crystal clear thanks to the quad mic ENx tech. My team could hear me perfectly even while I was sitting in a noisy cafe. Multipoint pairing works seamlessly."),
            (4, "Great audio quality, ANC is decent", "The sound quality is punchy and high frequencies are crisp. Active noise cancellation blocks out fan and AC hum easily, though loud human chatter still bleeds through a bit. 4.5 stars."),
            (5, "Incredible fast charging speeds!", "Charges up to 80% in barely 25 minutes. Built quality is top-notch and heat management is surprisingly cool even under fast SUPERVOOC delivery."),
            (4, "Very comfortable for long workout sessions", "Ergonomics are superb. They do not fall out during 5k morning jogs. Sweat resistance holds up well. Highly recommended for sports enthusiasts."),
            (5, "Studio grade spatial audio clarity", "Sony/JBL tuning never disappoints. The instrument separation on lossless tracks via Apple Music / Tidal is mind blowing. Ear cushions are plush and comfortable."),
            (3, "Good sound but case finish scratches easily", "Audio quality and latency for gaming are surprisingly good, but the glossy case picked up micro scratches in my pocket within 3 days. Recommend using a protective silicone sleeve."),
            (5, "Superb battery backup and seamless Bluetooth pairing", "Instant Google Fast Pair connection. Battery just keeps going. I only charge once a week for my daily 2-hour office commute."),
            (4, "Solid build quality, premium braided cable", "Connectors feel sturdy and heavy-duty. Fast charge works as advertised on my Galaxy S24 Ultra. Braiding feels premium and tangle-free."),
            (5, "Thunderous party bass in an ultra portable form factor", "Took this speaker for our weekend beach camping trip. Loud, clear, punchy sound that filled the entire campsite. Survived water splashes without any hiccup!"),
            (4, "Value for money wireless audio", "At this price segment, you cannot ask for more. Build feels durable, battery is long-lasting, and the companion app EQ presets are genuinely useful."),
            (5, "Flawless ANC and plush comfort", "Best noise cancellation in the market. Flying with these is a bliss. Completely silences airplane engine rumble."),
        ]

        total_seeded_reviews = 0

        for p_idx, prod in enumerate(products):
            # Seed 1 to 3 reviews per product
            num_reviews = 2 if p_idx % 2 == 0 else 1
            for r_i in range(num_reviews):
                c_idx = (p_idx * 3 + r_i) % len(customers)
                user = customers[c_idx][0]

                rating, title, comment = review_templates[(p_idx + r_i) % len(review_templates)]

                rev, created = Review.objects.get_or_create(
                    product=prod,
                    user=user,
                    defaults={
                        'rating': rating,
                        'title': title,
                        'comment': comment,
                        'status': 'approved',
                        'is_verified_purchase': True,
                    }
                )
                if created:
                    total_seeded_reviews += 1

            # Recalculate average rating & review count for product
            prod_reviews = Review.objects.filter(product=prod, status='approved')
            if prod_reviews.exists():
                avg_rat = prod_reviews.aggregate(models_avg=Avg('rating'))['models_avg']
                prod.rating = round(Decimal(str(avg_rat or 4.5)), 1)
                prod.review_count = prod_reviews.count() + random.randint(18, 140)
                prod.save(update_fields=['rating', 'review_count'])

        total_revs = Review.objects.count()
        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured {total_revs} verified customer reviews across all products"))

    # -------------------------------------------------------------------------
    # 14. Stock Movements (Inventory Ledger)
    # -------------------------------------------------------------------------
    def seed_stock_movements(self, orders):
        self.stdout.write("14. Reconciling Warehouse Stock Ledger & Movements...")
        products = list(Product.objects.all())
        admin_user = User.objects.filter(is_superuser=True).first()

        # Generate movements for purchase orders (stock_in)
        pos = PurchaseOrder.objects.filter(status='received').prefetch_related('items')
        for po in pos[:20]:
            for item in po.items.all():
                p = item.product
                StockMovement.objects.get_or_create(
                    product=p,
                    movement_type='stock_in',
                    reference=po.po_number,
                    defaults={
                        'quantity': item.quantity_received,
                        'previous_stock': p.stock_quantity,
                        'new_stock': p.stock_quantity + item.quantity_received,
                        'performed_by': admin_user,
                        'notes': f"Inward goods receipt against {po.po_number} from {po.supplier.name}",
                    }
                )

        # Generate movements for orders (order_fulfilled)
        for ord_obj in orders[:40]:
            if ord_obj.status in ['delivered', 'shipped']:
                for it in ord_obj.items.all():
                    if it.product:
                        StockMovement.objects.get_or_create(
                            product=it.product,
                            movement_type='order_fulfilled',
                            reference=ord_obj.order_number,
                            defaults={
                                'quantity': -it.quantity,
                                'previous_stock': it.product.stock_quantity + it.quantity,
                                'new_stock': it.product.stock_quantity,
                                'performed_by': admin_user,
                                'notes': f"Dispatched for Order #{ord_obj.order_number}",
                            }
                        )

        # Generate movements for returns (return_restock)
        returns = ReturnRequest.objects.filter(status='refund_processed').select_related('order')
        for ret in returns:
            first_item = ret.order.items.first()
            if first_item and first_item.product:
                StockMovement.objects.get_or_create(
                    product=first_item.product,
                    movement_type='return_restock',
                    reference=f"RET-{ret.id}",
                    defaults={
                        'quantity': 1,
                        'previous_stock': first_item.product.stock_quantity - 1,
                        'new_stock': first_item.product.stock_quantity,
                        'performed_by': admin_user,
                        'notes': f"Restocked following customer return inspection #{ret.id}",
                    }
                )

        # Generate warehouse cycle count adjustments
        for p in products[:15]:
            StockMovement.objects.get_or_create(
                product=p,
                movement_type='adjustment',
                reference='CYCLE-AUDIT-2026',
                defaults={
                    'quantity': 0,
                    'previous_stock': p.stock_quantity,
                    'new_stock': p.stock_quantity,
                    'performed_by': admin_user,
                    'notes': "Periodic physical stock audit matched system ledger perfectly.",
                }
            )

        sm_count = StockMovement.objects.count()
        self.stdout.write(self.style.SUCCESS(f"   ✓ Configured {sm_count} warehouse stock ledger audit records"))
