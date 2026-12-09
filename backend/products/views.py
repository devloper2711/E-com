import uuid
from django.db import transaction
from django.db.models import Q, Sum
from django.db.models.functions import Coalesce
from rest_framework import generics, permissions, serializers as drf_serializers, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from config.utils import validate_uploaded_image, parse_bool, parse_int
from .models import Product, ProductImage, ProductSpecification, ProductVariant
from .serializers import (
    ProductListSerializer,
    ProductDetailSerializer,
    ProductCreateUpdateSerializer,
    ProductImageSerializer,
    ProductVariantSerializer,
)
from categories.models import Category
from brands.models import Brand
from accounts.permissions import CanManageProducts
from accounts.audit import log_action


class ProductListView(generics.ListAPIView):
    serializer_class = ProductListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True, status='published').select_related(
            'brand', 'category', 'subcategory'
        ).prefetch_related('images')

        q = self.request.query_params.get('search') or self.request.query_params.get('q')
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) |
                Q(description__icontains=q) |
                Q(short_description__icontains=q) |
                Q(brand__name__icontains=q) |
                Q(category__name__icontains=q) |
                Q(model_number__icontains=q) |
                Q(sku__icontains=q)
            )

        brand = self.request.query_params.get('brand')
        if brand:
            brands = [b.strip() for b in brand.split(',') if b.strip()]
            queryset = queryset.filter(Q(brand__slug__in=brands) | Q(brand__name__in=brands))

        category = self.request.query_params.get('category')
        if category:
            categories = [c.strip() for c in category.split(',') if c.strip()]
            queryset = queryset.filter(
                Q(category__slug__in=categories) |
                Q(category__name__in=categories) |
                Q(subcategory__slug__in=categories) |
                Q(category__parent__slug__in=categories)
            )

        min_price = self.request.query_params.get('min_price')
        if min_price:
            try:
                queryset = queryset.filter(discounted_price__gte=float(min_price))
            except ValueError:
                pass

        max_price = self.request.query_params.get('max_price')
        if max_price:
            try:
                queryset = queryset.filter(discounted_price__lte=float(max_price))
            except ValueError:
                pass

        min_discount = self.request.query_params.get('discount')
        if min_discount:
            try:
                queryset = queryset.filter(discount_percentage__gte=int(min_discount))
            except ValueError:
                pass

        if self.request.query_params.get('discounted_only') in ['true', '1', 'True']:
            queryset = queryset.filter(discount_percentage__gt=0)

        min_rating = self.request.query_params.get('rating')
        if min_rating:
            try:
                queryset = queryset.filter(rating__gte=float(min_rating))
            except ValueError:
                pass

        if self.request.query_params.get('in_stock') in ['true', '1', 'True']:
            queryset = queryset.filter(stock_quantity__gt=0)

        if self.request.query_params.get('featured') in ['true', '1', 'True']:
            queryset = queryset.filter(is_featured=True)

        if self.request.query_params.get('bestseller') in ['true', '1', 'True']:
            queryset = queryset.filter(is_bestseller=True)

        if self.request.query_params.get('trending') in ['true', '1', 'True']:
            queryset = queryset.filter(is_trending=True)

        if self.request.query_params.get('new_arrival') in ['true', '1', 'True']:
            queryset = queryset.filter(is_new_arrival=True)

        if self.request.query_params.get('special_offer') in ['true', '1', 'True']:
            queryset = queryset.filter(is_special_offer=True)

        sort_by = self.request.query_params.get('sort', 'newest')
        if sort_by == 'price_low':
            queryset = queryset.order_by('discounted_price')
        elif sort_by == 'price_high':
            queryset = queryset.order_by('-discounted_price')
        elif sort_by == 'rating':
            queryset = queryset.order_by('-rating', '-review_count')
        elif sort_by == 'popularity':
            queryset = queryset.order_by('-review_count', '-rating')
        elif sort_by == 'discount':
            queryset = queryset.order_by('-discount_percentage', '-created_at')
        elif sort_by == 'best_selling':
            queryset = queryset.annotate(
                units_sold=Coalesce(Sum('orderitem__quantity'), 0)
            ).order_by('-units_sold', '-is_bestseller', '-rating')
        else:
            queryset = queryset.order_by('-created_at')

        return queryset


