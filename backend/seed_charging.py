import os
import django
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from products.models import Product, ProductImage
from categories.models import Category
from brands.models import Brand
from inventory.models import Inventory

def seed_charging_accessories():
    cat, _ = Category.objects.get_or_create(
        slug='charging-accessories',
        defaults={
            'name': 'Charging & Power Accessories',
            'description': 'High-speed GaN adapters, durable braided cables, wireless charging pads, and power banks.',
            'icon': 'Zap',
            'display_order': 6,
            'is_active': True
        }
    )

    oneplus = Brand.objects.get(slug='oneplus')
    samsung = Brand.objects.get(slug='samsung')
    boat = Brand.objects.get(slug='boat')
    realme = Brand.objects.get(slug='realme')
    noise = Brand.objects.get(slug='noise')

    products_data = [
        {
            'name': 'OnePlus SUPERVOOC 65W Power Adapter with Type-C Cable',
            'brand': oneplus,
            'category': cat,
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
            'image_url': 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?w=600&auto=format&fit=crop&q=80'
        },
        {
            'name': 'Samsung 45W Power Adapter Duo with 5A Braided Type-C Cable',
            'brand': samsung,
            'category': cat,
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
            'image_url': 'https://images.unsplash.com/photo-1622445268462-348574043161?w=600&auto=format&fit=crop&q=80'
        },
        {
            'name': 'boAt Deuce 300 3-in-1 Braided Fast Charging Cable (1.5m)',
            'brand': boat,
            'category': cat,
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
            'image_url': 'https://images.unsplash.com/photo-1585338107529-13afc5f02586?w=600&auto=format&fit=crop&q=80'
        },
        {
            'name': 'boAt EnergyShroom PB300 10000mAh Power Bank (22.5W Two-Way Fast Charge)',
            'brand': boat,
            'category': cat,
            'sku': 'BOAT-PB300-10K-BLK',
            'model_number': 'PB300-10K',
            'barcode': '8901234560114',
            'hsn_code': '85044090',
            'short_description': 'Pocket-sized aluminum 10,000mAh battery bank with 22.5W Quick Charge and Type-C Power Delivery.',
            'description': 'Charge smartphones from 0 to 50% in just 30 minutes. Sleek scratch-resistant aluminum casing, 12-layer smart IC circuit protection, dual USB-A outputs plus two-way Type-C fast recharge.',
            'purchase_price': Decimal('680.00'),
            'original_price': Decimal('1999.00'),
            'discounted_price': Decimal('1099.00'),
            'discount_value': Decimal('45.00'),
            'discount_percentage': 45,
            'color': 'Carbon Black',
            'weight': '220g',
            'dimensions': '14.0 x 6.8 x 1.6 cm',
            'warranty': '1 Year boAt Brand Warranty',
            'stock_quantity': 60,
            'is_trending': True,
            'image_url': 'https://images.unsplash.com/photo-1609592424360-6b3a270db92f?w=600&auto=format&fit=crop&q=80'
        },
        {
            'name': 'realme 65W GaN Dual-Port SuperDart Fast Charger',
            'brand': realme,
            'category': cat,
            'sku': 'RLM-65W-GAN-WHT',
            'model_number': 'VCA7JACH',
            'barcode': '8901234560115',
            'hsn_code': '85044090',
            'short_description': 'Next-gen Gallium Nitride 65W adapter with dual Type-C and USB-A concurrent fast charging.',
            'description': 'Third-generation Gallium Nitride (GaN) semiconductor delivers 65W max output in a body 35% smaller than traditional chargers. Multi-protocol support including Dart, VOOC, PD3.0, and QC4.0+.',
            'purchase_price': Decimal('1450.00'),
            'original_price': Decimal('2999.00'),
            'discounted_price': Decimal('2199.00'),
            'discount_value': Decimal('27.00'),
            'discount_percentage': 27,
            'color': 'Crystal White',
            'weight': '98g',
            'dimensions': '5.2 x 5.2 x 3.0 cm',
            'warranty': '1 Year realme India Warranty',
            'stock_quantity': 40,
            'is_new_arrival': True,
            'image_url': 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?w=600&auto=format&fit=crop&q=80'
        },
        {
            'name': 'Noise PowerBuds Qi Fast Wireless Charging Pad (15W Max)',
            'brand': noise,
            'category': cat,
            'sku': 'NOISE-QI-PAD-15W',
            'model_number': 'QI-PAD15',
            'barcode': '8901234560116',
            'hsn_code': '85044090',
            'short_description': 'Ultra-slim aluminum wireless induction pad with Foreign Object Detection and non-slip silicone.',
            'description': 'Drop and charge effortlessly. Supports 15W, 10W, 7.5W, and 5W fast wireless charging for Qi-compatible TWS earbuds and smartphones. Features breathing LED indicator and smart temperature throttling.',
            'purchase_price': Decimal('720.00'),
            'original_price': Decimal('1999.00'),
            'discounted_price': Decimal('1199.00'),
            'discount_value': Decimal('40.00'),
            'discount_percentage': 40,
            'color': 'Space Grey',
            'weight': '65g',
            'dimensions': '9.8 x 9.8 x 0.6 cm',
            'warranty': '1 Year Noise India Warranty',
            'stock_quantity': 50,
            'is_special_offer': True,
            'image_url': 'https://images.unsplash.com/photo-1586953208448-b95a79798f07?w=600&auto=format&fit=crop&q=80'
        }
    ]

    added = 0
    for p_data in products_data:
        img_url = p_data.pop('image_url')
        prod, created = Product.objects.get_or_create(
            sku=p_data['sku'],
            defaults=p_data
        )
        if created:
            added += 1
            ProductImage.objects.create(
                product=prod,
                image_url=img_url,
                is_primary=True,
                display_order=0
            )
            Inventory.objects.get_or_create(
                product=prod,
                defaults={'stock_quantity': prod.stock_quantity}
            )

    print(f"Seeded {added} new charging accessories. Total category products: {cat.products.count()}")

if __name__ == '__main__':
    seed_charging_accessories()
