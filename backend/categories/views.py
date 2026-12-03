from rest_framework import generics, permissions, status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from .models import Category
from .serializers import CategorySerializer
from accounts.permissions import CanManageProducts
from accounts.audit import log_action

class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all().order_by('display_order', 'name')
    serializer_class = CategorySerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user or not self.request.user.is_staff:
            qs = qs.filter(is_active=True)
        only_parents = self.request.query_params.get('parents_only')
        if only_parents in ['true', '1', 'True']:
            qs = qs.filter(parent__isnull=True)
        return qs

    def get_permissions(self):
        if self.request.method == 'POST':
            return [CanManageProducts()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        category = serializer.save()
        log_action(self.request.user, 'CREATE', 'Categories', category.id, category.name, 'Created new category', self.request)

class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_object(self):
        identifier = self.kwargs.get('identifier')
        qs = self.get_queryset()
        if not self.request.user or not self.request.user.is_staff:
            qs = qs.filter(is_active=True)
        if str(identifier).isdigit():
            return generics.get_object_or_404(qs, id=int(identifier))
        return generics.get_object_or_404(qs, slug=identifier)

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [CanManageProducts()]
        return [permissions.AllowAny()]

    def perform_update(self, serializer):
        category = serializer.save()
        log_action(self.request.user, 'UPDATE', 'Categories', category.id, category.name, 'Updated category details', self.request)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        # Protect categories with existing products
        if instance.products.exists():
            return Response(
                {'error': f"Cannot delete '{instance.name}' because {instance.products.count()} products belong to it. Please reassign products first."},
                status=status.HTTP_400_BAD_REQUEST
            )
        log_action(request.user, 'DELETE', 'Categories', instance.id, instance.name, 'Deleted category', request)
        return super().destroy(request, *args, **kwargs)