class ProductSuggestionsView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        q = (request.query_params.get('q') or '').strip()
        if len(q) < 2:
            return Response({'products': [], 'categories': [], 'brands': []})

        products = Product.objects.filter(
            is_active=True, status='published'
        ).filter(
            Q(name__icontains=q) | Q(brand__name__icontains=q) | Q(category__name__icontains=q) | Q(sku__icontains=q)
        ).select_related('brand', 'category').prefetch_related('images')[:7]

        cats = Category.objects.filter(is_active=True, name__icontains=q).values('id', 'name', 'slug')[:4]
        brands = Brand.objects.filter(is_active=True, name__icontains=q).values('id', 'name', 'slug')[:4]

        return Response({
            'products': [
                {
                    'id': p.id,
                    'name': p.name,
                    'slug': p.slug,
                    'brand': p.brand.name if p.brand else '',
                    'category': p.category.name if p.category else '',
                    'price': float(p.discounted_price or p.original_price),
                    'original_price': float(p.original_price),
                    'discount_percentage': p.discount_percentage,
                    'image': (
                        lambda imgs: (next((img for img in imgs if img.is_primary), None) or imgs[0]).effective_url if imgs else ''
                    )(list(p.images.all())),
                }
                for p in products
            ],
            'categories': list(cats),
            'brands': list(brands),
        })


class ProductDetailView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, identifier):
        try:
            qs = Product.objects.select_related('brand', 'category', 'subcategory').prefetch_related('images', 'specifications', 'variants')
            if not (request.user and request.user.is_authenticated and request.user.is_staff):
                qs = qs.filter(is_active=True, status='published')
            if identifier.isdigit():
                product = qs.get(pk=int(identifier))
            else:
                product = qs.get(slug=identifier)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductDetailSerializer(product, context={'request': request})
        data = serializer.data

        # Related products
        related = Product.objects.filter(
            Q(category=product.category) | Q(brand=product.brand),
            is_active=True,
            status='published',
        ).exclude(id=product.id).select_related('brand', 'category').prefetch_related('images')[:6]
        data['related_products'] = ProductListSerializer(related, many=True).data

        # Frequently Bought Together (complementary accessories / different category items in stock)
        fbt = Product.objects.filter(
            is_active=True,
            status='published',
            stock_quantity__gt=0,
        ).exclude(id=product.id).exclude(category=product.category).filter(
            Q(category__slug__icontains='accessories') |
            Q(category__slug__icontains='charging') |
            Q(is_bestseller=True)
        ).select_related('brand', 'category').prefetch_related('images').order_by('-is_bestseller', '-rating')[:3]
        data['frequently_bought_together'] = ProductListSerializer(fbt, many=True).data

        return Response(data)


