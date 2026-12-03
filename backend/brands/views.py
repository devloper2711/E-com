from rest_framework import generics, permissions, status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from .models import Brand
from .serializers import BrandSerializer
from accounts.permissions import CanManageProducts
from accounts.audit import log_action

class BrandListCreateView(generics.ListCreateAPIView):
    queryset = Brand.objects.all().order_by('display_order', 'name')
    serializer_class = BrandSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user or not self.request.user.is_staff:
            qs = qs.filter(is_active=True)
        return qs

    def get_permissions(self):
        if self.request.method == 'POST':
            return [CanManageProducts()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        brand = serializer.save()
        log_action(self.request.user, 'CREATE', 'Brands', brand.id, brand.name, 'Created new brand', self.request)

class BrandDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer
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
        brand = serializer.save()
        log_action(self.request.user, 'UPDATE', 'Brands', brand.id, brand.name, 'Updated brand', self.request)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.products.exists():
            return Response(
                {'error': f"Cannot delete brand '{instance.name}' because {instance.products.count()} products belong to it."},
                status=status.HTTP_400_BAD_REQUEST
            )
        log_action(request.user, 'DELETE', 'Brands', instance.id, instance.name, 'Deleted brand', request)
        return super().destroy(request, *args, **kwargs)
