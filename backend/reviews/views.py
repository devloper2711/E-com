from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, generics
from django.db.models import Avg
from .models import Review
from .serializers import ReviewSerializer
from products.models import Product
from orders.models import Order
from accounts.permissions import CanManageSupport
from accounts.audit import log_action


def _recalculate_product_rating(product):
    approved = Review.objects.filter(product=product, status='approved')
    agg = approved.aggregate(avg_rating=Avg('rating'))
    count = approved.count()
    product.rating = round(agg['avg_rating'], 1) if agg['avg_rating'] is not None else 0.0
    product.review_count = count
    product.save(update_fields=['rating', 'review_count'])


class ProductReviewListView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, product_id):
        reviews = Review.objects.filter(product_id=product_id, status='approved').select_related('user')
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)


class CreateReviewView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, product_id):
        try:
            product = Product.objects.get(pk=product_id)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        try:
            rating = int(request.data.get('rating', 5))
        except (TypeError, ValueError):
            return Response({'error': 'Rating must be an integer between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)

        if rating < 1 or rating > 5:
            return Response({'error': 'Rating must be between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)

        title = (request.data.get('title') or '').strip()
        comment = (request.data.get('comment') or '').strip()
        if not comment:
            return Response({'error': 'Review comment is required'}, status=status.HTTP_400_BAD_REQUEST)

        verified_purchase = Order.objects.filter(
            user=request.user,
            items__product=product,
        ).exclude(status='cancelled').exists()

        review, _ = Review.objects.update_or_create(
            product=product,
            user=request.user,
            defaults={
                'rating': rating,
                'title': title,
                'comment': comment,
                'status': 'approved',
                'is_verified_purchase': verified_purchase,
            }
        )

        _recalculate_product_rating(product)
        log_action(request.user, 'CREATE_REVIEW', 'Reviews', review.id, product.name, f"{rating} stars", request)
        return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)


class ReviewDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request, pk):
        try:
            review = Review.objects.select_related('product').get(pk=pk, user=request.user)
        except Review.DoesNotExist:
            return Response({'error': 'Review not found'}, status=status.HTTP_404_NOT_FOUND)

        if 'rating' in request.data:
            try:
                rating = int(request.data.get('rating'))
            except (TypeError, ValueError):
                return Response({'error': 'Rating must be an integer between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)
            if rating < 1 or rating > 5:
                return Response({'error': 'Rating must be between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)
            review.rating = rating

        if 'title' in request.data:
            review.title = (request.data.get('title') or '').strip()

        if 'comment' in request.data:
            comment = (request.data.get('comment') or '').strip()
            if not comment:
                return Response({'error': 'Review comment is required'}, status=status.HTTP_400_BAD_REQUEST)
            review.comment = comment

        review.save()
        _recalculate_product_rating(review.product)
        log_action(request.user, 'UPDATE_REVIEW', 'Reviews', review.id, review.product.name, f"{review.rating} stars", request)
        return Response(ReviewSerializer(review).data)

    def patch(self, request, pk):
        return self.put(request, pk)

    def delete(self, request, pk):
        try:
            review = Review.objects.select_related('product').get(pk=pk, user=request.user)
        except Review.DoesNotExist:
            return Response({'error': 'Review not found'}, status=status.HTTP_404_NOT_FOUND)

        product = review.product
        review_id = review.id
        review.delete()
        _recalculate_product_rating(product)
        log_action(request.user, 'DELETE_REVIEW', 'Reviews', review_id, product.name, 'Customer deleted own review', request)
        return Response({'message': 'Review deleted successfully'}, status=status.HTTP_204_NO_CONTENT)


class AdminReviewListView(generics.ListAPIView):
    permission_classes = [CanManageSupport]
    queryset = Review.objects.select_related('product', 'user').all().order_by('-created_at')
    serializer_class = ReviewSerializer


class AdminReviewStatusUpdateView(APIView):
    permission_classes = [CanManageSupport]

    def put(self, request, pk):
        try:
            review = Review.objects.select_related('product').get(pk=pk)
        except Review.DoesNotExist:
            return Response({'error': 'Review not found'}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get('status')
        if new_status in ['pending', 'approved', 'rejected']:
            review.status = new_status
            review.save()
            _recalculate_product_rating(review.product)
            log_action(request.user, 'MODERATE_REVIEW', 'Reviews', review.id, review.product.name, f"Status set to {new_status}", request)
            return Response(ReviewSerializer(review).data)
        return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            review = Review.objects.select_related('product').get(pk=pk)
            product = review.product
            review.delete()
            _recalculate_product_rating(product)
            log_action(request.user, 'ADMIN_DELETE_REVIEW', 'Reviews', pk, product.name, 'Admin deleted review', request)
            return Response({'message': 'Review deleted'}, status=status.HTTP_204_NO_CONTENT)
        except Review.DoesNotExist:
            return Response({'error': 'Review not found'}, status=status.HTTP_404_NOT_FOUND)
