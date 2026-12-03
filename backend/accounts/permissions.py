from rest_framework import permissions

def get_user_role(user):
    if not user or not user.is_authenticated:
        return None
    if user.is_superuser:
        return 'super_admin'
    if hasattr(user, 'profile'):
        return user.profile.role
    return 'customer'

class IsSuperAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.is_superuser or get_user_role(request.user) == 'super_admin'

class CanManageProducts(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        role = get_user_role(request.user)
        if request.method in permissions.SAFE_METHODS:
            return role in ['super_admin', 'product_manager', 'inventory_manager', 'viewer'] or request.user.is_superuser
        return role in ['super_admin', 'product_manager'] or request.user.is_superuser

class CanManageInventory(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        role = get_user_role(request.user)
        if request.method in permissions.SAFE_METHODS:
            return role in ['super_admin', 'inventory_manager', 'product_manager', 'viewer'] or request.user.is_superuser
        return role in ['super_admin', 'inventory_manager', 'product_manager'] or request.user.is_superuser

class CanManageOrders(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        role = get_user_role(request.user)
        return role in ['super_admin', 'order_manager', 'customer_support'] or request.user.is_superuser

class CanManageSupport(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        role = get_user_role(request.user)
        return role in ['super_admin', 'customer_support'] or request.user.is_superuser

class CanManageMarketing(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        role = get_user_role(request.user)
        return role in ['super_admin', 'marketing_manager'] or request.user.is_superuser

class IsAdminOrViewer(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser or request.user.is_staff:
            return True
        role = get_user_role(request.user)
        return role in [
            'super_admin', 'product_manager', 'inventory_manager',
            'order_manager', 'customer_support', 'marketing_manager', 'viewer'
        ]
