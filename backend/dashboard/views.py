import csv
from datetime import timedelta, date
from django.contrib.auth.models import User
from django.db.models import Sum, Count, Avg, Q, F
from django.db.models.functions import TruncDate, TruncMonth, TruncYear
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import permissions, status, generics
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product
from orders.models import Order, OrderItem, ReturnRequest, Refund
from payments.models import Payment
from categories.models import Category
from brands.models import Brand
from reviews.models import Review
from reviews.serializers import ReviewSerializer
from .models import HomepageBanner, WebsiteSetting, Notification, NewsletterSubscriber, ContactMessage
from .serializers import (
    HomepageBannerSerializer,
    WebsiteSettingSerializer,
    NotificationSerializer,
    ContactMessageSerializer,
)
from accounts.permissions import CanManageMarketing, CanManageSupport, IsSuperAdminUser, IsAdminOrViewer
from accounts.audit import log_action
from config.utils import sanitize_csv_cell
from .notifications import dispatch_notification


def _resolve_date_range(request):
    range_key = request.query_params.get('range', '30d')
    start_date_str = request.query_params.get('start_date')
    end_date_str = request.query_params.get('end_date')
    today = timezone.localdate()

    if range_key == 'today':
        return today, today, 'today'
    if range_key == 'yesterday':
        y = today - timedelta(days=1)
        return y, y, 'yesterday'
    if range_key == '7d':
        return today - timedelta(days=6), today, '7d'
    if range_key == '30d':
        return today - timedelta(days=29), today, '30d'
    if range_key == 'this_month':
        return today.replace(day=1), today, 'this_month'
    if range_key == 'prev_month':
        first_this = today.replace(day=1)
        last_prev = first_this - timedelta(days=1)
        return last_prev.replace(day=1), last_prev, 'prev_month'
    if range_key == 'this_year':
        return today.replace(month=1, day=1), today, 'this_year'
    if range_key == 'all':
        return None, None, 'all'
    if range_key == 'custom' and start_date_str and end_date_str:
        try:
            s = date.fromisoformat(start_date_str)
            e = date.fromisoformat(end_date_str)
            return s, e, 'custom'
        except ValueError:
            pass

    if start_date_str or end_date_str:
        s = date.fromisoformat(start_date_str) if start_date_str else None
        e = date.fromisoformat(end_date_str) if end_date_str else None
        return s, e, 'custom'

    return today - timedelta(days=29), today, '30d'


