from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, generics
from django.db.models import Avg
from .models import Review
from .serializers import ReviewSerializer
from products.models import Product
from accounts.permissions import CanManageSupport
from accounts.audit import log_action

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

        rating = int(request.data.get('rating', 5))
        if rating < 1 or rating > 5:
            return Response({'error': 'Rating must be between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)

        title = request.data.get('title', '')
        comment = request.data.get('comment', '')
        if not comment:
            return Response({'error': 'Review comment is required'}, status=status.HTTP_400_BAD_REQUEST)

        review, created = Review.objects.update_or_create(
            product=product,
            user=request.user,
            defaults={'rating': rating, 'title': title, 'comment': comment, 'status': 'approved'}
        )

        # Recalculate average rating of approved reviews
        agg = Review.objects.filter(product=product, status='approved').aggregate(avg_rating=Avg('rating'))
        count = Review.objects.filter(product=product, status='approved').count()
        if agg['avg_rating']:
            product.rating = round(agg['avg_rating'], 1)
        product.review_count = count
        product.save(update_fields=['rating', 'review_count'])

        log_action(request.user, 'CREATE_REVIEW', 'Reviews', review.id, product.name, f"{rating} stars", request)
        return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)

class AdminReviewListView(generics.ListAPIView):
    permission_classes = [CanManageSupport]
    queryset = Review.objects.select_related('product', 'user').all().order_by('-created_at')
    serializer_class = ReviewSerializer

class AdminReviewStatusUpdateView(APIView):
    permission_classes = [CanManageSupport]

    def put(self, request, pk):
        try:
            review = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response({'error': 'Review not found'}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get('status')
        if new_status in ['pending', 'approved', 'rejected']:
            review.status = new_status
            review.save()
            log_action(request.user, 'MODERATE_REVIEW', 'Reviews', review.id, review.product.name, f"Status set to {new_status}", request)
            return Response(ReviewSerializer(review).data)
        return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            review = Review.objects.get(pk=pk)
            review.delete()
            return Response({'message': 'Review deleted'}, status=status.HTTP_204_NO_CONTENT)
        except Review.DoesNotExist:
            return Response({'error': 'Review not found'}, status=status.HTTP_404_NOT_FOUND)