class AdminProductListCreateView(APIView):
    permission_classes = [CanManageProducts]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get(self, request):
        products = Product.objects.select_related('brand', 'category', 'subcategory').prefetch_related('images', 'specifications', 'variants').all().order_by('-created_at')
        q = request.query_params.get('search')
        if q:
            products = products.filter(
                Q(name__icontains=q) |
                Q(sku__icontains=q) |
                Q(brand__name__icontains=q) |
                Q(barcode__icontains=q)
            )
        cat = request.query_params.get('category')
        if cat:
            products = products.filter(category_id=cat)
        brand = request.query_params.get('brand')
        if brand:
            products = products.filter(brand_id=brand)
        serializer = ProductDetailSerializer(products, many=True, context={'request': request})
        return Response(serializer.data)

    def post(self, request):
        serializer = ProductCreateUpdateSerializer(data=request.data)
        if serializer.is_valid():
            product = serializer.save()
            log_action(request.user, 'CREATE', 'Products', product.id, product.name, f"Created product with SKU {product.sku}", request)
            return Response(ProductDetailSerializer(product, context={'request': request}).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminProductDetailView(APIView):
    permission_classes = [CanManageProducts]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(ProductDetailSerializer(product, context={'request': request}).data)

    def put(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProductCreateUpdateSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            updated = serializer.save()
            log_action(request.user, 'UPDATE', 'Products', updated.id, updated.name, 'Updated product specifications & details', request)
            return Response(ProductDetailSerializer(updated, context={'request': request}).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        pname = product.name
        product.delete()
        log_action(request.user, 'DELETE', 'Products', pk, pname, 'Deleted product', request)
        return Response({'message': 'Product deleted successfully'}, status=status.HTTP_204_NO_CONTENT)


class AdminProductDuplicateView(APIView):
    permission_classes = [CanManageProducts]

    def post(self, request, pk):
        try:
            orig = Product.objects.prefetch_related('images', 'specifications').get(pk=pk)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        new_sku = f"{orig.sku[:70]}-COPY-{uuid.uuid4().hex[:4].upper()}"
        clone = Product.objects.create(
            name=f"{orig.name} (Copy)",
            brand=orig.brand,
            category=orig.category,
            subcategory=orig.subcategory,
            model_number=orig.model_number,
            sku=new_sku,
            barcode='',
            hsn_code=orig.hsn_code,
            short_description=orig.short_description,
            description=orig.description,
            purchase_price=orig.purchase_price,
            original_price=orig.original_price,
            discount_type=orig.discount_type,
            discount_value=orig.discount_value,
            discount_percentage=orig.discount_percentage,
            discounted_price=orig.discounted_price,
            gst_rate=orig.gst_rate,
            tax_inclusive=orig.tax_inclusive,
            color=orig.color,
            weight=orig.weight,
            dimensions=orig.dimensions,
            warranty=orig.warranty,
            stock_quantity=orig.stock_quantity,
            min_stock_alert=orig.min_stock_alert,
            is_featured=False,
            is_bestseller=False,
            is_trending=False,
            is_new_arrival=orig.is_new_arrival,
            is_special_offer=False,
            status='draft',
            is_active=True,
        )
        for img in orig.images.all():
            ProductImage.objects.create(
                product=clone,
                image_url=img.image_url,
                image_file=img.image_file,
                alt_text=img.alt_text,
                display_order=img.display_order,
                is_primary=img.is_primary,
            )
        for spec in orig.specifications.all():
            ProductSpecification.objects.create(product=clone, key=spec.key, value=spec.value)

        log_action(request.user, 'DUPLICATE', 'Products', clone.id, clone.name, f"Duplicated from #{orig.id}", request)
        return Response(ProductDetailSerializer(clone, context={'request': request}).data, status=status.HTTP_201_CREATED)


class AdminProductToggleActiveView(APIView):
    permission_classes = [CanManageProducts]

    def post(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        product.is_active = not product.is_active
        product.status = 'published' if product.is_active else 'archived'
        product.save(update_fields=['is_active', 'status'])
        log_action(request.user, 'TOGGLE_ACTIVE', 'Products', product.id, product.name, f"Active: {product.is_active}", request)
        return Response(ProductDetailSerializer(product, context={'request': request}).data)


class ProductImageUploadView(APIView):
    permission_classes = [CanManageProducts]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        image_file = request.FILES.get('image_file')
        image_url = request.data.get('image_url', '')
        alt_text = request.data.get('alt_text', product.name)
        try:
            display_order = parse_int(request.data.get('display_order', product.images.count()), 'display_order', min_val=0)
        except ValueError as exc:
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        is_primary = parse_bool(request.data.get('is_primary', False), default=False)

        if not image_file and not image_url:
            return Response({'error': 'Please provide either an image_file upload or an image_url'}, status=status.HTTP_400_BAD_REQUEST)

        if image_file:
            try:
                validate_uploaded_image(image_file)
            except drf_serializers.ValidationError as exc:
                detail = exc.detail[0] if isinstance(exc.detail, list) else exc.detail
                return Response({'error': str(detail)}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            has_images = product.images.exists()
            if is_primary:
                product.images.update(is_primary=False)

            img = ProductImage.objects.create(
                product=product,
                image_file=image_file,
                image_url=image_url if not image_file else '',
                alt_text=alt_text,
                display_order=display_order,
                is_primary=is_primary or (not has_images),
            )

        log_action(request.user, 'UPLOAD_IMAGE', 'Products', product.id, product.name, f"Added image ID {img.id}", request)
        return Response(ProductImageSerializer(img).data, status=status.HTTP_201_CREATED)


class ProductImageDetailView(APIView):
    permission_classes = [CanManageProducts]

    def delete(self, request, pk, img_id):
        try:
            img = ProductImage.objects.get(pk=img_id, product_id=pk)
            img.delete()
            log_action(request.user, 'DELETE_IMAGE', 'Products', pk, f"Image {img_id}", 'Deleted product image', request)
            return Response({'message': 'Image deleted successfully'}, status=status.HTTP_204_NO_CONTENT)
        except ProductImage.DoesNotExist:
            return Response({'error': 'Image not found'}, status=status.HTTP_404_NOT_FOUND)

    def put(self, request, pk, img_id):
        try:
            img = ProductImage.objects.get(pk=img_id, product_id=pk)
        except ProductImage.DoesNotExist:
            return Response({'error': 'Image not found'}, status=status.HTTP_404_NOT_FOUND)

        raw_is_primary = request.data.get('is_primary')
        display_order = request.data.get('display_order')
        alt_text = request.data.get('alt_text')

        if raw_is_primary is not None:
            parsed_primary = parse_bool(raw_is_primary, default=None)
            if parsed_primary is None:
                return Response({'error': 'Invalid boolean for is_primary.'}, status=status.HTTP_400_BAD_REQUEST)
            if parsed_primary:
                ProductImage.objects.filter(product_id=pk).update(is_primary=False)
            img.is_primary = parsed_primary

        if display_order is not None:
            try:
                img.display_order = parse_int(display_order, 'display_order', min_val=0)
            except ValueError as exc:
                return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if alt_text is not None:
            img.alt_text = alt_text

        img.save()
        return Response(ProductImageSerializer(img).data)


class ProductVariantListCreateView(APIView):
    permission_classes = [CanManageProducts]

    def get(self, request, pk):
        variants = ProductVariant.objects.filter(product_id=pk)
        return Response(ProductVariantSerializer(variants, many=True).data)

    def post(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductVariantSerializer(data=request.data)
        if serializer.is_valid():
            variant = serializer.save(product=product)
            log_action(request.user, 'CREATE_VARIANT', 'Products', product.id, variant.name, f"SKU {variant.sku}", request)
            return Response(ProductVariantSerializer(variant).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductVariantDetailView(APIView):
    permission_classes = [CanManageProducts]

    def put(self, request, pk, var_id):
        try:
            variant = ProductVariant.objects.get(pk=var_id, product_id=pk)
        except ProductVariant.DoesNotExist:
            return Response({'error': 'Variant not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProductVariantSerializer(variant, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, var_id):
        try:
            variant = ProductVariant.objects.get(pk=var_id, product_id=pk)
            variant.delete()
            return Response({'message': 'Variant deleted'}, status=status.HTTP_204_NO_CONTENT)
        except ProductVariant.DoesNotExist:
            return Response({'error': 'Variant not found'}, status=status.HTTP_404_NOT_FOUND)