class AdminDashboardStatsView(APIView):
    permission_classes = [IsAdminOrViewer]

    def get(self, request):
        start_d, end_d, active_range = _resolve_date_range(request)

        orders_all = Order.objects.all()
        if start_d:
            orders_all = orders_all.filter(created_at__date__gte=start_d)
        if end_d:
            orders_all = orders_all.filter(created_at__date__lte=end_d)

        non_cancelled = orders_all.exclude(status='cancelled')

        total_products = Product.objects.count()
        total_customers = User.objects.filter(is_staff=False).count()
        total_orders = orders_all.count()
        total_sales = float(non_cancelled.aggregate(total=Sum('grand_total'))['total'] or 0.0)
        total_revenue = float(non_cancelled.filter(Q(payment_status='paid') | ~Q(status='pending')).aggregate(total=Sum('grand_total'))['total'] or 0.0)

        # Inventory health from actual database records
        low_stock_qs = Product.objects.filter(stock_quantity__gt=0, stock_quantity__lte=F('min_stock_alert')).values('id', 'name', 'stock_quantity', 'min_stock_alert', 'sku')
        out_of_stock_qs = Product.objects.filter(stock_quantity=0).values('id', 'name', 'stock_quantity', 'sku')
        inv_agg = Product.objects.aggregate(
            val=Sum(F('purchase_price') * F('stock_quantity')),
            retail_val=Sum(F('discounted_price') * F('stock_quantity')),
        )
        total_inventory_value = float(inv_agg['val'] or 0.0)

        from orders.serializers import OrderSerializer
        recent_orders = Order.objects.all().prefetch_related('items').order_by('-created_at')[:10]
        recent_orders_data = OrderSerializer(recent_orders, many=True).data

        # Real product performance from OrderItems
        product_perf = list(
            OrderItem.objects.filter(order__in=non_cancelled).values('product_id', 'product_name', 'product_sku')
            .annotate(units_sold=Sum('quantity'), revenue=Sum('item_total'))
            .order_by('-revenue')[:8]
        )

        # Real category-wise sales
        category_sales = list(
            OrderItem.objects.filter(order__in=non_cancelled, product__category__isnull=False)
            .values('product__category__name')
            .annotate(units_sold=Sum('quantity'), revenue=Sum('item_total'), order_count=Count('order', distinct=True))
            .order_by('-revenue')
        )

        category_dist = list(Category.objects.annotate(product_count=Count('products')).values('name', 'product_count'))
        brand_dist = list(Brand.objects.annotate(product_count=Count('products')).values('name', 'product_count'))

        # Real daily sales chart (NO fake fallback data!)
        chart_start = start_d or (timezone.localdate() - timedelta(days=29))
        chart_end = end_d or timezone.localdate()
        span_days = min(90, max(1, (chart_end - chart_start).days + 1))

        daily_agg = {
            row['day']: row
            for row in non_cancelled.filter(created_at__date__gte=chart_start, created_at__date__lte=chart_end)
            .annotate(day=TruncDate('created_at'))
            .values('day')
            .annotate(sales=Sum('grand_total'), orders=Count('id'))
        }
        sales_chart = []
        for offset in range(span_days):
            d = chart_start + timedelta(days=offset)
            rec = daily_agg.get(d)
            sales_chart.append({
                'date': d.strftime('%b %d'),
                'iso_date': d.isoformat(),
                'sales': float(rec['sales'] or 0.0) if rec else 0.0,
                'orders': int(rec['orders'] or 0) if rec else 0,
            })

        # Monthly & Yearly trends (real DB)
        monthly_sales = [
            {
                'month': r['m'].strftime('%b %Y') if r['m'] else '',
                'sales': float(r['sales'] or 0.0),
                'orders': int(r['orders'] or 0),
            }
            for r in Order.objects.exclude(status='cancelled').annotate(m=TruncMonth('created_at')).values('m').annotate(
                sales=Sum('grand_total'), orders=Count('id')
            ).order_by('m')[:12]
        ]

        yearly_sales = [
            {
                'year': r['y'].strftime('%Y') if r['y'] else '',
                'sales': float(r['sales'] or 0.0),
                'orders': int(r['orders'] or 0),
            }
            for r in Order.objects.exclude(status='cancelled').annotate(y=TruncYear('created_at')).values('y').annotate(
                sales=Sum('grand_total'), orders=Count('id')
            ).order_by('y')
        ]

        status_counts = {
            'pending': orders_all.filter(status='pending').count(),
            'confirmed': orders_all.filter(status='confirmed').count(),
            'processing': orders_all.filter(status='processing').count(),
            'packed': orders_all.filter(status='packed').count(),
            'shipped': orders_all.filter(status='shipped').count(),
            'out_for_delivery': orders_all.filter(status='out_for_delivery').count(),
            'delivered': orders_all.filter(status='delivered').count(),
            'cancelled': orders_all.filter(status='cancelled').count(),
        }

        return_qs = ReturnRequest.objects.all()
        if start_d:
            return_qs = return_qs.filter(created_at__date__gte=start_d)
        if end_d:
            return_qs = return_qs.filter(created_at__date__lte=end_d)

        return_summary = {
            'total_returns': return_qs.count(),
            'pending_returns': return_qs.filter(status='requested').count(),
            'refunded_returns': return_qs.filter(status='refund_processed').count(),
        }

        return Response({
            'range': active_range,
            'start_date': start_d.isoformat() if start_d else None,
            'end_date': end_d.isoformat() if end_d else None,
            'overview': {
                'total_products': total_products,
                'total_customers': total_customers,
                'total_orders': total_orders,
                'total_sales': round(total_sales, 2),
                'total_revenue': round(total_revenue, 2),
                'pending_orders': status_counts['pending'],
                'processing_orders': status_counts['processing'] + status_counts['confirmed'] + status_counts['packed'],
                'shipped_orders': status_counts['shipped'] + status_counts['out_for_delivery'],
                'delivered_orders': status_counts['delivered'],
                'cancelled_orders': status_counts['cancelled'],
                'returned_orders': return_summary['total_returns'],
                'total_inventory_value': round(total_inventory_value, 2),
                'low_stock_count': low_stock_qs.count(),
                'out_of_stock_count': out_of_stock_qs.count(),
            },
            'low_stock_products': list(low_stock_qs[:15]),
            'out_of_stock_products': list(out_of_stock_qs[:15]),
            'product_performance': product_perf,
            'category_sales': category_sales,
            'recent_orders': recent_orders_data,
            'sales_chart': sales_chart,
            'monthly_sales': monthly_sales,
            'yearly_sales': yearly_sales,
            'category_distribution': category_dist,
            'brand_distribution': brand_dist,
            'order_status_counts': status_counts,
            'return_summary': return_summary,
        })


