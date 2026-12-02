from django.contrib import admin
from .models import CustomerProfile, Address, AuditLog

@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'phone', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone')

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'city', 'state', 'postal_code', 'is_default')
    list_filter = ('is_default', 'state')

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'user', 'action', 'module', 'object_repr', 'ip_address')
    list_filter = ('module', 'action', 'timestamp')
    search_fields = ('user__username', 'object_repr', 'details')
    readonly_fields = ('user', 'action', 'module', 'object_id', 'object_repr', 'details', 'ip_address', 'timestamp')
