import csv
import uuid
from decimal import Decimal
from django.conf import settings
from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone
from django.utils.html import escape
from django.http import HttpResponse
from rest_framework import status, permissions, generics
from rest_framework.views import APIView
from rest_framework.response import Response

from config.utils import parse_int, sanitize_csv_cell

from .models import Order, OrderItem, Shipment, ReturnRequest, OrderStatusHistory, BillingDocument, Refund
from .serializers import (
    OrderSerializer, ShipmentSerializer, ReturnRequestSerializer,
    OrderStatusHistorySerializer, BillingDocumentSerializer, RefundSerializer,
)
from products.models import Product, ProductVariant
from cart.models import Cart
from coupons.models import Coupon, CouponUsage, Promotion
from payments.models import Payment, PaymentTransaction
from inventory.models import Inventory, StockMovement
from dashboard.models import WebsiteSetting
from dashboard.notifications import dispatch_notification
from accounts.permissions import CanManageOrders, CanManageSupport
from accounts.audit import log_action


def is_online_gateway_configured(setting=None):
    setting = setting or WebsiteSetting.objects.first()
    env_rzp_id = getattr(settings, 'RAZORPAY_KEY_ID', '').strip()
    env_rzp_sec = getattr(settings, 'RAZORPAY_KEY_SECRET', '').strip()
    env_stripe = getattr(settings, 'STRIPE_SECRET_KEY', '').strip()

    db_rzp_live = bool(
        setting and setting.razorpay_enabled
        and setting.razorpay_key_id
        and setting.razorpay_key_secret
        and not setting.razorpay_key_id.startswith('rzp_test_techbazaar')
        and not setting.razorpay_key_secret.startswith('sec_test_techbazaar')
    )
    db_stripe_live = bool(
        setting and setting.stripe_enabled and setting.stripe_publishable_key and env_stripe
    )
    return bool((env_rzp_id and env_rzp_sec) or db_rzp_live or db_stripe_live)


def generate_order_billing_documents(order, user=None):
    setting = WebsiteSetting.objects.first()
    comp_snap = {
        'name': setting.site_name if setting else 'TechBazaar',
        'legal_name': setting.company_legal_name if setting else 'TechBazaar Retail Private Limited',
        'gstin': setting.gstin if setting else '29AABCT1337M1Z5',
        'pan': setting.pan_number if setting else 'AABCT1337M',
        'address': setting.business_address if setting else 'TechBazaar Towers, Koramangala 5th Block, Bengaluru, Karnataka 560095',
        'email': setting.contact_email if setting else 'support@techbazaar.in',
        'phone': setting.contact_phone if setting else '+91 80 4912 7000',
        'logo_url': '/logo.png',
    }

    cust_snap = {
        'name': order.shipping_full_name,
        'phone': order.shipping_phone,
        'shipping_address': f"{order.shipping_street_address}, {order.shipping_city}, {order.shipping_state} - {order.shipping_postal_code}",
        'billing_address': f"{order.billing_street_address or order.shipping_street_address}, {order.billing_city or order.shipping_city}, {order.billing_state or order.shipping_state} - {order.billing_postal_code or order.shipping_postal_code}",
        'state': order.shipping_state,
        'is_interstate': order.is_interstate,
    }

    items_snap = [
        {
            'id': it.id,
            'product_name': it.product_name,
            'sku': it.product_sku,
            'hsn_code': it.hsn_code,
            'quantity': it.quantity,
            'unit_price': float(it.unit_price),
            'tax_rate': float(it.tax_rate),
            'item_total': float(it.item_total),
            'taxable_value': round(float(it.item_total) / 1.18, 2),
            'gst_amount': round(float(it.item_total) - (float(it.item_total) / 1.18), 2),
        } for it in order.items.all()
    ]

    taxable_after_disc = max(Decimal('0.00'), order.subtotal - order.discount_amount)
    taxable_val = Decimal(str(round(float(taxable_after_disc) / 1.18, 2)))

    inv_num = order.invoice_number or f"INV-{order.order_number}"
    BillingDocument.objects.get_or_create(
        document_number=inv_num,
        defaults={
            'document_type': 'tax_invoice',
            'order': order,
            'user': user or order.user,
            'total_amount': order.grand_total,
            'taxable_amount': taxable_val,
            'tax_amount': order.gst_amount,
            'cgst_amount': order.cgst_amount,
            'sgst_amount': order.sgst_amount,
            'igst_amount': order.igst_amount,
            'company_snapshot': comp_snap,
            'customer_snapshot': cust_snap,
            'items_snapshot': items_snap,
            'notes': 'Statutory GST Tax Invoice',
        }
    )

    BillingDocument.objects.get_or_create(
        document_number=f"BS-{order.order_number}",
        defaults={
            'document_type': 'billing_slip',
            'order': order,
            'user': user or order.user,
            'total_amount': order.grand_total,
            'taxable_amount': taxable_val,
            'tax_amount': order.gst_amount,
            'company_snapshot': comp_snap,
            'customer_snapshot': cust_snap,
            'items_snapshot': items_snap,
            'notes': 'Retail Billing Slip & Payment Voucher',
        }
    )

    BillingDocument.objects.get_or_create(
        document_number=f"PS-{order.order_number}",
        defaults={
            'document_type': 'packing_slip',
            'order': order,
            'user': user or order.user,
            'total_amount': order.grand_total,
            'company_snapshot': comp_snap,
            'customer_snapshot': cust_snap,
            'items_snapshot': items_snap,
            'notes': 'Warehouse Logistics Dispatch Packing Slip',
        }
    )


def _restore_order_stock(order, performed_by, movement_type, notes):
    """Restore Product, matching ProductVariant, and Inventory stock atomically."""
    for it in order.items.select_related('product').all():
        if not it.product:
            continue
        product = Product.objects.select_for_update().get(pk=it.product_id)
        prev_stock = product.stock_quantity
        product.stock_quantity += it.quantity
        product.save(update_fields=['stock_quantity'])

        if it.variant_name or it.product_sku:
            variant = None
            if it.product_sku and it.product_sku != product.sku:
                variant = ProductVariant.objects.select_for_update().filter(
                    product=product, sku=it.product_sku
                ).first()
            if variant is None and it.variant_name:
                variant = ProductVariant.objects.select_for_update().filter(
                    product=product, name=it.variant_name
                ).first()
            if variant is not None:
                variant.stock_quantity += it.quantity
                variant.save(update_fields=['stock_quantity'])

        inv, _ = Inventory.objects.select_for_update().get_or_create(product=product)
        inv.stock_quantity = product.stock_quantity
        inv.save(update_fields=['stock_quantity'])

        StockMovement.objects.create(
            product=product,
            movement_type=movement_type,
            quantity=it.quantity,
            previous_stock=prev_stock,
            new_stock=product.stock_quantity,
            reference=order.order_number,
            performed_by=performed_by,
            notes=notes,
        )


class CheckoutSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        data = request.data
        site_setting = WebsiteSetting.objects.first()

        shipping_state = (data.get('state') or '').strip()
        shipping_method = (data.get('shipping_method') or 'standard').strip().lower()
        coupon_code = (data.get('coupon_code') or '').strip().upper()
        items_payload = data.get('items')

        checkout_items = []
        if items_payload and isinstance(items_payload, list) and len(items_payload) > 0:
            for item in items_payload:
                p_id = item.get('product_id') or item.get('id')
                v_id = item.get('variant_id')
                try:
                    qty = int(item.get('quantity', 1))
                except (TypeError, ValueError):
                    return Response({'error': 'Invalid quantity'}, status=status.HTTP_400_BAD_REQUEST)
                if qty <= 0:
                    return Response({'error': 'Quantity must be at least 1'}, status=status.HTTP_400_BAD_REQUEST)
                checkout_items.append((p_id, v_id, qty))
        else:
            cart = Cart.objects.filter(user=user).first()
            if not cart or not cart.items.exists():
                return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)
            for cart_item in cart.items.all():
                checkout_items.append((cart_item.product_id, cart_item.variant_id, cart_item.quantity))

        subtotal = Decimal('0.00')
        original_subtotal = Decimal('0.00')
        total_items = 0
        stock_issues = []
        products_for_coupon = []
        promo_locked_coupon = False
        locked_promo_name = ''

        for p_id, v_id, qty in checkout_items:
            try:
                product = Product.objects.get(pk=p_id, is_active=True)
            except Product.DoesNotExist:
                stock_issues.append(f'Product ID {p_id} is no longer available.')
                continue

            variant = None
            if v_id:
                try:
                    variant = ProductVariant.objects.get(pk=v_id, product=product, is_active=True)
                except ProductVariant.DoesNotExist:
                    stock_issues.append(f'Selected variant for {product.name} is unavailable.')
                    continue

            avail = variant.stock_quantity if variant else product.available_stock
            if avail < qty:
                stock_issues.append(f'Insufficient stock for {product.name}. Only {avail} left.')

            pricing = Promotion.get_effective_pricing(product)
            promo_info = pricing.get('active_promotion')
            if promo_info and not promo_info.get('allow_coupon_stack', False):
                promo_locked_coupon = True
                locked_promo_name = promo_info['name']

            mod = Decimal(str(variant.price_modifier)) if variant else Decimal('0.00')
            unit_price = max(Decimal('0.00'), Decimal(str(pricing['effective_price'])) + mod)
            orig_unit_price = max(Decimal('0.00'), Decimal(str(product.original_price)) + mod)
            subtotal += unit_price * qty
            original_subtotal += orig_unit_price * qty
            total_items += qty
            products_for_coupon.append(product)

        discount_amount = Decimal('0.00')
        coupon_valid = False
        coupon_message = ''
        coupon_error = ''

        if coupon_code:
            try:
                coupon = Coupon.objects.get(code__iexact=coupon_code)
                if promo_locked_coupon:
                    coupon_error = f"Coupon '{coupon_code}' cannot be stacked with active sale '{locked_promo_name}'."
                else:
                    valid, reason = coupon.is_valid_now(user=user, cart_items=products_for_coupon)
                    if not valid:
                        coupon_error = reason
                    elif subtotal < coupon.min_purchase:
                        coupon_error = f'Minimum order of ₹{coupon.min_purchase} required for coupon {coupon.code}'
                    else:
                        calc_disc = coupon.calculate_discount(float(subtotal))
                        discount_amount = Decimal(str(round(calc_disc, 2)))
                        coupon_valid = True
                        coupon_message = f'Coupon {coupon.code} applied! Saved ₹{discount_amount}'
            except Coupon.DoesNotExist:
                coupon_error = 'Invalid coupon code'

        free_threshold = Decimal(str(site_setting.free_shipping_threshold)) if site_setting else Decimal('499.00')
        standard_rate = Decimal(str(site_setting.standard_shipping_rate)) if site_setting else Decimal('49.00')
        if shipping_method == 'express':
            delivery_charge = Decimal('99.00')
        else:
            delivery_charge = Decimal('0.00') if subtotal >= free_threshold else standard_rate

        store_state = (site_setting.store_state if site_setting else 'Karnataka').strip().lower()
        cust_state = shipping_state.lower()
        is_interstate = bool(cust_state) and (cust_state != store_state)

        taxable_after_disc = max(Decimal('0.00'), subtotal - discount_amount)
        gst_amount = round((taxable_after_disc * Decimal('0.18')) / Decimal('1.18'), 2)
        if is_interstate:
            igst_amount = gst_amount
            cgst_amount = Decimal('0.00')
            sgst_amount = Decimal('0.00')
        else:
            cgst_amount = round(gst_amount / Decimal('2.00'), 2)
            sgst_amount = gst_amount - cgst_amount
            igst_amount = Decimal('0.00')

        grand_total = max(Decimal('0.00'), subtotal - discount_amount + delivery_charge)

        return Response({
            'stock_valid': len(stock_issues) == 0 and total_items > 0,
            'stock_issues': stock_issues,
            'total_items': total_items,
            'original_subtotal': float(original_subtotal),
            'subtotal': float(subtotal),
            'discount_amount': float(discount_amount),
            'coupon_code': coupon_code if coupon_valid else '',
            'coupon_valid': coupon_valid,
            'coupon_message': coupon_message,
            'coupon_error': coupon_error,
            'shipping_method': shipping_method,
            'delivery_charge': float(delivery_charge),
            'free_shipping_threshold': float(free_threshold),
            'is_interstate': is_interstate,
            'taxable_amount': round(float(taxable_after_disc) / 1.18, 2),
            'gst_amount': float(gst_amount),
            'cgst_amount': float(cgst_amount),
            'sgst_amount': float(sgst_amount),
            'igst_amount': float(igst_amount),
            'grand_total': float(grand_total),
        })


class CheckoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        user = request.user
        data = request.data
        site_setting = WebsiteSetting.objects.first()

        shipping_full_name = data.get('full_name') or f"{user.first_name} {user.last_name}".strip() or user.username
        shipping_phone = data.get('phone', '').strip()
        shipping_street_address = data.get('street_address', '').strip()
        shipping_city = data.get('city', '').strip()
        shipping_state = data.get('state', '').strip()
        shipping_postal_code = data.get('postal_code', '').strip()
        shipping_method = data.get('shipping_method', 'standard').strip().lower()
        payment_method = data.get('payment_method', 'cod').strip().lower()
        coupon_code = data.get('coupon_code', '').strip().upper()

        allowed_methods = {'cod', 'credit_card', 'debit_card', 'card', 'upi', 'netbanking', 'razorpay', 'stripe'}
        if payment_method not in allowed_methods:
            return Response({'error': 'Invalid payment method selected.'}, status=status.HTTP_400_BAD_REQUEST)

        if payment_method == 'cod' and site_setting and not site_setting.cod_enabled:
            return Response({'error': 'Cash on Delivery (COD) is currently disabled by the store administrator.'}, status=status.HTTP_400_BAD_REQUEST)

        if not shipping_street_address or not shipping_city or not shipping_postal_code:
            return Response({'error': 'Complete shipping address (street, city, PIN code) is required'}, status=status.HTTP_400_BAD_REQUEST)

        items_payload = data.get('items')
        checkout_items = []
        locked_cart = None

        if items_payload and isinstance(items_payload, list) and len(items_payload) > 0:
            for item in items_payload:
                p_id = item.get('product_id') or item.get('id')
                v_id = item.get('variant_id')
                try:
                    qty = parse_int(item.get('quantity', 1), 'quantity', min_val=1)
                except ValueError as exc:
                    return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
                checkout_items.append((p_id, v_id, qty))
        else:
            locked_cart = Cart.objects.select_for_update().filter(user=user).first()
            if not locked_cart or not locked_cart.items.exists():
                return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)
            for cart_item in locked_cart.items.all():
                checkout_items.append((cart_item.product_id, cart_item.variant_id, cart_item.quantity))

        if not checkout_items:
            return Response({'error': 'No items to checkout'}, status=status.HTTP_400_BAD_REQUEST)

        # Aggregate duplicate (product_id, variant_id) entries before locking/validating stock
        aggregated = {}
        for p_id, v_id, qty in checkout_items:
            key = (p_id, v_id)
            aggregated[key] = aggregated.get(key, 0) + qty

        subtotal = Decimal('0.00')
        order_items_to_create = []
        promo_locked_coupon = False
        locked_promo_name = ''
        products_for_coupon = []
        low_stock_alerts = []
        stock_updates = []

        # Pass 1: Lock and validate ALL products, variants, and stock BEFORE mutating any rows
        for (p_id, v_id), qty in aggregated.items():
            try:
                product = Product.objects.select_for_update().get(pk=p_id, is_active=True)
            except Product.DoesNotExist:
                transaction.set_rollback(True)
                return Response({'error': f'Product ID {p_id} not found or inactive'}, status=status.HTTP_400_BAD_REQUEST)

            variant = None
            if v_id:
                try:
                    variant = ProductVariant.objects.select_for_update().get(pk=v_id, product=product, is_active=True)
                except ProductVariant.DoesNotExist:
                    transaction.set_rollback(True)
                    return Response({'error': f'Selected variant for {product.name} is unavailable'}, status=status.HTTP_400_BAD_REQUEST)

            avail = variant.stock_quantity if variant else product.available_stock
            if avail < qty or product.stock_quantity < qty:
                transaction.set_rollback(True)
                return Response({'error': f'Insufficient stock for {product.name}. Only {min(avail, product.stock_quantity)} left.'}, status=status.HTTP_400_BAD_REQUEST)

            pricing = Promotion.get_effective_pricing(product)
            promo_info = pricing.get('active_promotion')
            if promo_info and not promo_info.get('allow_coupon_stack', False):
                promo_locked_coupon = True
                locked_promo_name = promo_info['name']

            mod = Decimal(str(variant.price_modifier)) if variant else Decimal('0.00')
            unit_price = max(Decimal('0.00'), Decimal(str(pricing['effective_price'])) + mod)
            orig_unit_price = max(Decimal('0.00'), Decimal(str(product.original_price)) + mod)
            unit_disc = max(Decimal('0.00'), orig_unit_price - unit_price)
            item_total = unit_price * qty
            item_tax = round((item_total * Decimal(str(product.gst_rate or 18))) / (Decimal('100') + Decimal(str(product.gst_rate or 18))), 2)
            subtotal += item_total
            products_for_coupon.append(product)

            imgs = list(product.images.all())
            primary_img = next((im for im in imgs if im.is_primary), imgs[0] if imgs else None)
            img_url = primary_img.effective_url if primary_img else ''

            order_items_to_create.append({
                'product': product,
                'name': product.name,
                'sku': variant.sku if variant else product.sku,
                'variant_name': variant.name if variant else '',
                'image': img_url,
                'original_unit_price': orig_unit_price,
                'unit_price': unit_price,
                'discount_amount': unit_disc * qty,
                'tax_amount': item_tax,
                'quantity': qty,
                'total': item_total,
            })
            stock_updates.append((product, variant, qty))

        # Validate coupon BEFORE mutating any stock
        discount_amount = Decimal('0.00')
        applied_coupon = None
        if coupon_code:
            try:
                coupon = Coupon.objects.select_for_update().get(code__iexact=coupon_code)
            except Coupon.DoesNotExist:
                transaction.set_rollback(True)
                return Response({'error': 'Invalid coupon code'}, status=status.HTTP_400_BAD_REQUEST)

            if promo_locked_coupon:
                transaction.set_rollback(True)
                return Response({
                    'error': f"Coupon '{coupon_code}' cannot be stacked with active sale '{locked_promo_name}'."
                }, status=status.HTTP_400_BAD_REQUEST)

            valid, reason = coupon.is_valid_now(user=user, cart_items=products_for_coupon)
            if not valid:
                transaction.set_rollback(True)
                return Response({'error': reason}, status=status.HTTP_400_BAD_REQUEST)
            if subtotal < coupon.min_purchase:
                transaction.set_rollback(True)
                return Response({'error': f'Minimum order of ₹{coupon.min_purchase} required for coupon {coupon.code}'}, status=status.HTTP_400_BAD_REQUEST)

            calc_disc = coupon.calculate_discount(float(subtotal))
            discount_amount = Decimal(str(round(calc_disc, 2)))
            applied_coupon = coupon

        free_threshold = Decimal(str(site_setting.free_shipping_threshold)) if site_setting else Decimal('499.00')
        standard_rate = Decimal(str(site_setting.standard_shipping_rate)) if site_setting else Decimal('49.00')
        if shipping_method == 'express':
            delivery_charge = Decimal('99.00')
        else:
            delivery_charge = Decimal('0.00') if subtotal >= free_threshold else standard_rate

        store_state = (site_setting.store_state if site_setting else 'Karnataka').strip().lower()
        cust_state = (shipping_state or '').strip().lower()
        is_interstate = bool(cust_state) and (cust_state != store_state)

        taxable_after_disc = max(Decimal('0.00'), subtotal - discount_amount)
        gst_amount = round((taxable_after_disc * Decimal('0.18')) / Decimal('1.18'), 2)
        if is_interstate:
            igst_amount = gst_amount
            cgst_amount = Decimal('0.00')
            sgst_amount = Decimal('0.00')
        else:
            cgst_amount = round(gst_amount / Decimal('2.00'), 2)
            sgst_amount = gst_amount - cgst_amount
            igst_amount = Decimal('0.00')

        grand_total = max(Decimal('0.00'), subtotal - discount_amount + delivery_charge)

        # Strict Payment Restriction (Section 6): NEVER fake online payment success when gateway is not configured
        gateway_configured = is_online_gateway_configured(site_setting)
        if payment_method == 'cod':
            order_status = 'confirmed'
            payment_status = 'pending'
            payment_record_status = 'pending'
            gateway_name = 'none'
            payment_note = 'Cash on Delivery selected — collect upon delivery'
        else:
            # Online payment methods remain pending until real gateway confirmation
            order_status = 'pending'
            payment_status = 'pending'
            payment_record_status = 'pending'
            gateway_name = 'razorpay' if gateway_configured else 'none'
            payment_note = (
                'Awaiting online payment gateway confirmation'
                if gateway_configured
                else 'Online payment gateway not yet configured — payment pending'
            )

        inv_num = f"TB-INV-{timezone.now().strftime('%y%m')}-{uuid.uuid4().hex[:6].upper()}"

        order = Order.objects.create(
            user=user,
            subtotal=subtotal,
            discount_amount=discount_amount,
            delivery_charge=delivery_charge,
            gst_amount=gst_amount,
            cgst_amount=cgst_amount,
            sgst_amount=sgst_amount,
            igst_amount=igst_amount,
            is_interstate=is_interstate,
            invoice_number=inv_num,
            grand_total=grand_total,
            shipping_full_name=shipping_full_name,
            shipping_phone=shipping_phone,
            shipping_street_address=shipping_street_address,
            shipping_city=shipping_city,
            shipping_state=shipping_state,
            shipping_postal_code=shipping_postal_code,
            shipping_method=shipping_method,
            billing_full_name=data.get('billing_full_name') or shipping_full_name,
            billing_street_address=data.get('billing_street_address') or shipping_street_address,
            billing_city=data.get('billing_city') or shipping_city,
            billing_state=data.get('billing_state') or shipping_state,
            billing_postal_code=data.get('billing_postal_code') or shipping_postal_code,
            payment_method=payment_method,
            payment_status=payment_status,
            coupon_code=coupon_code,
            status=order_status,
        )

        for prod, variant, qty in stock_updates:
            prev_stock = prod.stock_quantity
            prod.stock_quantity = max(0, prod.stock_quantity - qty)
            prod.save(update_fields=['stock_quantity'])

            if variant:
                variant.stock_quantity = max(0, variant.stock_quantity - qty)
                variant.save(update_fields=['stock_quantity'])

            inv, _ = Inventory.objects.get_or_create(product=prod)
            inv.stock_quantity = prod.stock_quantity
            inv.save(update_fields=['stock_quantity'])

            StockMovement.objects.create(
                product=prod,
                movement_type='order_fulfilled',
                quantity=-qty,
                previous_stock=prev_stock,
                new_stock=prod.stock_quantity,
                reference=order.order_number,
                performed_by=user,
                notes='Automated stock deduction on customer order checkout',
            )

            if prod.stock_quantity == 0:
                low_stock_alerts.append((prod, 'out_of_stock'))
            elif prod.stock_quantity <= prod.min_stock_alert:
                low_stock_alerts.append((prod, 'low_stock'))

        for item_data in order_items_to_create:
            prod = item_data['product']
            OrderItem.objects.create(
                order=order,
                product=prod,
                product_name=item_data['name'],
                product_sku=item_data['sku'],
                variant_name=item_data['variant_name'],
                product_image=item_data['image'],
                original_unit_price=item_data['original_unit_price'],
                unit_price=item_data['unit_price'],
                discount_amount=item_data['discount_amount'],
                hsn_code=getattr(prod, 'hsn_code', '8518') or '8518',
                tax_rate=Decimal(str(prod.gst_rate or 18.00)),
                tax_amount=item_data['tax_amount'],
                quantity=item_data['quantity'],
                item_total=item_data['total'],
            )

        if applied_coupon:
            applied_coupon.used_count += 1
            applied_coupon.save(update_fields=['used_count'])
            CouponUsage.objects.create(coupon=applied_coupon, user=user, order=order)

        courier = 'BlueDart Express' if shipping_method == 'express' else (site_setting.shipping_partner_name if site_setting else 'Delhivery Logistics')
        eta_days = 2 if shipping_method == 'express' else 4
        Shipment.objects.create(
            order=order,
            courier_name=courier,
            tracking_number=f"TB-{uuid.uuid4().hex[:10].upper()}",
            status='pending',
            estimated_delivery=timezone.now() + timezone.timedelta(days=eta_days),
        )

        txn_ref = f"PAYINIT-{uuid.uuid4().hex[:10].upper()}"
        payment = Payment.objects.create(
            order=order,
            method=payment_method,
            gateway_name=gateway_name,
            status=payment_record_status,
            transaction_id=txn_ref if payment_method == 'cod' else '',
            amount=grand_total,
            notes=payment_note,
        )
        PaymentTransaction.objects.create(
            payment=payment,
            gateway=gateway_name,
            transaction_type='checkout_init',
            status=payment_record_status,
            reference_id=txn_ref,
            amount=grand_total,
            notes=payment_note,
        )

        cart = locked_cart or Cart.objects.filter(user=user).first()
        if cart:
            cart.items.all().delete()

        OrderStatusHistory.objects.create(
            order=order,
            from_status='new',
            to_status=order_status,
            notes=f"Order placed ({payment_method.upper()}). {payment_note}",
            created_by=user,
        )
        generate_order_billing_documents(order, user)

        # Notifications
        dispatch_notification(
            recipient=user,
            audience='customer',
            notification_type='order_confirmed',
            title=f"Order {order.order_number} Placed",
            message=f"Your order {order.order_number} for ₹{grand_total} has been received ({order_status}, payment: {payment_status}).",
            related_url='/orders',
        )
        dispatch_notification(
            recipient=None,
            audience='admin',
            notification_type='new_order',
            title=f"New Order {order.order_number}",
            message=f"{shipping_full_name} placed order {order.order_number} worth ₹{grand_total} via {payment_method.upper()}.",
            related_url='/admin',
            send_email=False,
        )
        for prod, alert_kind in low_stock_alerts:
            dispatch_notification(
                recipient=None,
                audience='admin',
                notification_type=alert_kind,
                title=f"{'Out of Stock' if alert_kind == 'out_of_stock' else 'Low Stock Alert'}: {prod.name}",
                message=f"SKU {prod.sku} now has {prod.stock_quantity} units remaining.",
                related_url='/admin',
                send_email=False,
            )

        log_action(user, 'CHECKOUT', 'Orders', order.id, order.order_number, f"Order placed for ₹{grand_total} ({payment_method}, {payment_status})", request)

        serializer = OrderSerializer(order)
        return Response({
            'message': 'Order placed successfully!',
            'gateway_configured': gateway_configured,
            'order': serializer.data,
        }, status=status.HTTP_201_CREATED)


class UserOrderListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        orders = Order.objects.filter(user=request.user).prefetch_related(
            'items', 'shipment', 'return_requests', 'refunds', 'status_history'
        ).order_by('-created_at')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)


class UserOrderDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, order_number):
        try:
            if request.user.is_staff:
                order = Order.objects.get(order_number=order_number)
            else:
                order = Order.objects.get(order_number=order_number, user=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = OrderSerializer(order)
        return Response(serializer.data)


class AdminOrderListView(APIView):
    permission_classes = [CanManageOrders]

    def get(self, request):
        orders = Order.objects.select_related('user', 'shipment').prefetch_related(
            'items', 'items__product', 'items__product__category', 'items__product__brand',
            'return_requests', 'refunds', 'status_history'
        ).all().order_by('-created_at')

        order_status = request.query_params.get('status')
        if order_status:
            orders = orders.filter(status=order_status)

        payment_status = request.query_params.get('payment_status')
        if payment_status:
            orders = orders.filter(payment_status=payment_status)

        payment_method = request.query_params.get('payment_method')
        if payment_method:
            orders = orders.filter(payment_method=payment_method)

        delivery_status = request.query_params.get('delivery_status')
        if delivery_status:
            orders = orders.filter(shipment__status=delivery_status)

        order_id = request.query_params.get('order_id') or request.query_params.get('order_number')
        if order_id:
            orders = orders.filter(order_number__icontains=order_id.strip())

        customer = request.query_params.get('customer')
        if customer:
            c = customer.strip()
            orders = orders.filter(
                Q(user__username__icontains=c) |
                Q(user__email__icontains=c) |
                Q(shipping_full_name__icontains=c) |
                Q(shipping_phone__icontains=c)
            )

        product_q = request.query_params.get('product')
        if product_q:
            if product_q.isdigit():
                orders = orders.filter(items__product_id=int(product_q))
            else:
                orders = orders.filter(items__product_name__icontains=product_q.strip())

        sku_q = request.query_params.get('sku')
        if sku_q:
            s = sku_q.strip()
            orders = orders.filter(Q(items__product_sku__icontains=s) | Q(items__product__sku__icontains=s))

        category_q = request.query_params.get('category')
        if category_q:
            if category_q.isdigit():
                orders = orders.filter(items__product__category_id=int(category_q))
            else:
                orders = orders.filter(Q(items__product__category__slug=category_q) | Q(items__product__category__name__icontains=category_q))

        brand_q = request.query_params.get('brand')
        if brand_q:
            if brand_q.isdigit():
                orders = orders.filter(items__product__brand_id=int(brand_q))
            else:
                orders = orders.filter(Q(items__product__brand__slug=brand_q) | Q(items__product__brand__name__icontains=brand_q))

        start_date = request.query_params.get('start_date')
        if start_date:
            orders = orders.filter(created_at__date__gte=start_date)

        end_date = request.query_params.get('end_date')
        if end_date:
            orders = orders.filter(created_at__date__lte=end_date)

        orders = orders.distinct()

        if request.query_params.get('export') == 'csv':
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="techbazaar_filtered_orders.csv"'
            writer = csv.writer(response)
            writer.writerow(['Order ID', 'Date', 'Customer', 'Phone', 'Items', 'Payment Method', 'Payment Status', 'Order Status', 'Delivery Status', 'Grand Total'])
            for o in orders:
                items_str = '; '.join([f"{it.quantity}x {it.product_name}" for it in o.items.all()])
                writer.writerow([
                    sanitize_csv_cell(o.order_number),
                    o.created_at.strftime('%Y-%m-%d %H:%M'),
                    sanitize_csv_cell(o.shipping_full_name),
                    sanitize_csv_cell(o.shipping_phone),
                    sanitize_csv_cell(items_str),
                    sanitize_csv_cell(o.payment_method),
                    sanitize_csv_cell(o.payment_status),
                    sanitize_csv_cell(o.status),
                    sanitize_csv_cell(o.shipment.status if hasattr(o, 'shipment') else 'pending'),
                    o.grand_total,
                ])
            return response

        serializer = OrderSerializer(orders, many=True)

        if request.query_params.get('with_summary') in ['1', 'true']:
            # Compute product-wise / filtered summary
            item_qs = OrderItem.objects.filter(order__in=orders)
            if product_q:
                if product_q.isdigit():
                    item_qs = item_qs.filter(product_id=int(product_q))
                else:
                    item_qs = item_qs.filter(product_name__icontains=product_q.strip())
            if sku_q:
                item_qs = item_qs.filter(Q(product_sku__icontains=sku_q.strip()) | Q(product__sku__icontains=sku_q.strip()))
            if category_q:
                if category_q.isdigit():
                    item_qs = item_qs.filter(product__category_id=int(category_q))
                else:
                    item_qs = item_qs.filter(Q(product__category__slug=category_q) | Q(product__category__name__icontains=category_q))
            if brand_q:
                if brand_q.isdigit():
                    item_qs = item_qs.filter(product__brand_id=int(brand_q))
                else:
                    item_qs = item_qs.filter(Q(product__brand__slug=brand_q) | Q(product__brand__name__icontains=brand_q))

            units_sold = item_qs.exclude(order__status='cancelled').aggregate(u=Sum('quantity'))['u'] or 0
            item_rev = item_qs.exclude(order__status='cancelled').aggregate(r=Sum('item_total'))['r'] or 0

            summary = {
                'total_orders': orders.count(),
                'total_units_sold': int(units_sold),
                'total_revenue': float(item_rev),
                'pending_orders': orders.filter(status='pending').count(),
                'confirmed_orders': orders.filter(status='confirmed').count(),
                'delivered_orders': orders.filter(status='delivered').count(),
                'cancelled_orders': orders.filter(status='cancelled').count(),
            }
            return Response({'orders': serializer.data, 'summary': summary})

        return Response(serializer.data)


class AdminOrderStatusUpdateView(APIView):
    permission_classes = [CanManageOrders]

    @transaction.atomic
    def put(self, request, pk):
        try:
            order = Order.objects.select_for_update().get(pk=pk)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get('status')
        new_payment_status = request.data.get('payment_status')
        internal_notes = request.data.get('internal_notes')

        valid_statuses = dict(Order.STATUS_CHOICES)
        valid_pay_statuses = dict(Order.PAYMENT_STATUS_CHOICES)

        if new_status and new_status not in valid_statuses:
            return Response({'error': f"Invalid order status '{new_status}'."}, status=status.HTTP_400_BAD_REQUEST)
        if new_payment_status and new_payment_status not in valid_pay_statuses:
            return Response({'error': f"Invalid payment status '{new_payment_status}'."}, status=status.HTTP_400_BAD_REQUEST)

        prev_status = order.status
        if new_status and new_status != prev_status:
            if prev_status == 'cancelled':
                return Response({'error': 'Cancelled orders cannot be transitioned back to active statuses.'}, status=status.HTTP_400_BAD_REQUEST)
            if prev_status == 'delivered' and new_status == 'cancelled':
                return Response({'error': 'Delivered orders must be processed through Returns & Refunds.'}, status=status.HTTP_400_BAD_REQUEST)

            order.status = new_status
            OrderStatusHistory.objects.create(
                order=order,
                from_status=prev_status,
                to_status=new_status,
                notes=internal_notes or f"Staff updated order status to {new_status}",
                created_by=request.user,
            )

            if new_status == 'cancelled' and prev_status != 'cancelled':
                _restore_order_stock(
                    order=order,
                    performed_by=request.user,
                    movement_type='order_cancelled',
                    notes='Restored stock due to cancelled order',
                )
                BillingDocument.objects.get_or_create(
                    document_number=f"CRN-{order.order_number}",
                    defaults={
                        'document_type': 'credit_note',
                        'order': order,
                        'user': order.user,
                        'total_amount': order.grand_total,
                        'notes': f"Credit Note issued for cancelled order {order.order_number}",
                    }
                )

            if new_status in ['processing', 'packed', 'shipped', 'out_for_delivery', 'delivered', 'cancelled']:
                dispatch_notification(
                    recipient=order.user,
                    audience='customer',
                    notification_type=f"order_{new_status}",
                    title=f"Order {order.order_number} is {new_status.replace('_', ' ').title()}",
                    message=f"Your TechBazaar order {order.order_number} status has been updated to {new_status.replace('_', ' ')}.",
                    related_url='/orders',
                )

        if new_payment_status:
            order.payment_status = new_payment_status
            if hasattr(order, 'payment'):
                order.payment.status = 'paid' if new_payment_status == 'paid' else new_payment_status
                order.payment.save()
                PaymentTransaction.objects.create(
                    payment=order.payment,
                    gateway=order.payment.gateway_name,
                    transaction_type='admin_update',
                    status=order.payment.status,
                    reference_id=f"ADM-{uuid.uuid4().hex[:8].upper()}",
                    amount=order.grand_total,
                    notes=f"Admin updated payment status to {new_payment_status}",
                )
            if new_payment_status == 'paid':
                dispatch_notification(
                    recipient=order.user,
                    audience='customer',
                    notification_type='payment_confirmed',
                    title=f"Payment Confirmed for {order.order_number}",
                    message=f"Payment of ₹{order.grand_total} for order {order.order_number} is confirmed.",
                    related_url='/orders',
                )

        if internal_notes is not None:
            order.internal_notes = internal_notes

        order.save()

        log_action(
            request.user,
            'ORDER_STATUS_UPDATE',
            'Orders',
            order.id,
            order.order_number,
            f"Status: {order.status}, Payment: {order.payment_status}",
            request,
        )

        return Response(OrderSerializer(order).data)


class AdminShipmentUpdateView(APIView):
    permission_classes = [CanManageOrders]

    def put(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
            shipment, _ = Shipment.objects.get_or_create(order=order)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = ShipmentSerializer(shipment, data=request.data, partial=True)
        if serializer.is_valid():
            s = serializer.save()
            log_action(request.user, 'UPDATE_SHIPMENT', 'Orders', order.id, order.order_number, f"Tracking: {s.tracking_number}, Status: {s.status}", request)
            return Response(ShipmentSerializer(s).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CreateReturnRequestView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, order_number):
        try:
            order = Order.objects.get(order_number=order_number, user=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        if order.status not in ['delivered', 'shipped']:
            return Response({'error': 'Returns can only be requested for delivered orders'}, status=status.HTTP_400_BAD_REQUEST)

        reason = request.data.get('reason', '')
        description = request.data.get('description', '')

        if not reason or not description:
            return Response({'error': 'Reason and description are required'}, status=status.HTTP_400_BAD_REQUEST)

        ret = ReturnRequest.objects.create(
            order=order,
            user=request.user,
            reason=reason,
            description=description,
            refund_amount=order.grand_total,
            status='requested',
        )

        dispatch_notification(
            recipient=None,
            audience='admin',
            notification_type='return_request',
            title=f"Return Requested for {order.order_number}",
            message=f"{request.user.username} requested a return for {order.order_number}: {reason}",
            related_url='/admin',
            send_email=False,
        )

        log_action(request.user, 'CREATE_RETURN', 'Returns', ret.id, order.order_number, f"Reason: {reason}", request)
        return Response(ReturnRequestSerializer(ret).data, status=status.HTTP_201_CREATED)


class AdminReturnRequestListView(generics.ListAPIView):
    permission_classes = [CanManageSupport]
    queryset = ReturnRequest.objects.select_related('order', 'user').all().order_by('-created_at')
    serializer_class = ReturnRequestSerializer


class AdminReturnRequestUpdateView(APIView):
    permission_classes = [CanManageSupport]

    @transaction.atomic
    def put(self, request, pk):
        try:
            ret = ReturnRequest.objects.select_for_update().select_related('order').get(pk=pk)
        except ReturnRequest.DoesNotExist:
            return Response({'error': 'Return request not found'}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get('status')
        admin_notes = request.data.get('admin_notes')

        if new_status and new_status not in dict(ReturnRequest.RETURN_STATUS_CHOICES):
            return Response({'error': f"Invalid return status '{new_status}'."}, status=status.HTTP_400_BAD_REQUEST)

        if new_status:
            prev_ret_status = ret.status
            ret.status = new_status
            if new_status == 'refund_processed' and prev_ret_status != 'refund_processed':
                order_locked = Order.objects.select_for_update().get(pk=ret.order_id)
                order_locked.payment_status = 'refunded'
                order_locked.status = 'cancelled'
                order_locked.save()
                if hasattr(order_locked, 'payment'):
                    order_locked.payment.status = 'refunded'
                    order_locked.payment.refund_status = 'processed'
                    order_locked.payment.save()

                Refund.objects.get_or_create(
                    return_request=ret,
                    defaults={
                        'order': order_locked,
                        'user': ret.user,
                        'amount': ret.refund_amount,
                        'status': 'processed',
                        'reason': ret.reason,
                        'refund_reference': f"RFND-{uuid.uuid4().hex[:10].upper()}",
                        'processed_by': request.user,
                    }
                )

                _restore_order_stock(
                    order=order_locked,
                    performed_by=request.user,
                    movement_type='return_restock',
                    notes=f"Restocked from approved return #{ret.id}",
                )

            if new_status in ['approved', 'rejected', 'refund_processed']:
                dispatch_notification(
                    recipient=ret.user,
                    audience='customer',
                    notification_type='return_update',
                    title=f"Return Update for {ret.order.order_number}",
                    message=f"Your return request #{ret.id} is now '{new_status.replace('_', ' ')}'.",
                    related_url='/orders',
                )

        if admin_notes is not None:
            ret.admin_notes = admin_notes

        ret.save()
        log_action(request.user, 'UPDATE_RETURN', 'Returns', ret.id, ret.order.order_number, f"Return status changed to {ret.status}", request)
        return Response(ReturnRequestSerializer(ret).data)


class AdminRefundListView(generics.ListAPIView):
    permission_classes = [CanManageOrders]
    queryset = Refund.objects.select_related('order', 'user', 'return_request').all().order_by('-created_at')
    serializer_class = RefundSerializer


class AdminRefundUpdateView(APIView):
    permission_classes = [CanManageOrders]

    def put(self, request, pk):
        try:
            ref = Refund.objects.get(pk=pk)
        except Refund.DoesNotExist:
            return Response({'error': 'Refund not found'}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get('status')
        if new_status in ['pending', 'processed', 'failed', 'cancelled']:
            ref.status = new_status
            ref.processed_by = request.user
            ref.save()
            dispatch_notification(
                recipient=ref.user,
                audience='customer',
                notification_type='refund_update',
                title=f"Refund {new_status.title()} for {ref.order.order_number}",
                message=f"Your refund of ₹{ref.amount} for order {ref.order.order_number} is {new_status}.",
                related_url='/orders',
            )
            return Response(RefundSerializer(ref).data)
        return Response({'error': 'Invalid refund status'}, status=status.HTTP_400_BAD_REQUEST)


class PincodeCheckView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        pincode = request.query_params.get('pincode', '').strip()
        if not pincode or len(pincode) != 6 or not pincode.isdigit():
            return Response({
                'serviceable': False,
                'message': 'Please enter a valid 6-digit Indian PIN code.'
            }, status=status.HTTP_400_BAD_REQUEST)

        first_digit = int(pincode[0])
        first_two = int(pincode[:2])

        if first_two in [56, 11, 40, 60, 50, 70, 38, 41]:
            est_days = 2
            courier = 'BlueDart Express'
        elif first_digit in [1, 2, 3, 4, 5, 6, 7]:
            est_days = 3 + (int(pincode[-1]) % 2)
            courier = 'Delhivery Logistics'
        else:
            est_days = 5
            courier = 'India Post Express'

        from datetime import datetime, timedelta
        est_date = datetime.now() + timedelta(days=est_days)
        setting = WebsiteSetting.objects.first()

        return Response({
            'serviceable': True,
            'pincode': pincode,
            'estimated_days': est_days,
            'estimated_delivery_date': est_date.strftime('%A, %d %B'),
            'courier_partner': courier,
            'cod_available': setting.cod_enabled if setting else True,
            'free_delivery_eligible': True,
            'message': f"Delivery available! Expected by {est_date.strftime('%d %b')} via {courier}.",
        })


class OrderInvoiceView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, order_number):
        try:
            if request.user.is_staff:
                order = Order.objects.prefetch_related('items', 'shipment', 'payment').get(order_number=order_number)
            else:
                order = Order.objects.prefetch_related('items', 'shipment', 'payment').get(order_number=order_number, user=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        setting = WebsiteSetting.objects.first()

        invoice_data = {
            'company': {
                'name': setting.site_name if setting else 'TechBazaar',
                'legal_name': setting.company_legal_name if setting else 'TechBazaar Retail Private Limited',
                'tagline': setting.site_tagline if setting else 'SHOP • TECH • MORE',
                'gstin': setting.gstin if setting else '29AABCT1337M1Z5',
                'pan': setting.pan_number if setting else 'AABCT1337M',
                'address': setting.business_address if setting else 'TechBazaar Towers, Koramangala 5th Block, Bengaluru 560095',
                'email': setting.contact_email if setting else 'support@techbazaar.in',
                'phone': setting.contact_phone if setting else '+91 80 4912 7000',
                'logo_url': '/logo.png',
            },
            'invoice': {
                'invoice_number': order.invoice_number or f"INV-{order.order_number}",
                'invoice_date': order.created_at.strftime('%d-%b-%Y'),
                'order_number': order.order_number,
                'order_date': order.created_at.strftime('%d-%b-%Y %I:%M %p'),
                'payment_method': order.payment_method.upper(),
                'payment_status': order.payment_status.upper(),
                'transaction_id': getattr(order, 'payment', None).transaction_id if hasattr(order, 'payment') and order.payment.transaction_id else 'PENDING',
                'shipping_partner': order.shipment.courier_name if hasattr(order, 'shipment') else 'BlueDart Express',
                'tracking_number': order.shipment.tracking_number if hasattr(order, 'shipment') else 'Pending',
            },
            'customer': {
                'name': order.shipping_full_name,
                'phone': order.shipping_phone,
                'shipping_address': f"{order.shipping_street_address}, {order.shipping_city}, {order.shipping_state} - {order.shipping_postal_code}",
                'billing_address': f"{order.billing_street_address}, {order.billing_city}, {order.billing_state} - {order.billing_postal_code}",
                'state': order.shipping_state,
                'is_interstate': order.is_interstate,
            },
            'items': [
                {
                    'id': it.id,
                    'name': it.product_name,
                    'sku': it.product_sku,
                    'hsn_code': it.hsn_code,
                    'tax_rate': float(it.tax_rate),
                    'quantity': it.quantity,
                    'unit_price': float(it.unit_price),
                    'item_total': float(it.item_total),
                    'taxable_value': round(float(it.item_total) / 1.18, 2),
                    'gst_amount': round(float(it.item_total) - (float(it.item_total) / 1.18), 2),
                } for it in order.items.all()
            ],
            'financials': {
                'subtotal': float(order.subtotal),
                'discount_amount': float(order.discount_amount),
                'delivery_charge': float(order.delivery_charge),
                'taxable_amount': round(float(max(Decimal('0.00'), order.subtotal - order.discount_amount)) / 1.18, 2),
                'gst_amount': float(order.gst_amount),
                'cgst_amount': float(order.cgst_amount),
                'sgst_amount': float(order.sgst_amount),
                'igst_amount': float(order.igst_amount),
                'is_interstate': order.is_interstate,
                'grand_total': float(order.grand_total),
            },
        }
        return Response(invoice_data)


class UserCancelOrderView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request, order_number):
        try:
            order = Order.objects.select_for_update().get(order_number=order_number, user=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

        if order.status not in ['confirmed', 'pending']:
            return Response({'error': f'Order cannot be cancelled in {order.status} state. Please contact customer support.'}, status=status.HTTP_400_BAD_REQUEST)

        prev_status = order.status
        order.status = 'cancelled'
        if order.payment_status == 'paid':
            order.payment_status = 'refunded'
        elif order.payment_status == 'pending':
            order.payment_status = 'cancelled'
        order.save()

        if hasattr(order, 'payment'):
            order.payment.status = 'refunded' if order.payment_status == 'refunded' else 'cancelled'
            order.payment.save()

        _restore_order_stock(
            order=order,
            performed_by=request.user,
            movement_type='order_cancelled',
            notes='Stock restored after customer cancelled order',
        )

        OrderStatusHistory.objects.create(
            order=order,
            from_status=prev_status,
            to_status='cancelled',
            notes='Customer requested order cancellation',
            created_by=request.user,
        )

        BillingDocument.objects.get_or_create(
            document_number=f"CRN-{order.order_number}",
            defaults={
                'document_type': 'credit_note',
                'order': order,
                'user': request.user,
                'total_amount': order.grand_total,
                'notes': f"Credit Note issued for customer cancelled order {order.order_number}",
            }
        )

        dispatch_notification(
            recipient=request.user,
            audience='customer',
            notification_type='order_cancelled',
            title=f"Order {order.order_number} Cancelled",
            message=f"Your order {order.order_number} has been cancelled.",
            related_url='/orders',
        )

        log_action(request.user, 'CANCEL_ORDER', 'Orders', order.id, order.order_number, "Customer cancelled order", request)
        return Response({'message': 'Order cancelled successfully.'})


class AdminBillingDocumentListView(generics.ListAPIView):
    permission_classes = [CanManageOrders]
    serializer_class = BillingDocumentSerializer

    def get_queryset(self):
        qs = BillingDocument.objects.select_related('order', 'user').all().order_by('-issued_at')
        doc_type = self.request.query_params.get('type')
        if doc_type:
            qs = qs.filter(document_type=doc_type)
        order_num = self.request.query_params.get('order_number')
        if order_num:
            qs = qs.filter(order__order_number__icontains=order_num)
        doc_num = self.request.query_params.get('document_number')
        if doc_num:
            qs = qs.filter(document_number__icontains=doc_num)
        customer = self.request.query_params.get('customer')
        if customer:
            qs = qs.filter(user__username__icontains=customer)
        return qs


class BillingDocumentDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, document_number):
        try:
            if request.user.is_staff:
                doc = BillingDocument.objects.get(document_number=document_number)
            else:
                doc = BillingDocument.objects.get(document_number=document_number, user=request.user)
        except BillingDocument.DoesNotExist:
            return Response({'error': 'Billing document not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = BillingDocumentSerializer(doc)
        return Response(serializer.data)


class BillingDocumentPrintHtmlView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, document_number):
        try:
            if request.user.is_staff:
                doc = BillingDocument.objects.get(document_number=document_number)
            else:
                doc = BillingDocument.objects.get(document_number=document_number, user=request.user)
        except BillingDocument.DoesNotExist:
            return Response({'error': 'Billing document not found'}, status=status.HTTP_404_NOT_FOUND)

        comp = doc.company_snapshot or {}
        cust = doc.customer_snapshot or {}
        items = doc.items_snapshot or []

        items_html = ""
        for idx, it in enumerate(items, 1):
            items_html += f"""
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 10px; font-size: 12px; color: #64748b;">{idx}</td>
                <td style="padding: 10px; font-size: 12px; font-weight: bold; color: #0f172a;">{escape(str(it.get('product_name', 'Item')))}</td>
                <td style="padding: 10px; font-size: 12px; font-family: monospace; color: #475569;">{escape(str(it.get('hsn_code', '8518')))}</td>
                <td style="padding: 10px; font-size: 12px; text-align: center; color: #0f172a;">{escape(str(it.get('quantity', 1)))}</td>
                <td style="padding: 10px; font-size: 12px; text-align: right; color: #0f172a;">₹{float(it.get('unit_price', 0)):,.2f}</td>
                <td style="padding: 10px; font-size: 12px; text-align: right; color: #0f172a;">₹{float(it.get('taxable_value', 0)):,.2f}</td>
                <td style="padding: 10px; font-size: 12px; text-align: right; color: #0f172a;">{escape(str(it.get('tax_rate', 18)))}%</td>
                <td style="padding: 10px; font-size: 12px; text-align: right; font-weight: bold; color: #0f172a;">₹{float(it.get('item_total', 0)):,.2f}</td>
            </tr>
            """

        safe_doc_title = escape(str(doc.get_document_type_display()))
        safe_doc_number = escape(str(doc.document_number))
        safe_order_number = escape(str(doc.order.order_number)) if doc.order else ''

        html_content = f"""<!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>{safe_doc_title} - {safe_doc_number}</title>
            <style>
                @media print {{ body {{ margin: 0; padding: 20px; }} .no-print {{ display: none !important; }} }}
                body {{ font-family: system-ui, -apple-system, sans-serif; color: #0f172a; background: #fff; margin: 40px auto; max-width: 800px; line-height: 1.5; }}
                .btn-print {{ background: #FFBE00; color: #000; font-weight: 800; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; }}
            </style>
        </head>
        <body>
            <div class="no-print" style="margin-bottom: 20px; text-align: right;">
                <button class="btn-print" onclick="window.print()">Print / Save as PDF</button>
            </div>
            <div style="border: 2px solid #0f172a; border-radius: 12px; padding: 30px;">
                <div style="display: flex; justify-content: space-between; border-bottom: 2px solid #0f172a; padding-bottom: 20px;">
                    <div>
                        <h1 style="margin: 0; font-size: 24px; font-weight: 900;">{escape(str(comp.get('name', 'TechBazaar')))}</h1>
                        <p style="margin: 2px 0; font-size: 12px; font-weight: 700; color: #b45309;">{escape(str(comp.get('legal_name', 'TechBazaar Retail Private Limited')))}</p>
                        <p style="margin: 2px 0; font-size: 11px; color: #475569;">{escape(str(comp.get('address', 'Bengaluru, Karnataka')))}</p>
                        <p style="margin: 2px 0; font-size: 11px; color: #475569;">Email: {escape(str(comp.get('email', 'support@techbazaar.in')))} | Phone: {escape(str(comp.get('phone', '+91 80 4912 7000')))}</p>
                        <p style="margin: 4px 0 0 0; font-size: 11px; font-weight: bold; font-family: monospace;">GSTIN: {escape(str(comp.get('gstin', '29AABCT1337M1Z5')))} | PAN: {escape(str(comp.get('pan', 'AABCT1337M')))}</p>
                    </div>
                    <div style="text-align: right;">
                        <span style="display: inline-block; background: #FFBE00; color: #000; font-weight: 900; font-size: 13px; padding: 4px 12px; border-radius: 6px; text-transform: uppercase;">{safe_doc_title}</span>
                        <p style="margin: 8px 0 2px 0; font-size: 13px; font-weight: 800; font-family: monospace;">Doc #: {safe_doc_number}</p>
                        <p style="margin: 2px 0; font-size: 11px; color: #475569;">Date: {doc.issued_at.strftime('%d-%b-%Y')}</p>
                        {f"<p style='margin: 2px 0; font-size: 11px; font-family: monospace;'>Order #: {safe_order_number}</p>" if safe_order_number else ""}
                    </div>
                </div>
                <div style="display: flex; justify-content: space-between; margin-top: 20px; font-size: 12px;">
                    <div style="width: 48%;">
                        <strong style="text-transform: uppercase; color: #64748b; font-size: 10px;">Billed To / Customer:</strong>
                        <p style="margin: 4px 0; font-size: 13px; font-weight: 800;">{escape(str(cust.get('name', 'Customer')))}</p>
                        <p style="margin: 2px 0; color: #334155;">{escape(str(cust.get('billing_address', '')))}</p>
                        <p style="margin: 2px 0; color: #334155;">Phone: {escape(str(cust.get('phone', 'N/A')))}</p>
                    </div>
                    <div style="width: 48%; text-align: right;">
                        <strong style="text-transform: uppercase; color: #64748b; font-size: 10px;">Shipment & Supply Details:</strong>
                        <p style="margin: 4px 0; color: #334155;">Place of Supply: <strong>{escape(str(cust.get('state', 'Karnataka')))}</strong></p>
                        <p style="margin: 2px 0; color: #334155;">Supply Type: <strong>{'Inter-State (IGST 18%)' if cust.get('is_interstate') else 'Intra-State (CGST 9% + SGST 9%)'}</strong></p>
                    </div>
                </div>
                <table style="width: 100%; border-collapse: collapse; margin-top: 25px;">
                    <thead>
                        <tr style="background: #f8fafc; border-bottom: 2px solid #cbd5e1; text-align: left; font-size: 11px; text-transform: uppercase; color: #475569;">
                            <th style="padding: 10px;">#</th>
                            <th style="padding: 10px;">Description of Goods</th>
                            <th style="padding: 10px;">HSN/SAC</th>
                            <th style="padding: 10px; text-align: center;">Qty</th>
                            <th style="padding: 10px; text-align: right;">Rate</th>
                            <th style="padding: 10px; text-align: right;">Taxable</th>
                            <th style="padding: 10px; text-align: right;">Tax %</th>
                            <th style="padding: 10px; text-align: right;">Total</th>
                        </tr>
                    </thead>
                    <tbody>{items_html}</tbody>
                </table>
                <div style="display: flex; justify-content: flex-end; margin-top: 20px;">
                    <div style="width: 320px; font-size: 12px; border-top: 1px solid #e2e8f0; padding-top: 10px;">
                        <div style="display: flex; justify-content: space-between; padding: 3px 0;">
                            <span style="color: #64748b;">Taxable Subtotal:</span>
                            <span>₹{float(doc.taxable_amount):,.2f}</span>
                        </div>
                        <div style="display: flex; justify-content: space-between; padding: 8px 0; border-top: 2px solid #0f172a; margin-top: 6px; font-size: 15px; font-weight: 900;">
                            <span>Grand Total:</span>
                            <span>₹{float(doc.total_amount):,.2f}</span>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>"""
        return HttpResponse(html_content, content_type='text/html')


class AdminCancelBillingDocumentView(APIView):
    permission_classes = [CanManageOrders]

    def post(self, request, document_number):
        try:
            doc = BillingDocument.objects.get(document_number=document_number)
        except BillingDocument.DoesNotExist:
            return Response({'error': 'Billing document not found'}, status=status.HTTP_404_NOT_FOUND)

        reason = request.data.get('reason', 'Administrative cancellation and credit note issuance')
        doc.is_cancelled = True
        doc.cancellation_reason = reason
        doc.save()

        crn_num = f"CRN-{doc.document_number}"
        crn, _ = BillingDocument.objects.get_or_create(
            document_number=crn_num,
            defaults={
                'document_type': 'credit_note',
                'order': doc.order,
                'user': doc.user,
                'total_amount': doc.total_amount,
                'taxable_amount': doc.taxable_amount,
                'tax_amount': doc.tax_amount,
                'cgst_amount': doc.cgst_amount,
                'sgst_amount': doc.sgst_amount,
                'igst_amount': doc.igst_amount,
                'company_snapshot': doc.company_snapshot,
                'customer_snapshot': doc.customer_snapshot,
                'items_snapshot': doc.items_snapshot,
                'notes': f"Credit Note issued against cancelled document {doc.document_number}. Reason: {reason}",
            }
        )

        log_action(request.user, 'CANCEL_DOCUMENT', 'Billing', doc.id, doc.document_number, f"Cancelled. Credit note {crn_num} issued.", request)
        return Response({
            'message': f"Document {doc.document_number} cancelled. Credit note {crn_num} generated.",
            'credit_note': BillingDocumentSerializer(crn).data,
        })