class HomepageBannerListCreateView(generics.ListCreateAPIView):
    queryset = HomepageBanner.objects.all()
    serializer_class = HomepageBannerSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        if not self.request.user or not self.request.user.is_staff:
            return HomepageBanner.objects.filter(is_active=True).order_by('display_order')
        return HomepageBanner.objects.all().order_by('display_order', '-created_at')

    def get_permissions(self):
        if self.request.method == 'POST':
            return [CanManageMarketing()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        banner = serializer.save()
        log_action(self.request.user, 'CREATE', 'Banners', banner.id, banner.title, 'Created homepage banner', self.request)


class HomepageBannerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = HomepageBanner.objects.all()
    serializer_class = HomepageBannerSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [CanManageMarketing()]
        return [permissions.AllowAny()]

    def perform_update(self, serializer):
        banner = serializer.save()
        log_action(self.request.user, 'UPDATE', 'Banners', banner.id, banner.title, 'Updated homepage banner', self.request)

    def perform_destroy(self, instance):
        log_action(self.request.user, 'DELETE', 'Banners', instance.id, instance.title, 'Deleted banner', self.request)
        instance.delete()


class WebsiteSettingView(APIView):
    def get_permissions(self):
        if self.request.method == 'PUT':
            return [IsSuperAdminUser()]
        return [permissions.AllowAny()]

    def get(self, request):
        setting, _ = WebsiteSetting.objects.get_or_create(id=1)
        data = WebsiteSettingSerializer(setting).data
        # Never expose secret keys to unauthenticated/non-super-admin users
        is_super = bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.is_super_admin()))
        )
        if not is_super:
            data.pop('razorpay_key_secret', None)
        return Response(data)

    def put(self, request):
        setting, _ = WebsiteSetting.objects.get_or_create(id=1)
        serializer = WebsiteSettingSerializer(setting, data=request.data, partial=True)
        if serializer.is_valid():
            s = serializer.save()
            log_action(request.user, 'UPDATE_SETTINGS', 'Settings', s.id, s.site_name, 'Updated website configuration', request)
            resp_data = WebsiteSettingSerializer(s).data
            is_super = bool(
                request.user
                and request.user.is_authenticated
                and (request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.is_super_admin()))
            )
            if not is_super:
                resp_data.pop('razorpay_key_secret', None)
            return Response(resp_data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminReportsView(APIView):
    permission_classes = [IsAdminOrViewer]

    def get(self, request):
        start_d, end_d, active_range = _resolve_date_range(request)

        all_orders_qs = Order.objects.all()
        if start_d:
            all_orders_qs = all_orders_qs.filter(created_at__date__gte=start_d)
        if end_d:
            all_orders_qs = all_orders_qs.filter(created_at__date__lte=end_d)

        orders_qs = all_orders_qs.exclude(status='cancelled')

        agg = orders_qs.aggregate(
            gross_sales=Sum('grand_total'),
            total_gst=Sum('gst_amount'),
            total_cgst=Sum('cgst_amount'),
            total_sgst=Sum('sgst_amount'),
            total_igst=Sum('igst_amount'),
            total_discounts=Sum('discount_amount'),
            avg_order_value=Avg('grand_total'),
        )
        gross_sales = float(agg['gross_sales'] or 0.0)
        total_gst = float(agg['total_gst'] or 0.0)
        total_cgst = float(agg['total_cgst'] or 0.0)
        total_sgst = float(agg['total_sgst'] or 0.0)
        total_igst = float(agg['total_igst'] or 0.0)
        total_discounts_given = float(agg['total_discounts'] or 0.0)
        avg_order_value = float(agg['avg_order_value'] or 0.0)

        refunds_qs = Refund.objects.filter(status='processed')
        if start_d:
            refunds_qs = refunds_qs.filter(created_at__date__gte=start_d)
        if end_d:
            refunds_qs = refunds_qs.filter(created_at__date__lte=end_d)
        total_refunds = float(refunds_qs.aggregate(total=Sum('amount'))['total'] or 0.0)
        if total_refunds == 0.0:
            ret_qs = ReturnRequest.objects.filter(status='refund_processed')
            if start_d:
                ret_qs = ret_qs.filter(updated_at__date__gte=start_d)
            if end_d:
                ret_qs = ret_qs.filter(updated_at__date__lte=end_d)
            total_refunds = float(ret_qs.aggregate(total=Sum('refund_amount'))['total'] or 0.0)

        net_revenue = max(0.0, round(gross_sales - total_refunds - total_gst, 2))

        prod_agg = Product.objects.aggregate(
            valuation=Sum(F('purchase_price') * F('stock_quantity')),
            total_units=Sum('stock_quantity'),
        )
        inventory_valuation = float(prod_agg['valuation'] or 0.0)
        total_stock_units = int(prod_agg['total_units'] or 0)

        items_qs = OrderItem.objects.filter(order__in=orders_qs)
        total_units_sold = int(items_qs.aggregate(u=Sum('quantity'))['u'] or 0)

        product_sales_all = list(
            items_qs.values('product_id', 'product_name', 'product_sku')
            .annotate(units_sold=Sum('quantity'), total_revenue=Sum('item_total'))
            .order_by('-units_sold')
        )
        highest_selling_product = product_sales_all[0] if product_sales_all else None
        lowest_selling_product = product_sales_all[-1] if product_sales_all else None
        highest_revenue_product = max(product_sales_all, key=lambda x: float(x['total_revenue'] or 0)) if product_sales_all else None

        category_sales = list(
            items_qs.filter(product__category__isnull=False)
            .values('product__category_id', 'product__category__name')
            .annotate(units_sold=Sum('quantity'), total_revenue=Sum('item_total'), order_count=Count('order', distinct=True))
            .order_by('-units_sold')
        )
        most_popular_category = category_sales[0] if category_sales else None

        brand_sales = list(
            items_qs.filter(product__brand__isnull=False)
            .values('product__brand_id', 'product__brand__name')
            .annotate(units_sold=Sum('quantity'), total_revenue=Sum('item_total'), order_count=Count('order', distinct=True))
            .order_by('-total_revenue')
        )

        customer_sales = list(
            orders_qs.values('user_id', 'user__username', 'user__email', 'shipping_full_name')
            .annotate(orders_count=Count('id'), total_spent=Sum('grand_total'))
            .order_by('-total_spent')[:15]
        )

        payment_breakdown = list(
            Payment.objects.filter(order__in=all_orders_qs)
            .values('method', 'status')
            .annotate(count=Count('id'), total_amount=Sum('amount'))
            .order_by('-total_amount')
        )

        order_status_breakdown = list(
            all_orders_qs.values('status').annotate(count=Count('id'), total_amount=Sum('grand_total')).order_by('-count')
        )

        daily_sales = [
            {'date': r['d'].isoformat(), 'sales': float(r['sales'] or 0), 'orders': r['orders']}
            for r in orders_qs.annotate(d=TruncDate('created_at')).values('d').annotate(sales=Sum('grand_total'), orders=Count('id')).order_by('d')
        ]
        monthly_sales = [
            {'month': r['m'].strftime('%Y-%m'), 'sales': float(r['sales'] or 0), 'orders': r['orders']}
            for r in orders_qs.annotate(m=TruncMonth('created_at')).values('m').annotate(sales=Sum('grand_total'), orders=Count('id')).order_by('m')
        ]
        yearly_sales = [
            {'year': r['y'].strftime('%Y'), 'sales': float(r['sales'] or 0), 'orders': r['orders']}
            for r in orders_qs.annotate(y=TruncYear('created_at')).values('y').annotate(sales=Sum('grand_total'), orders=Count('id')).order_by('y')
        ]

        summary = {
            'gross_sales': round(gross_sales, 2),
            'total_revenue': round(gross_sales, 2),
            'total_refunds': round(total_refunds, 2),
            'total_discounts_given': round(total_discounts_given, 2),
            'total_gst': round(total_gst, 2),
            'total_cgst': round(total_cgst, 2),
            'total_sgst': round(total_sgst, 2),
            'total_igst': round(total_igst, 2),
            'net_revenue': round(net_revenue, 2),
            'total_orders': orders_qs.count(),
            'total_units_sold': total_units_sold,
            'average_order_value': round(avg_order_value, 2),
            'paid_orders_count': orders_qs.filter(payment_status='paid').count(),
            'inventory_valuation': round(inventory_valuation, 2),
            'total_inventory_valuation': round(inventory_valuation, 2),
            'total_stock_units': total_stock_units,
        }

        return Response({
            'range': active_range,
            'summary': summary,
            'total_revenue': summary['total_revenue'],
            'total_gst': summary['total_gst'],
            'total_cgst': summary['total_cgst'],
            'total_sgst': summary['total_sgst'],
            'total_igst': summary['total_igst'],
            'total_inventory_valuation': summary['total_inventory_valuation'],
            'paid_orders_count': summary['paid_orders_count'],
            'kpis': {
                'highest_selling_product': highest_selling_product,
                'lowest_selling_product': lowest_selling_product,
                'highest_revenue_product': highest_revenue_product,
                'most_popular_category': most_popular_category,
                'most_active_customers': customer_sales[:5],
                'total_units_sold': total_units_sold,
                'average_order_value': round(avg_order_value, 2),
                'total_discounts_given': round(total_discounts_given, 2),
                'total_refunds': round(total_refunds, 2),
            },
            'product_sales': product_sales_all[:25],
            'category_sales': category_sales,
            'brand_sales': brand_sales,
            'customer_sales': customer_sales,
            'payment_breakdown': payment_breakdown,
            'order_status_breakdown': order_status_breakdown,
            'daily_sales': daily_sales,
            'monthly_sales': monthly_sales,
            'yearly_sales': yearly_sales,
        })


class AdminReportsExportCsvView(APIView):
    permission_classes = [IsAdminOrViewer]

    def get(self, request):
        report_type = request.query_params.get('type', 'sales')
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="techbazaar_{report_type}_report.csv"'
        writer = csv.writer(response)

        if report_type == 'sales':
            writer.writerow(['Order Number', 'Date', 'Customer', 'Items Count', 'Payment Method', 'Payment Status', 'Status', 'Discount', 'GST', 'Grand Total'])
            for order in Order.objects.annotate(item_count=Count('items')).order_by('-created_at'):
                writer.writerow([
                    sanitize_csv_cell(order.order_number),
                    order.created_at.strftime('%Y-%m-%d %H:%M'),
                    sanitize_csv_cell(order.shipping_full_name),
                    order.item_count,
                    sanitize_csv_cell(order.payment_method),
                    sanitize_csv_cell(order.payment_status),
                    sanitize_csv_cell(order.status),
                    order.discount_amount,
                    order.gst_amount,
                    order.grand_total,
                ])
        elif report_type == 'products':
            writer.writerow(['Product ID', 'Product Name', 'SKU', 'Units Sold', 'Total Revenue'])
            rows = OrderItem.objects.exclude(order__status='cancelled').values(
                'product_id', 'product_name', 'product_sku'
            ).annotate(units=Sum('quantity'), rev=Sum('item_total')).order_by('-rev')
            for r in rows:
                writer.writerow([r['product_id'], sanitize_csv_cell(r['product_name']), sanitize_csv_cell(r['product_sku']), r['units'], r['rev']])
        elif report_type == 'categories':
            writer.writerow(['Category', 'Orders Count', 'Units Sold', 'Total Revenue'])
            rows = OrderItem.objects.exclude(order__status='cancelled').filter(product__category__isnull=False).values(
                'product__category__name'
            ).annotate(orders=Count('order', distinct=True), units=Sum('quantity'), rev=Sum('item_total')).order_by('-rev')
            for r in rows:
                writer.writerow([sanitize_csv_cell(r['product__category__name']), r['orders'], r['units'], r['rev']])
        elif report_type == 'customers':
            writer.writerow(['Username', 'Email', 'Customer Name', 'Orders Count', 'Total Spent'])
            rows = Order.objects.exclude(status='cancelled').values(
                'user__username', 'user__email', 'shipping_full_name'
            ).annotate(orders=Count('id'), spent=Sum('grand_total')).order_by('-spent')
            for r in rows:
                writer.writerow([sanitize_csv_cell(r['user__username']), sanitize_csv_cell(r['user__email']), sanitize_csv_cell(r['shipping_full_name']), r['orders'], r['spent']])
        elif report_type == 'inventory':
            writer.writerow(['SKU', 'Product Name', 'Brand', 'Category', 'Stock Qty', 'Min Alert', 'Purchase Price', 'Selling Price', 'Inventory Value', 'Status'])
            for p in Product.objects.select_related('brand', 'category').all().order_by('name'):
                writer.writerow([
                    sanitize_csv_cell(p.sku), sanitize_csv_cell(p.name),
                    sanitize_csv_cell(p.brand.name if p.brand else ''),
                    sanitize_csv_cell(p.category.name if p.category else ''),
                    p.stock_quantity, p.min_stock_alert, p.purchase_price,
                    p.discounted_price or p.original_price, round(p.purchase_price * p.stock_quantity, 2), sanitize_csv_cell(p.status),
                ])
        else:
            writer.writerow(['Invoice No', 'Order No', 'Date', 'Customer State', 'Is Interstate', 'Taxable Value', 'CGST', 'SGST', 'IGST', 'Total Tax', 'Grand Total'])
            for order in Order.objects.exclude(status='cancelled').order_by('-created_at'):
                writer.writerow([
                    sanitize_csv_cell(order.invoice_number or f"INV-{order.order_number}"),
                    sanitize_csv_cell(order.order_number),
                    order.created_at.strftime('%Y-%m-%d'),
                    sanitize_csv_cell(order.shipping_state),
                    'Yes' if order.is_interstate else 'No',
                    round(float(order.subtotal) / 1.18, 2),
                    order.cgst_amount, order.sgst_amount, order.igst_amount,
                    order.gst_amount, order.grand_total,
                ])
        return response


class NotificationListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        scope = request.query_params.get('scope', 'customer')
        if scope == 'admin' and request.user.is_staff:
            qs = Notification.objects.filter(audience='admin')
        else:
            qs = Notification.objects.filter(recipient=request.user, audience='customer')
        unread_count = qs.filter(is_read=False).count()
        return Response({
            'unread_count': unread_count,
            'notifications': NotificationSerializer(qs[:40], many=True).data,
        })


class NotificationMarkReadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk=None):
        if pk:
            qs = Notification.objects.filter(pk=pk)
            if not request.user.is_staff:
                qs = qs.filter(recipient=request.user)
            qs.update(is_read=True)
        else:
            scope = request.data.get('scope', 'customer')
            if scope == 'admin' and request.user.is_staff:
                Notification.objects.filter(audience='admin', is_read=False).update(is_read=True)
            else:
                Notification.objects.filter(recipient=request.user, audience='customer', is_read=False).update(is_read=True)
        return Response({'status': 'ok'})


