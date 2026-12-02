import os
import django
import random
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from accounts.models import CustomerProfile, Address
from brands.models import Brand
from categories.models import Category
from products.models import Product, ProductImage, ProductSpecification
from inventory.models import Inventory
from coupons.models import Coupon
from orders.models import Order, OrderItem
from payments.models import Payment
from reviews.models import Review

def seed():
    print("Starting database seed...")

    # 1. Create Admin & Customer Users
    admin_user, _ = User.objects.get_or_create(username='admin', defaults={
        'email': 'admin@ecom-audio.demo',
        'first_name': 'Admin',
        'last_name': 'Manager',
        'is_staff': True,
        'is_superuser': True
    })
    admin_user.set_password('Admin@123')
    admin_user.save()
    CustomerProfile.objects.get_or_create(user=admin_user, defaults={'phone': '+91 9876543210'})

    demo_customer, _ = User.objects.get_or_create(username='customer', defaults={
        'email': 'customer@ecom-audio.demo',
        'first_name': 'Alex',
        'last_name': 'Johnson',
        'is_staff': False
    })
    demo_customer.set_password('Customer@123')
    demo_customer.save()
    CustomerProfile.objects.get_or_create(user=demo_customer, defaults={'phone': '+91 9123456780'})
    Address.objects.get_or_create(
        user=demo_customer,
        defaults={
            'full_name': 'Alex Johnson',
            'phone': '+91 9123456780',
            'street_address': 'Flat 402, Skyline Towers, MG Road',
            'city': 'Bengaluru',
            'state': 'Karnataka',
            'postal_code': '560001',
            'is_default': True
        }
    )

    rahul_customer, _ = User.objects.get_or_create(username='rahul', defaults={
        'email': 'rahul.sharma@ecom-audio.demo',
        'first_name': 'Rahul',
        'last_name': 'Sharma',
        'is_staff': False
    })
    rahul_customer.set_password('Rahul@123')
    rahul_customer.save()
    CustomerProfile.objects.get_or_create(user=rahul_customer, defaults={'phone': '+91 9988776655'})
    Address.objects.get_or_create(
        user=rahul_customer,
        defaults={
            'full_name': 'Rahul Sharma',
            'phone': '+91 9988776655',
            'street_address': 'Plot 18, Cyber Enclave, Hitech City',
            'city': 'Hyderabad',
            'state': 'Telangana',
            'postal_code': '500081',
            'is_default': True
        }
    )
    print("Users created: admin (Admin@123), customer (Customer@123), rahul (Rahul@123)")

    # 2. Categories
    categories_data = [
        {
            'name': 'TWS Earbuds',
            'slug': 'tws-earbuds',
            'description': 'True wireless earbuds with active noise cancellation, deep bass, and ultra-long playback.',
            'image': 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=600&auto=format&fit=crop&q=80',
            'icon': 'Ear'
        },
        {
            'name': 'Bluetooth Neckbands',
            'slug': 'bluetooth-neckbands',
            'description': 'Ergonomic neckbands designed for gym, workouts, sports, and all-day audio comfort.',
            'image': 'https://images.unsplash.com/photo-1572536147248-ac59a8abfa4b?w=600&auto=format&fit=crop&q=80',
            'icon': 'Activity'
        },
        {
            'name': 'Wireless Headphones',
            'slug': 'wireless-headphones',
            'description': 'Over-ear and on-ear audiophile headphones with premium spatial audio and studio clarity.',
            'image': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop&q=80',
            'icon': 'Headphones'
        },
        {
            'name': 'Bluetooth Speakers',
            'slug': 'bluetooth-speakers',
            'description': 'Portable waterproof party speakers with punchy bass, RGB lighting, and party daisy-chaining.',
            'image': 'https://images.unsplash.com/photo-1545454675-3531b543be5d?w=600&auto=format&fit=crop&q=80',
            'icon': 'Speaker'
        },
        {
            'name': 'Audio Accessories',
            'slug': 'audio-accessories',
            'description': 'Premium braided aux cables, DAC adapters, headphone stands, and protective cases.',
            'image': 'https://images.unsplash.com/photo-1583394838336-acd977736f90?w=600&auto=format&fit=crop&q=80',
            'icon': 'Cable'
        }
    ]

    cat_map = {}
    for cdata in categories_data:
        cat, _ = Category.objects.get_or_create(slug=cdata['slug'], defaults=cdata)
        cat_map[cdata['slug']] = cat

    # 3. Brands
    brands_data = [
        {'name': 'boAt', 'slug': 'boat', 'description': 'India leading audio brand known for signature super extra bass and bold style.', 'is_featured': True},
        {'name': 'Noise', 'slug': 'noise', 'description': 'Smart lifestyle and high-fidelity audio engineering for modern creators.', 'is_featured': True},
        {'name': 'realme', 'slug': 'realme', 'description': 'Dare to leap with cutting-edge ANC, titanium dynamic drivers, and sleek aesthetics.', 'is_featured': True},
        {'name': 'OnePlus', 'slug': 'oneplus', 'description': 'Never Settle audiophile precision, ultra-fast Warp charging, and Dynaudio tuning.', 'is_featured': True},
        {'name': 'JBL', 'slug': 'jbl', 'description': 'Legendary Pro Sound, concert-grade bass, and iconic durable build quality.', 'is_featured': True},
        {'name': 'Sony', 'slug': 'sony', 'description': 'Industry-standard LDAC high-res audio, world-class active noise cancellation.', 'is_featured': True},
        {'name': 'Samsung', 'slug': 'samsung', 'description': 'Intelligent 360 audio, seamless ecosystem integration, and AKG studio acoustics.', 'is_featured': True},
    ]

    brand_map = {}
    for bdata in brands_data:
        brand, _ = Brand.objects.get_or_create(slug=bdata['slug'], defaults=bdata)
        brand_map[bdata['slug']] = brand

    # 4. Coupons
    coupons = [
        {'code': 'WELCOME10', 'discount_type': 'percentage', 'discount_value': 10, 'min_purchase': 999, 'max_discount': 300},
        {'code': 'AUDIO20', 'discount_type': 'percentage', 'discount_value': 20, 'min_purchase': 1999, 'max_discount': 600},
        {'code': 'BOOM100', 'discount_type': 'fixed', 'discount_value': 100, 'min_purchase': 499, 'max_discount': 100},
        {'code': 'PRO500', 'discount_type': 'fixed', 'discount_value': 500, 'min_purchase': 4999, 'max_discount': 500},
    ]
    for cp in coupons:
        Coupon.objects.get_or_create(code=cp['code'], defaults=cp)

    # 5. Realistic Demo Products (55+ items across 7 brands and 5 categories)
    # High-quality realistic image pools
    tws_imgs = [
        "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1572569511254-d8f925fe2cbf?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1606220588913-b3aacb4d2f46?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1631867675167-90a456a90863?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1600294037681-c80b4cb5b434?w=600&auto=format&fit=crop&q=80",
    ]
    neckband_imgs = [
        "https://images.unsplash.com/photo-1572536147248-ac59a8abfa4b?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1599669454699-248893623440?w=600&auto=format&fit=crop&q=80",
    ]
    headphone_imgs = [
        "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1583394838336-acd977736f90?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1484704849700-f032a568e944?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1524678606370-a47ad25cb82a?w=600&auto=format&fit=crop&q=80",
    ]
    speaker_imgs = [
        "https://images.unsplash.com/photo-1545454675-3531b543be5d?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1558089687-f282ffcbc126?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1589003077984-894e133dabab?w=600&auto=format&fit=crop&q=80",
    ]
    accessory_imgs = [
        "https://images.unsplash.com/photo-1583394838336-acd977736f90?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1541689592655-f5f52825a3b8?w=600&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1563245372-f21724e3856d?w=600&auto=format&fit=crop&q=80",
    ]

    catalog = [
        # boAt Products
        {
            'name': 'Airdopes 141 ANC True Wireless Earbuds',
            'brand': 'boat', 'cat': 'tws-earbuds', 'model': 'AD-141ANC', 'sku': 'BOAT-AD141-01',
            'price': 4490, 'discount': 66, 'stock': 45, 'rating': 4.3, 'reviews': 840,
            'desc': '[DEMO CATALOG ENTRY] The boAt Airdopes 141 ANC features 32dB active noise cancellation, ENx technology quad mics for crystal clear calls, and up to 42 hours of playback.',
            'featured': True, 'bestseller': True, 'trending': True, 'new': False,
            'specs': {'Bluetooth': 'v5.3', 'Playtime': '42 Hours', 'ANC': 'Up to 32dB', 'Driver': '10mm Dynamic', 'Water Resistance': 'IPX5', 'Latency': '50ms BEAST Mode'}
        },
        {
            'name': 'Nirvana Ion TWS Earbuds with Dual EQ',
            'brand': 'boat', 'cat': 'tws-earbuds', 'model': 'NIRVANA-ION', 'sku': 'BOAT-NIRV-02',
            'price': 7990, 'discount': 72, 'stock': 30, 'rating': 4.5, 'reviews': 512,
            'desc': '[DEMO CATALOG ENTRY] High-end audio engineering with crystal bionic sound powered by HiFi DSP, 120 hours mammoth total playback, and dual equalizer modes.',
            'featured': True, 'bestseller': False, 'trending': True, 'new': True,
            'specs': {'Bluetooth': 'v5.2', 'Playtime': '120 Hours (24H per charge)', 'Driver': '10mm Hi-Fi Dual EQ', 'Fast Charge': 'ASAP Charge 5 min = 60 min', 'Water Resistance': 'IPX4'}
        },
        {
            'name': 'Rockerz 255 Pro+ In-Ear Wireless Neckband',
            'brand': 'boat', 'cat': 'bluetooth-neckbands', 'model': 'RCKZ-255PP', 'sku': 'BOAT-RCK255-03',
            'price': 3990, 'discount': 62, 'stock': 85, 'rating': 4.4, 'reviews': 1420,
            'desc': '[DEMO CATALOG ENTRY] BoAt signature bass neckband equipped with Qualcomm cVc call noise cancellation, magnetic earbuds, ASAP charge, and up to 40 hours battery.',
            'featured': False, 'bestseller': True, 'trending': True, 'new': False,
            'specs': {'Bluetooth': 'v5.0', 'Driver': '10mm boAt Signature Bass', 'Playtime': '40 Hours', 'Fast Charge': '10 min = 10 Hours', 'Water Resistance': 'IPX7'}
        },
        {
            'name': 'Rockerz 330 ANC Neckband with Magnetic Power Off',
            'brand': 'boat', 'cat': 'bluetooth-neckbands', 'model': 'RCKZ-330ANC', 'sku': 'BOAT-RCK330-04',
            'price': 4990, 'discount': 60, 'stock': 25, 'rating': 4.2, 'reviews': 310,
            'desc': '[DEMO CATALOG ENTRY] Smart neckband with 25dB active noise cancellation, Crystal Bionic Sound tuned by Dirac Opteo, and rapid fast charging.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': True,
            'specs': {'Bluetooth': 'v5.2', 'ANC': '25dB Active Noise Cancellation', 'Playtime': '24 Hours', 'Water Resistance': 'IPX4', 'Driver': '13mm'}
        },
        {
            'name': 'Rockerz 550 Over-Ear Wireless Headphones',
            'brand': 'boat', 'cat': 'wireless-headphones', 'model': 'RCKZ-550', 'sku': 'BOAT-RCK550-05',
            'price': 4999, 'discount': 60, 'stock': 50, 'rating': 4.3, 'reviews': 960,
            'desc': '[DEMO CATALOG ENTRY] Ergonomically designed 50mm dynamic driver over-ear headphones providing immersive physical bass response and plush ear cushions.',
            'featured': True, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Driver': '50mm Dynamic', 'Bluetooth': 'v5.0 + AUX support', 'Playtime': '20 Hours', 'Battery': '500 mAh', 'Impedance': '32 Ohm'}
        },
        {
            'name': 'Stone 1200F 14W Portable Bluetooth Speaker',
            'brand': 'boat', 'cat': 'bluetooth-speakers', 'model': 'STONE-1200F', 'sku': 'BOAT-STN1200-06',
            'price': 6990, 'discount': 50, 'stock': 35, 'rating': 4.4, 'reviews': 640,
            'desc': '[DEMO CATALOG ENTRY] Outdoor rugged party speaker with 14W RMS stereo sound, 360 degree RGB LED lights, IPX7 waterproof rating, and TWS true wireless pairing.',
            'featured': True, 'bestseller': True, 'trending': True, 'new': False,
            'specs': {'Power Output': '14W RMS', 'Battery': '3600 mAh', 'Playtime': '9 Hours', 'RGB': 'Dynamic Modes', 'Water Resistance': 'IPX7 Waterproof'}
        },
        {
            'name': 'Deuce 300 2-in-1 Type-C Audio Braided Cable',
            'brand': 'boat', 'cat': 'audio-accessories', 'model': 'DEUCE-300', 'sku': 'BOAT-ACC-07',
            'price': 999, 'discount': 60, 'stock': 120, 'rating': 4.6, 'reviews': 240,
            'desc': '[DEMO CATALOG ENTRY] High tensile nylon braided audio cable with 24K gold plated 3.5mm connectors and aerospace aluminum housing.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Cable Length': '1.5 Meters', 'Material': 'Braided Nylon', 'Connector': 'Gold-Plated 3.5mm Aux', 'Compatibility': 'Universal 3.5mm'}
        },

        # Noise Products
        {
            'name': 'Buds VS102 Pro ANC Earbuds',
            'brand': 'noise', 'cat': 'tws-earbuds', 'model': 'VS-102PRO', 'sku': 'NOISE-VS102-08',
            'price': 3999, 'discount': 55, 'stock': 40, 'rating': 4.2, 'reviews': 480,
            'desc': '[DEMO CATALOG ENTRY] Equipped with 25dB ANC, Quad Mic Environmental Noise Cancellation, Instacharge fast power, and metallic dual-tone case finish.',
            'featured': False, 'bestseller': True, 'trending': True, 'new': False,
            'specs': {'Driver': '11mm', 'Bluetooth': 'v5.3', 'Playtime': '40 Hours', 'Latency': 'Low 45ms', 'Waterproof': 'IPX5'}
        },
        {
            'name': 'Buds Xero Premium Sound TWS',
            'brand': 'noise', 'cat': 'tws-earbuds', 'model': 'XERO-50', 'sku': 'NOISE-XERO-09',
            'price': 6999, 'discount': 43, 'stock': 22, 'rating': 4.5, 'reviews': 180,
            'desc': '[DEMO CATALOG ENTRY] Audiophile-grade acoustic architecture with adaptive hybrid ANC, High-Res audio transmission, and personalized hearing profiles.',
            'featured': True, 'bestseller': False, 'trending': True, 'new': True,
            'specs': {'ANC': '50dB Hybrid Active Noise Cancellation', 'Playtime': '50 Hours', 'Driver': '12.4mm PEEK+Titanium', 'Fast Charge': '10 min = 6 Hours'}
        },
        {
            'name': 'Tune Charge Magnetic Bluetooth Neckband',
            'brand': 'noise', 'cat': 'bluetooth-neckbands', 'model': 'TUNE-CHG', 'sku': 'NOISE-TNCHG-10',
            'price': 2999, 'discount': 50, 'stock': 60, 'rating': 4.1, 'reviews': 730,
            'desc': '[DEMO CATALOG ENTRY] Ultra-light silicone neckband with dedicated bass boost button, magnetic ear hooks, and 16 hours of continuous music enjoyment.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Driver': '10mm', 'Bluetooth': 'v5.0', 'Playtime': '16 Hours', 'Weight': '35 grams', 'Waterproof': 'IPX5'}
        },
        {
            'name': 'Two Wireless On-Ear Pure Audio Headphones',
            'brand': 'noise', 'cat': 'wireless-headphones', 'model': 'NOISE-TWO', 'sku': 'NOISE-TWO-11',
            'price': 3999, 'discount': 50, 'stock': 32, 'rating': 4.3, 'reviews': 390,
            'desc': '[DEMO CATALOG ENTRY] Minimalist design with 50 hours of battery life, dual pairing capability, low latency gaming mode, and featherlight earcups.',
            'featured': False, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Driver': '40mm', 'Playtime': '50 Hours', 'Bluetooth': 'v5.3', 'Charging': 'Type-C Fast Charge', 'Microphone': 'Built-in Clear Voice'}
        },
        {
            'name': 'Sound Master 30W High-Definition Wireless Speaker',
            'brand': 'noise', 'cat': 'bluetooth-speakers', 'model': 'SM-30W', 'sku': 'NOISE-SM30-12',
            'price': 5999, 'discount': 33, 'stock': 20, 'rating': 4.4, 'reviews': 210,
            'desc': '[DEMO CATALOG ENTRY] 360-degree omnidirectional sound projection with dual passive radiators, 30W total power, and 12-hour rechargeable battery.',
            'featured': False, 'bestseller': False, 'trending': True, 'new': True,
            'specs': {'Power': '30W Stereo', 'Battery': '4000 mAh', 'Playtime': '12 Hours', 'Connectivity': 'BT 5.3 + AUX + MicroSD', 'Protection': 'IPX6'}
        },
        {
            'name': 'Noise Precision Type-C to 3.5mm DAC Adapter',
            'brand': 'noise', 'cat': 'audio-accessories', 'model': 'DAC-PRO', 'sku': 'NOISE-DAC-13',
            'price': 1499, 'discount': 46, 'stock': 90, 'rating': 4.7, 'reviews': 165,
            'desc': '[DEMO CATALOG ENTRY] Lossless 32-bit/384kHz Hi-Res digital-to-analog audio converter chip for audiophile headphones and studio monitoring.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'DAC Chip': 'Realtek ALC5686', 'Sampling Rate': '32bit / 384kHz', 'SNR': '>120dB', 'Shell': 'CNC Aluminum Alloy'}
        },

        # realme Products
        {
            'name': 'Buds Air 6 Pro Hi-Res Dual Driver ANC',
            'brand': 'realme', 'cat': 'tws-earbuds', 'model': 'RMA-2308', 'sku': 'REALME-BA6P-14',
            'price': 7999, 'discount': 38, 'stock': 40, 'rating': 4.7, 'reviews': 920,
            'desc': '[DEMO CATALOG ENTRY] Flagship coaxial dual drivers (11mm bass + 6mm micro-planar tweeter) certified for Hi-Res Audio Wireless with LDAC and 50dB Smart ANC.',
            'featured': True, 'bestseller': True, 'trending': True, 'new': True,
            'specs': {'Audio Codec': 'LDAC / AAC / SBC', 'ANC': '50dB Smart Deep ANC', 'Drivers': '11mm Bass + 6mm Micro-Planar Tweeter', 'Playtime': '40 Hours', 'Latency': '55ms'}
        },
        {
            'name': 'Buds T300 with 30dB ANC & 360 Spatial Audio',
            'brand': 'realme', 'cat': 'tws-earbuds', 'model': 'RMA-2302', 'sku': 'REALME-BT300-15',
            'price': 3999, 'discount': 42, 'stock': 70, 'rating': 4.4, 'reviews': 1140,
            'desc': '[DEMO CATALOG ENTRY] Premium 12.4mm dynamic bass boost driver, 360 degree spatial audio effect, and 30dB active noise cancellation at an unbeatable value.',
            'featured': False, 'bestseller': True, 'trending': True, 'new': False,
            'specs': {'Driver': '12.4mm Dynamic Bass Boost', 'ANC': '30dB', 'Playtime': '40 Hours', 'Fast Charge': '10 min = 7 Hours', 'Water Resistance': 'IP55'}
        },
        {
            'name': 'Buds Wireless 3 Neckband with 30dB ANC',
            'brand': 'realme', 'cat': 'bluetooth-neckbands', 'model': 'RMA-2207', 'sku': 'REALME-BW3-16',
            'price': 2999, 'discount': 40, 'stock': 80, 'rating': 4.5, 'reviews': 1850,
            'desc': '[DEMO CATALOG ENTRY] India best-selling neckband with 13.6mm dynamic bass drivers, 30dB ANC, 360 spatial audio, and magnetic instant connect.',
            'featured': True, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Driver': '13.6mm Dynamic Bass Driver', 'ANC': '30dB Active Noise Cancellation', 'Playtime': '40 Hours', 'Fast Charge': '10 min = 25 Hours', 'Water Resistance': 'IP55'}
        },
        {
            'name': 'Pocket 3W Ultra-Portable Bluetooth Speaker',
            'brand': 'realme', 'cat': 'bluetooth-speakers', 'model': 'RMA-2010', 'sku': 'REALME-SPK-17',
            'price': 1499, 'discount': 33, 'stock': 55, 'rating': 4.1, 'reviews': 340,
            'desc': '[DEMO CATALOG ENTRY] Lightweight 113g pocket sound companion with Bass Boost+ algorithm, 6 hours battery life, and Type-C charging.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Weight': '113g', 'Power': '3W Dynamic', 'Battery': '600 mAh', 'Playtime': '6 Hours', 'Water Resistance': 'IPX5'}
        },
        {
            'name': 'Realme Studio Master Over-Ear Headphones',
            'brand': 'realme', 'cat': 'wireless-headphones', 'model': 'RMA-ST10', 'sku': 'REALME-ST10-18',
            'price': 5499, 'discount': 36, 'stock': 28, 'rating': 4.3, 'reviews': 290,
            'desc': '[DEMO CATALOG ENTRY] Premium over-ear headphones with custom balanced armature, memory foam ear cups, and multi-device connection.',
            'featured': False, 'bestseller': False, 'trending': True, 'new': True,
            'specs': {'Driver': '40mm Titanium Plated', 'Playtime': '45 Hours', 'Bluetooth': 'v5.3', 'ANC': 'Hybrid Noise Cancellation'}
        },

        # OnePlus Products
        {
            'name': 'OnePlus Buds Pro 3 Dual-Driver ANC TWS',
            'brand': 'oneplus', 'cat': 'tws-earbuds', 'model': 'E510A', 'sku': 'OP-BUDSPRO3-19',
            'price': 13999, 'discount': 15, 'stock': 35, 'rating': 4.8, 'reviews': 780,
            'desc': '[DEMO CATALOG ENTRY] Co-created with Dynaudio, featuring dual DACs per earbud, 50dB adaptive noise cancellation, and LHDC 5.0 1Mbps transmission.',
            'featured': True, 'bestseller': True, 'trending': True, 'new': True,
            'specs': {'Tuning': 'Dynaudio Acoustic Master', 'Drivers': '11mm Woofer + 6mm Tweeter', 'ANC': '50dB Adaptive Noise Cancellation', 'Playtime': '43 Hours', 'Audio Codec': 'LHDC 5.0 / AAC'}
        },
        {
            'name': 'OnePlus Nord Buds 3 Pro 49dB Hybrid ANC',
            'brand': 'oneplus', 'cat': 'tws-earbuds', 'model': 'E512A', 'sku': 'OP-NORDB3P-20',
            'price': 3999, 'discount': 25, 'stock': 65, 'rating': 4.6, 'reviews': 1320,
            'desc': '[DEMO CATALOG ENTRY] Titanium dynamic drivers with BassWave 2.0 enhancements, 49dB hybrid noise cancellation, and 44-hour battery playback.',
            'featured': True, 'bestseller': True, 'trending': True, 'new': False,
            'specs': {'Driver': '12.4mm Titanized Diaphragm', 'ANC': '49dB Hybrid ANC', 'Playtime': '44 Hours', 'Bluetooth': 'v5.4', 'Water Resistance': 'IP55'}
        },
        {
            'name': 'Bullets Wireless Z2 ANC Magnetic Neckband',
            'brand': 'oneplus', 'cat': 'bluetooth-neckbands', 'model': 'E305A', 'sku': 'OP-BWZ2ANC-21',
            'price': 2999, 'discount': 33, 'stock': 90, 'rating': 4.5, 'reviews': 2400,
            'desc': '[DEMO CATALOG ENTRY] 45dB hybrid ANC, anti-distortion audio technology, 12.4mm drivers, and incredible 10-minute charge for 20 hours playback.',
            'featured': False, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Driver': '12.4mm Bass Driver', 'ANC': '45dB Hybrid', 'Fast Charge': '10 min = 20 Hours', 'Playtime': '28 Hours with ANC', 'Water Resistance': 'IP55'}
        },
        {
            'name': 'OnePlus Buds 3 Immersive Audio TWS',
            'brand': 'oneplus', 'cat': 'tws-earbuds', 'model': 'E509A', 'sku': 'OP-BUDS3-22',
            'price': 6499, 'discount': 15, 'stock': 42, 'rating': 4.6, 'reviews': 890,
            'desc': '[DEMO CATALOG ENTRY] Dual dynamic drivers tuned for audiophile clarity, LHDC 5.0 certification, touch volume control, and metallic luster finish.',
            'featured': False, 'bestseller': False, 'trending': True, 'new': False,
            'specs': {'Driver': '10.4mm Woofer + 6mm Tweeter', 'ANC': '49dB Smart Adaptive', 'Playtime': '44 Hours', 'Water Resistance': 'IP55'}
        },
        {
            'name': 'OnePlus Warp Audio Type-C Braided Cable',
            'brand': 'oneplus', 'cat': 'audio-accessories', 'model': 'OP-CABLE-01', 'sku': 'OP-ACC-23',
            'price': 899, 'discount': 33, 'stock': 110, 'rating': 4.7, 'reviews': 310,
            'desc': '[DEMO CATALOG ENTRY] Signature OnePlus red tangle-free braided audio interconnect cable with reinforced strain relief and aluminum alloy heads.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Length': '1.2m', 'Shielding': 'Double Braided', 'Connectors': 'Type-C to 3.5mm Aux', 'Color': 'OnePlus Signature Red'}
        },

        # JBL Products
        {
            'name': 'JBL Live Pro 2 TWS True Adaptive Noise Cancelling',
            'brand': 'jbl', 'cat': 'tws-earbuds', 'model': 'LIVEPRO2TWS', 'sku': 'JBL-LIVEPRO2-24',
            'price': 16999, 'discount': 41, 'stock': 25, 'rating': 4.6, 'reviews': 540,
            'desc': '[DEMO CATALOG ENTRY] Legendary JBL Signature Sound with True Adaptive Noise Cancelling, 6 beamforming microphones, oval tubes for comfort, and 40H playback.',
            'featured': True, 'bestseller': False, 'trending': True, 'new': False,
            'specs': {'Driver': '11mm Dynamic', 'ANC': 'True Adaptive Noise Cancelling', 'Microphones': '6 Mics with VoiceAware', 'Playtime': '40 Hours', 'Wireless Charging': 'Qi Compatible'}
        },
        {
            'name': 'JBL Tune 770NC Wireless Over-Ear ANC Headphones',
            'brand': 'jbl', 'cat': 'wireless-headphones', 'model': 'TUNE770NC', 'sku': 'JBL-T770NC-25',
            'price': 9999, 'discount': 40, 'stock': 38, 'rating': 4.5, 'reviews': 1200,
            'desc': '[DEMO CATALOG ENTRY] Adaptive Noise Cancelling with Smart Ambient, pure bass sound, lightweight folding design, and up to 70 hours colossal battery life.',
            'featured': True, 'bestseller': True, 'trending': True, 'new': True,
            'specs': {'Driver': '40mm JBL Pure Bass', 'Battery Life': 'Up to 70 Hours (44H with ANC)', 'Bluetooth': 'v5.3 Multipoint', 'Fast Charge': '5 min = 3 Hours', 'Weight': '232g'}
        },
        {
            'name': 'JBL Tune 520BT Pure Bass On-Ear Headphones',
            'brand': 'jbl', 'cat': 'wireless-headphones', 'model': 'TUNE520BT', 'sku': 'JBL-T520BT-26',
            'price': 4999, 'discount': 30, 'stock': 60, 'rating': 4.4, 'reviews': 1650,
            'desc': '[DEMO CATALOG ENTRY] Famous JBL Pure Bass sound found in the most famous venues worldwide, Bluetooth 5.3 streaming, and up to 57 hours of pure pleasure.',
            'featured': False, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Driver': '33mm', 'Playtime': '57 Hours', 'Bluetooth': 'v5.3', 'Weight': '157g', 'App': 'JBL Headphones App Support'}
        },
        {
            'name': 'JBL Flip 6 Waterproof Portable Bluetooth Speaker',
            'brand': 'jbl', 'cat': 'bluetooth-speakers', 'model': 'FLIP6', 'sku': 'JBL-FLIP6-27',
            'price': 13999, 'discount': 29, 'stock': 40, 'rating': 4.8, 'reviews': 2100,
            'desc': '[DEMO CATALOG ENTRY] 2-way speaker system with racetrack-shaped woofer, separate tweeter, dual passive radiators, IP67 waterproof & dustproof, PartyBoost.',
            'featured': True, 'bestseller': True, 'trending': True, 'new': False,
            'specs': {'Power Output': '30W (20W Woofer + 10W Tweeter)', 'Protection': 'IP67 Waterproof & Dustproof', 'Playtime': '12 Hours', 'PartyBoost': 'Pair multiple speakers', 'Weight': '550g'}
        },
        {
            'name': 'JBL Go 4 Ultra-Compact Bluetooth Speaker',
            'brand': 'jbl', 'cat': 'bluetooth-speakers', 'model': 'JBLGO4', 'sku': 'JBL-GO4-28',
            'price': 4999, 'discount': 20, 'stock': 75, 'rating': 4.5, 'reviews': 950,
            'desc': '[DEMO CATALOG ENTRY] Pocket-sized punchy sound with redesigned integrated loop, IP67 waterproof construction, and Auracast multi-speaker pairing.',
            'featured': False, 'bestseller': True, 'trending': False, 'new': True,
            'specs': {'Power Output': '4.2W RMS', 'Protection': 'IP67', 'Playtime': '7 Hours + 2H Playtime Boost', 'Bluetooth': 'v5.3 with Auracast'}
        },
        {
            'name': 'JBL Charge 5 High-Output Speaker & Powerbank',
            'brand': 'jbl', 'cat': 'bluetooth-speakers', 'model': 'CHARGE5', 'sku': 'JBL-CHG5-29',
            'price': 19999, 'discount': 25, 'stock': 20, 'rating': 4.7, 'reviews': 870,
            'desc': '[DEMO CATALOG ENTRY] Massive JBL Original Pro Sound with long excursion driver, separate tweeter, 20 hours battery life, and built-in powerbank for phone charging.',
            'featured': False, 'bestseller': False, 'trending': True, 'new': False,
            'specs': {'Power Output': '40W RMS', 'Battery': '7500 mAh with USB Charge-Out', 'Playtime': '20 Hours', 'Water Resistance': 'IP67'}
        },
        {
            'name': 'JBL Endurance Run 2 Wireless Sports Neckband',
            'brand': 'jbl', 'cat': 'bluetooth-neckbands', 'model': 'RUN2WL', 'sku': 'JBL-RUN2-30',
            'price': 3499, 'discount': 37, 'stock': 50, 'rating': 4.3, 'reviews': 620,
            'desc': '[DEMO CATALOG ENTRY] FlipHook flexible two-way design allows in-ear or behind-the-ear wear, TwistLock and FlexSoft technologies guarantee no hurts or fallouts.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Driver': '8mm Dynamic', 'Playtime': '10 Hours', 'Water Resistance': 'IPX5 Sweatproof', 'Design': 'FlipHook Dual Wear'}
        },

        # Sony Products
        {
            'name': 'Sony WH-1000XM5 Wireless Industry-Leading ANC Headphones',
            'brand': 'sony', 'cat': 'wireless-headphones', 'model': 'WH1000XM5', 'sku': 'SONY-WHXM5-31',
            'price': 34990, 'discount': 17, 'stock': 18, 'rating': 4.9, 'reviews': 3200,
            'desc': '[DEMO CATALOG ENTRY] Industry-leading noise cancellation with two processors and 8 microphones, Auto NC Optimizer, specially engineered 30mm carbon fiber driver.',
            'featured': True, 'bestseller': True, 'trending': True, 'new': False,
            'specs': {'Processor': 'HD Noise Cancelling Processor QN1 + V1', 'Driver': '30mm Carbon Fiber', 'Battery Life': '30 Hours with ANC (40H without)', 'Audio Codec': 'LDAC / Hi-Res Audio Wireless', 'Weight': '250g'}
        },
        {
            'name': 'Sony WF-1000XM5 Truly Wireless Noise Canceling Earbuds',
            'brand': 'sony', 'cat': 'tws-earbuds', 'model': 'WF1000XM5', 'sku': 'SONY-WFXM5-32',
            'price': 29990, 'discount': 20, 'stock': 22, 'rating': 4.8, 'reviews': 1420,
            'desc': '[DEMO CATALOG ENTRY] The best noise cancelling earbuds in the market with Dynamic Driver X, dual feedback microphones, bone conduction sensors, and AI speech isolation.',
            'featured': True, 'bestseller': False, 'trending': True, 'new': True,
            'specs': {'Driver': '8.4mm Dynamic Driver X', 'Noise Cancellation': 'Dual Processor V2 & QN2e', 'Playtime': '24 Hours (8H + 16H case)', 'Water Resistance': 'IPX4', 'Codec': 'LDAC / LC3 / DSEE Extreme'}
        },
        {
            'name': 'Sony WH-CH720N Noise Cancelling Wireless Headphones',
            'brand': 'sony', 'cat': 'wireless-headphones', 'model': 'WHCH720N', 'sku': 'SONY-CH720N-33',
            'price': 14990, 'discount': 33, 'stock': 40, 'rating': 4.5, 'reviews': 880,
            'desc': '[DEMO CATALOG ENTRY] Sony Integrated Processor V1 delivers authentic sound and noise cancelling in a lightweight 192g chassis with 35 hours battery.',
            'featured': False, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Processor': 'Integrated Processor V1', 'Weight': '192 grams', 'Playtime': '35 Hours with ANC', 'Microphone': 'Beamforming Mics with Precise Voice'}
        },
        {
            'name': 'Sony SRS-XB100 Wireless Ultra-Portable Speaker',
            'brand': 'sony', 'cat': 'bluetooth-speakers', 'model': 'SRSXB100', 'sku': 'SONY-XB100-34',
            'price': 4990, 'discount': 20, 'stock': 55, 'rating': 4.5, 'reviews': 760,
            'desc': '[DEMO CATALOG ENTRY] Compact body that expands sound all around with Sound Diffusion Processor and passive radiator for deep, punchy EXTRA BASS.',
            'featured': False, 'bestseller': True, 'trending': True, 'new': False,
            'specs': {'Battery Life': '16 Hours', 'Protection': 'IP67 Waterproof & Dustproof', 'Processor': 'Sound Diffusion Processor', 'Weight': '274g'}
        },
        {
            'name': 'Sony SRS-XE300 X-Series Wireless Portable Speaker',
            'brand': 'sony', 'cat': 'bluetooth-speakers', 'model': 'SRSXE300', 'sku': 'SONY-XE300-35',
            'price': 24990, 'discount': 24, 'stock': 15, 'rating': 4.6, 'reviews': 340,
            'desc': '[DEMO CATALOG ENTRY] Line-Shape Diffuser inspired by concert audio systems distributes music evenly across a wide sound stage with dual passive radiators.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Speaker Type': 'X-Balanced Non-Circular Diaphragm', 'Battery': '24 Hours', 'Protection': 'IP67 & Shockproof', 'Fast Charge': '10 min = 70 min'}
        },
        {
            'name': 'Sony WI-C100 Wireless In-Ear Neckband',
            'brand': 'sony', 'cat': 'bluetooth-neckbands', 'model': 'WIC100', 'sku': 'SONY-WIC100-36',
            'price': 2790, 'discount': 39, 'stock': 65, 'rating': 4.3, 'reviews': 1100,
            'desc': '[DEMO CATALOG ENTRY] DSEE restores high frequency sounds lost in compression, 25 hours long battery life, splash-proof IPX4 design.',
            'featured': False, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Battery Life': '25 Hours', 'Audio Enhancement': 'DSEE Sound Restoration', 'Water Resistance': 'IPX4', 'Fast Charge': '10 min = 60 min'}
        },
        {
            'name': 'Sony Premium Aluminum Headphone Desktop Stand',
            'brand': 'sony', 'cat': 'audio-accessories', 'model': 'ACC-STAND', 'sku': 'SONY-STAND-37',
            'price': 3499, 'discount': 29, 'stock': 30, 'rating': 4.8, 'reviews': 190,
            'desc': '[DEMO CATALOG ENTRY] Heavy CNC milled aircraft-grade aluminum headphone stand with silicone contoured headband cradle and cable organizer.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Material': 'Anodized Aluminum Alloy', 'Base': 'Weighted Anti-Slip Silicone Pad', 'Height': '28cm', 'Weight': '420g'}
        },

        # Samsung Products
        {
            'name': 'Galaxy Buds3 Pro with Blade Lights & Real-time AI Interpreter',
            'brand': 'samsung', 'cat': 'tws-earbuds', 'model': 'SM-R630', 'sku': 'SAM-BUDS3PRO-38',
            'price': 19999, 'discount': 15, 'stock': 30, 'rating': 4.8, 'reviews': 820,
            'desc': '[DEMO CATALOG ENTRY] Groundbreaking blade design with iconic Blade Lights, planar tweeter and dynamic woofer dual amplifier, 24-bit 96kHz Seamless Codec.',
            'featured': True, 'bestseller': True, 'trending': True, 'new': True,
            'specs': {'Drivers': 'Dual Amp (10.5mm Dynamic + 6.1mm Planar)', 'Audio Codec': 'SSC HiFi (24-bit / 96kHz)', 'ANC': 'Adaptive Noise Control with Siren Detect', 'Playtime': '30 Hours'}
        },
        {
            'name': 'Galaxy Buds FE with Deep Bass & Ergonomic Wingtips',
            'brand': 'samsung', 'cat': 'tws-earbuds', 'model': 'SM-R400', 'sku': 'SAM-BUDSFE-39',
            'price': 9999, 'discount': 50, 'stock': 60, 'rating': 4.5, 'reviews': 1500,
            'desc': '[DEMO CATALOG ENTRY] Comfortable wingtip design that stays locked in your ear, powerful active noise cancellation, and seamless Auto Switch between Galaxy devices.',
            'featured': False, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Driver': '1-way Deep Bass Dynamic', 'ANC': 'Powerful Active Noise Cancellation', 'Playtime': '30 Hours total', 'Mics': '3 Microphones with Deep Neural Network'}
        },
        {
            'name': 'Galaxy Buds2 Pro 360 Audio with Head Tracking',
            'brand': 'samsung', 'cat': 'tws-earbuds', 'model': 'SM-R510', 'sku': 'SAM-BUDS2P-40',
            'price': 17999, 'discount': 44, 'stock': 35, 'rating': 4.7, 'reviews': 2100,
            'desc': '[DEMO CATALOG ENTRY] 24-bit Hi-Fi audio, studio-quality sound tuned by AKG, 3 high SNR microphones for wind rejection, and compact ergonomic aerodynamic fit.',
            'featured': False, 'bestseller': False, 'trending': True, 'new': False,
            'specs': {'Tuning': 'AKG Studio Acoustics', 'Sound': '24-bit Hi-Fi & 360 Audio Dolby Atmos', 'Water Resistance': 'IPX7', 'Playtime': '29 Hours'}
        },
        {
            'name': 'Samsung Sound Tower MX-ST40B 160W High Power Audio',
            'brand': 'samsung', 'cat': 'bluetooth-speakers', 'model': 'MXST40B', 'sku': 'SAM-TOWER-41',
            'price': 29990, 'discount': 33, 'stock': 12, 'rating': 4.6, 'reviews': 210,
            'desc': '[DEMO CATALOG ENTRY] Bi-directional 160W stereo sound system with built-in battery, LED party lights, Group Play connectivity, and splash resistant top panel.',
            'featured': True, 'bestseller': False, 'trending': True, 'new': False,
            'specs': {'Power Output': '160W Bi-directional', 'Battery Life': '12 Hours Built-in', 'LED Lights': 'Party, Ambient, Dance modes', 'Protection': 'IPX5 Splash Resistant'}
        },
        {
            'name': 'Samsung Level U2 Flexible Ergonomic Neckband',
            'brand': 'samsung', 'cat': 'bluetooth-neckbands', 'model': 'EO-B3300', 'sku': 'SAM-LEVELU2-42',
            'price': 2999, 'discount': 33, 'stock': 50, 'rating': 4.2, 'reviews': 940,
            'desc': '[DEMO CATALOG ENTRY] Snug ergonomic neckband with 12mm speaker units providing rich, balanced audio and 18 hours uninterrupted talk or playback.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Driver': '12mm Speaker Unit', 'Playtime': '18 Hours', 'Weight': '41.5g', 'Codec': 'Samsung Scalable Codec'}
        },
        {
            'name': 'Samsung AKG Studio Type-C Braided Earphones with Mic',
            'brand': 'samsung', 'cat': 'audio-accessories', 'model': 'EO-IC100', 'sku': 'SAM-AKGC-43',
            'price': 1999, 'discount': 50, 'stock': 100, 'rating': 4.5, 'reviews': 1800,
            'desc': '[DEMO CATALOG ENTRY] True Type-C 2-way dynamic (11mm & 8mm) wired studio earphones tuned by AKG with in-line microphone and fabric cable.',
            'featured': False, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Type': 'Type-C Digital Audio', 'Drivers': '2-way (11mm + 8mm)', 'DAC': 'Built-in 24bit/192kHz', 'Cable': 'Tangle-Free Fabric'}
        },

        # Additional 12+ variants to exceed 55 products with full category coverage
        {
            'name': 'boAt Airdopes Max True Wireless with 100H Playback',
            'brand': 'boat', 'cat': 'tws-earbuds', 'model': 'AD-MAX', 'sku': 'BOAT-ADMAX-44',
            'price': 4990, 'discount': 70, 'stock': 55, 'rating': 4.3, 'reviews': 490,
            'desc': '[DEMO CATALOG ENTRY] Unstoppable 100 hours playtime, dual 13mm audio drivers, quad ENx mics, and BEAST mode 50ms low latency for mobile gaming.',
            'featured': False, 'bestseller': False, 'trending': True, 'new': True,
            'specs': {'Driver': '13mm Drivers', 'Playtime': '100 Hours', 'Latency': '50ms Low Latency', 'Fast Charge': 'ASAP Charge'}
        },
        {
            'name': 'Noise Pure Pods Open-Ear OWS Wireless Earphones',
            'brand': 'noise', 'cat': 'tws-earbuds', 'model': 'PUREPODS', 'sku': 'NOISE-PPODS-45',
            'price': 7999, 'discount': 62, 'stock': 35, 'rating': 4.5, 'reviews': 310,
            'desc': '[DEMO CATALOG ENTRY] Open-ear air conduction audio delivering rich situational awareness, AirWave technology, 16mm drivers, and detachable neckband band.',
            'featured': True, 'bestseller': False, 'trending': True, 'new': True,
            'specs': {'Design': 'Open-Ear Air Conduction OWS', 'Driver': '16mm Neodymium', 'Playtime': '80 Hours', 'Weight': 'Ultra-light 8g per bud'}
        },
        {
            'name': 'boAt Stone 352 10W Wireless Bluetooth Speaker',
            'brand': 'boat', 'cat': 'bluetooth-speakers', 'model': 'STONE-352', 'sku': 'BOAT-STN352-46',
            'price': 3490, 'discount': 57, 'stock': 70, 'rating': 4.3, 'reviews': 1250,
            'desc': '[DEMO CATALOG ENTRY] Portable cylindrical design with 10W stereo sound, IPX7 waterproof rating, 12 hours playback, and multi-compatibility modes.',
            'featured': False, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Power Output': '10W RMS', 'Playtime': '12 Hours', 'Water Resistance': 'IPX7 Waterproof', 'Input': 'BT v5.0, TF Card, AUX'}
        },
        {
            'name': 'JBL PartyBox Club 120 Portable Party Speaker',
            'brand': 'jbl', 'cat': 'bluetooth-speakers', 'model': 'PARTYBOX120', 'sku': 'JBL-PB120-47',
            'price': 44999, 'discount': 11, 'stock': 8, 'rating': 4.9, 'reviews': 450,
            'desc': '[DEMO CATALOG ENTRY] 160W of high-energy JBL Pro Sound, dynamic starry light show, dual mic and guitar inputs, replaceable battery, and folding handle.',
            'featured': True, 'bestseller': False, 'trending': True, 'new': True,
            'specs': {'Power Output': '160W JBL Original Pro Sound', 'Battery Life': '12 Hours', 'Inputs': 'Dual Mic & Guitar', 'Lighting': 'Dynamic Synchronized Lightshow'}
        },
        {
            'name': 'Sony MDR-ZX110A Wired Lightweight On-Ear Headphones',
            'brand': 'sony', 'cat': 'wireless-headphones', 'model': 'MDRZX110A', 'sku': 'SONY-ZX110-48',
            'price': 1390, 'discount': 28, 'stock': 85, 'rating': 4.2, 'reviews': 3800,
            'desc': '[DEMO CATALOG ENTRY] 30mm dome drivers for balanced sound, high energy neodymium magnets, lightweight folding design for music on the move.',
            'featured': False, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Driver': '30mm Dynamic Dome', 'Frequency Response': '12Hz - 22,000Hz', 'Weight': '120g', 'Cord Length': '1.2m Y-type'}
        },
        {
            'name': 'OnePlus Gaming Trigger Audio Earphones Kit',
            'brand': 'oneplus', 'cat': 'audio-accessories', 'model': 'OP-KIT-01', 'sku': 'OP-ACC-49',
            'price': 1299, 'discount': 38, 'stock': 65, 'rating': 4.4, 'reviews': 230,
            'desc': '[DEMO CATALOG ENTRY] Tactile zinc alloy mobile gaming triggers with low impedance wired in-ear gaming monitor and magnetic storage case.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Material': 'Zinc Alloy + Omron Switches', 'Latency': 'Near-Zero Physical Trigger', 'Connector': 'L-shaped 3.5mm Jack'}
        },
        {
            'name': 'realme Cobble 5W Pure Bass Bluetooth Speaker',
            'brand': 'realme', 'cat': 'bluetooth-speakers', 'model': 'COBBLE5W', 'sku': 'REALME-COB5-50',
            'price': 2499, 'discount': 40, 'stock': 45, 'rating': 4.2, 'reviews': 510,
            'desc': '[DEMO CATALOG ENTRY] Cobble pebble inspired smooth design with extra passive bass radiator, luminous lanyard, 9 hours battery, and Game Mode.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Power': '5W Dynamic', 'Bass Radiator': 'Extra Bass Radiator', 'Playtime': '9 Hours', 'Water Resistance': 'IPX5'}
        },
        {
            'name': 'boAt Rockerz 450 Bluetooth On-Ear Headphone with Mic',
            'brand': 'boat', 'cat': 'wireless-headphones', 'model': 'RCKZ-450', 'sku': 'BOAT-RCK450-51',
            'price': 3990, 'discount': 62, 'stock': 70, 'rating': 4.3, 'reviews': 2800,
            'desc': '[DEMO CATALOG ENTRY] Matte finish 40mm drivers, comfortable padded ear cushions, integrated controls, and up to 15 hours playback.',
            'featured': False, 'bestseller': True, 'trending': False, 'new': False,
            'specs': {'Driver': '40mm', 'Playtime': '15 Hours', 'Bluetooth': 'v5.0', 'Weight': '168g', 'Microphone': 'Built-in'}
        },
        {
            'name': 'JBL Quantum 100 Gaming Over-Ear Headset',
            'brand': 'jbl', 'cat': 'wireless-headphones', 'model': 'QUANTUM100', 'sku': 'JBL-Q100-52',
            'price': 3999, 'discount': 45, 'stock': 45, 'rating': 4.4, 'reviews': 940,
            'desc': '[DEMO CATALOG ENTRY] Be at the center of the game with JBL QuantumSOUND Signature, detachable directional boom mic, and memory foam headband cushions.',
            'featured': False, 'bestseller': False, 'trending': True, 'new': False,
            'specs': {'Driver': '40mm Dynamic', 'Microphone': 'Detachable Voice Boom Mic', 'Platform': 'PC, Mac, Xbox, PS5, Switch', 'Weight': '220g'}
        },
        {
            'name': 'Noise Master Buds Elite Active ANC Earbuds',
            'brand': 'noise', 'cat': 'tws-earbuds', 'model': 'ELITE-ANC', 'sku': 'NOISE-ELITE-53',
            'price': 5999, 'discount': 50, 'stock': 40, 'rating': 4.3, 'reviews': 420,
            'desc': '[DEMO CATALOG ENTRY] Dual pairing, 35dB hybrid ANC, wireless charging support, and 50 hours aggregate battery life.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': True,
            'specs': {'ANC': '35dB Hybrid ANC', 'Playtime': '50 Hours', 'Driver': '10mm Dynamic', 'Wireless Charging': 'Supported'}
        },
        {
            'name': 'Sony WF-C700N Truly Wireless Noise Canceling Earbuds',
            'brand': 'sony', 'cat': 'tws-earbuds', 'model': 'WFC700N', 'sku': 'SONY-C700N-54',
            'price': 12990, 'discount': 38, 'stock': 32, 'rating': 4.6, 'reviews': 670,
            'desc': '[DEMO CATALOG ENTRY] Small, lightweight ergonomic design tailored to the human ear with Digital Noise Cancelling, DSEE sound processing, and IPX4 rating.',
            'featured': False, 'bestseller': False, 'trending': True, 'new': False,
            'specs': {'Driver': '5mm Precision Driver', 'Audio Tech': 'DSEE Sound Engine', 'Playtime': '15 Hours', 'Multipoint': 'Bluetooth Multipoint Connection'}
        },
        {
            'name': 'Samsung Wireless Charger Duo for Buds & Phone',
            'brand': 'samsung', 'cat': 'audio-accessories', 'model': 'EP-P5400', 'sku': 'SAM-DUO-55',
            'price': 4999, 'discount': 30, 'stock': 45, 'rating': 4.7, 'reviews': 520,
            'desc': '[DEMO CATALOG ENTRY] Simultaneously fast charge your Galaxy Buds and phone with dedicated dual wireless induction coils and cooling fan.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Output': '15W Fast Wireless', 'Compatibility': 'Qi Certified Buds & Smartphones', 'Design': 'Slim Dual Pad with LED Status Indicator'}
        },
        {
            'name': 'Universal Hard Shell Audio Travel Case',
            'brand': 'boat', 'cat': 'audio-accessories', 'model': 'CASE-UNIV', 'sku': 'BOAT-CASE-56',
            'price': 999, 'discount': 50, 'stock': 150, 'rating': 4.6, 'reviews': 380,
            'desc': '[DEMO CATALOG ENTRY] Shockproof water-resistant EVA protective storage pouch with internal mesh pocket for cables and accessories.',
            'featured': False, 'bestseller': False, 'trending': False, 'new': False,
            'specs': {'Material': 'High-density EVA Shell', 'Protection': 'Drop, Shock & Splash Proof', 'Zipper': 'Heavy Duty 360 Degree YKK'}
        }
    ]

    print(f"Populating {len(catalog)} audio products...")
    for idx, item in enumerate(catalog):
        brand = brand_map[item['brand']]
        cat = cat_map[item['cat']]
        
        orig_price = Decimal(str(item['price']))
        disc_pct = item['discount']

        prod, created = Product.objects.get_or_create(
            sku=item['sku'],
            defaults={
                'name': item['name'],
                'brand': brand,
                'category': cat,
                'model_number': item['model'],
                'description': item['desc'],
                'original_price': orig_price,
                'discount_percentage': disc_pct,
                'stock_quantity': item['stock'],
                'warranty': '1 Year Manufacturer Brand Warranty',
                'rating': Decimal(str(item['rating'])),
                'review_count': item['reviews'],
                'is_featured': item['featured'],
                'is_bestseller': item['bestseller'],
                'is_trending': item['trending'],
                'is_new_arrival': item['new'],
                'is_active': True
            }
        )

        # Inventory record
        Inventory.objects.get_or_create(
            product=prod,
            defaults={'stock_quantity': prod.stock_quantity, 'low_stock_threshold': 5}
        )

        # Product Images: pick 2-3 images
        if cat.slug == 'tws-earbuds':
            img_list = tws_imgs
        elif cat.slug == 'bluetooth-neckbands':
            img_list = neckband_imgs
        elif cat.slug == 'wireless-headphones':
            img_list = headphone_imgs
        elif cat.slug == 'bluetooth-speakers':
            img_list = speaker_imgs
        else:
            img_list = accessory_imgs

        # Primary image
        main_img = img_list[idx % len(img_list)]
        alt_img = img_list[(idx + 1) % len(img_list)]
        
        if not prod.images.exists():
            ProductImage.objects.create(product=prod, image_url=main_img, alt_text=f"{prod.name} Front", is_primary=True)
            ProductImage.objects.create(product=prod, image_url=alt_img, alt_text=f"{prod.name} Angled", is_primary=False)

        # Product Specifications
        if not prod.specifications.exists():
            for k, v in item['specs'].items():
                ProductSpecification.objects.create(product=prod, key=k, value=str(v))

    print(f"Total products in database: {Product.objects.count()}")

    # 6. Create Demo Orders for Customer to show in My Orders & Admin Dashboard
    if not Order.objects.exists():
        print("Creating demo orders...")
        p1 = Product.objects.get(sku='BOAT-AD141-01')
        p2 = Product.objects.get(sku='JBL-T770NC-25')
        p3 = Product.objects.get(sku='SONY-WHXM5-31')
        p4 = Product.objects.get(sku='OP-NORDB3P-20')

        # Order 1: Delivered
        o1 = Order.objects.create(
            user=demo_customer,
            subtotal=p1.discounted_price + p4.discounted_price,
            discount_amount=Decimal('300.00'),
            delivery_charge=Decimal('0.00'),
            grand_total=(p1.discounted_price + p4.discounted_price) - Decimal('300.00'),
            shipping_full_name='Alex Johnson',
            shipping_phone='+91 9123456780',
            shipping_street_address='Flat 402, Skyline Towers, MG Road',
            shipping_city='Bengaluru',
            shipping_state='Karnataka',
            shipping_postal_code='560001',
            payment_method='upi',
            payment_status='paid',
            status='delivered',
            coupon_code='WELCOME10'
        )
        OrderItem.objects.create(order=o1, product=p1, product_name=p1.name, product_image=p1.images.first().image_url, unit_price=p1.discounted_price, quantity=1, item_total=p1.discounted_price)
        OrderItem.objects.create(order=o1, product=p4, product_name=p4.name, product_image=p4.images.first().image_url, unit_price=p4.discounted_price, quantity=1, item_total=p4.discounted_price)
        Payment.objects.create(order=o1, method='upi', status='completed', transaction_id='TXN-UPI-9928172', amount=o1.grand_total, notes='Demo Google Pay simulation')

        # Order 2: Shipped
        o2 = Order.objects.create(
            user=demo_customer,
            subtotal=p2.discounted_price,
            discount_amount=Decimal('0.00'),
            delivery_charge=Decimal('0.00'),
            grand_total=p2.discounted_price,
            shipping_full_name='Alex Johnson',
            shipping_phone='+91 9123456780',
            shipping_street_address='Flat 402, Skyline Towers, MG Road',
            shipping_city='Bengaluru',
            shipping_state='Karnataka',
            shipping_postal_code='560001',
            payment_method='card',
            payment_status='paid',
            status='shipped'
        )
        OrderItem.objects.create(order=o2, product=p2, product_name=p2.name, product_image=p2.images.first().image_url, unit_price=p2.discounted_price, quantity=1, item_total=p2.discounted_price)
        Payment.objects.create(order=o2, method='card', status='completed', transaction_id='TXN-CARD-4412998', amount=o2.grand_total, notes='Demo Credit Card simulation')

        # Order 3: Processing for Rahul
        o3 = Order.objects.create(
            user=rahul_customer,
            subtotal=p3.discounted_price,
            discount_amount=Decimal('500.00'),
            delivery_charge=Decimal('0.00'),
            grand_total=p3.discounted_price - Decimal('500.00'),
            shipping_full_name='Rahul Sharma',
            shipping_phone='+91 9988776655',
            shipping_street_address='Plot 18, Cyber Enclave, Hitech City',
            shipping_city='Hyderabad',
            shipping_state='Telangana',
            shipping_postal_code='500081',
            payment_method='cod',
            payment_status='pending',
            status='processing',
            coupon_code='AUDIO20'
        )
        OrderItem.objects.create(order=o3, product=p3, product_name=p3.name, product_image=p3.images.first().image_url, unit_price=p3.discounted_price, quantity=1, item_total=p3.discounted_price)
        Payment.objects.create(order=o3, method='cod', status='pending', transaction_id='TXN-COD-1882771', amount=o3.grand_total, notes='Cash on Delivery demo')

    # 7. Create Demo Reviews
    if not Review.objects.exists():
        print("Creating demo reviews...")
        p_sony = Product.objects.get(sku='SONY-WHXM5-31')
        Review.objects.create(
            product=p_sony,
            user=demo_customer,
            rating=5,
            title='Unmatched Noise Cancellation and Sound Stage!',
            comment='These are genuinely extraordinary headphones. The sound clarity on LDAC with high-res audio files is breathtaking. The ANC cuts out airplane engine noise and office chatter effortlessly.'
        )
        p_boat = Product.objects.get(sku='BOAT-AD141-01')
        Review.objects.create(
            product=p_boat,
            user=rahul_customer,
            rating=5,
            title='Super punchy bass and long battery life',
            comment='Value for money beast! The bass is signature boAt style, calls are crystal clear via quad mics, and the case battery lasts for days.'
        )

    print("Seed completed successfully!")

if __name__ == '__main__':
    seed()