class NewsletterSubscribeView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = (request.data.get('email') or '').strip().lower()
        if not email or '@' not in email:
            return Response({'error': 'Please provide a valid email address.'}, status=status.HTTP_400_BAD_REQUEST)
        sub, created = NewsletterSubscriber.objects.get_or_create(email=email, defaults={'is_active': True})
        if not created and not sub.is_active:
            sub.is_active = True
            sub.save(update_fields=['is_active'])
        return Response({
            'message': 'Thank you for subscribing to TechBazaar updates!',
            'already_subscribed': not created,
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class PublicReviewsView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        reviews = Review.objects.filter(status='approved').select_related('user', 'product').order_by('-rating', '-created_at')[:6]
        return Response(ReviewSerializer(reviews, many=True).data)


class ContactMessageCreateView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        import uuid
        name = (request.data.get('name') or '').strip()
        email = (request.data.get('email') or '').strip().lower()
        phone = (request.data.get('phone') or '').strip()
        subject = (request.data.get('subject') or 'Order Inquiry').strip()
        message = (request.data.get('message') or '').strip()

        if not name or not email or '@' not in email or not message:
            return Response(
                {'error': 'Name, valid email address, and message are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ticket_num = f"TKT-{uuid.uuid4().hex[:8].upper()}"
        ticket = ContactMessage.objects.create(
            ticket_number=ticket_num,
            name=name,
            email=email,
            phone=phone,
            subject=subject,
            message=message,
        )
        dispatch_notification(
            recipient=None,
            audience='admin',
            notification_type='contact_ticket',
            title=f"New Support Ticket {ticket_num}: {subject}",
            message=f"{name} ({email}) submitted a support inquiry: {message[:120]}",
            related_url='/admin',
            send_email=False,
        )
        return Response({
            'ticket_number': ticket.ticket_number,
            'message': 'Support ticket created successfully.',
            'ticket': ContactMessageSerializer(ticket).data,
        }, status=status.HTTP_201_CREATED)


class AdminContactMessageListView(generics.ListAPIView):
    permission_classes = [CanManageSupport]
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer


class AdminContactMessageDetailView(APIView):
    permission_classes = [CanManageSupport]

    def put(self, request, pk):
        try:
            ticket = ContactMessage.objects.get(pk=pk)
        except ContactMessage.DoesNotExist:
            return Response({'error': 'Ticket not found'}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get('status')
        if new_status:
            if new_status not in {'new', 'in_progress', 'resolved'}:
                return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
            ticket.status = new_status
        if 'admin_notes' in request.data:
            ticket.admin_notes = request.data.get('admin_notes', '')
        ticket.save()
        log_action(request.user, 'UPDATE_TICKET', 'Support', ticket.id, ticket.ticket_number, f"Status: {ticket.status}", request)
        return Response(ContactMessageSerializer(ticket).data)
