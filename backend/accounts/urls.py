from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    CustomTokenObtainPairView,
    RegisterView,
    GoogleConfigView,
    GoogleAuthView,
    GoogleCompleteProfileView,
    ChangePasswordView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    UserProfileView,
    RecentlyViewedView,
    AddressListCreateView,
    AddressDetailView,
    AdminCustomerListView,
    AdminCustomerDetailView,
    AdminAuditLogListView,
)

urlpatterns = [
    path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('register/', RegisterView.as_view(), name='register'),
    path('google/config/', GoogleConfigView.as_view(), name='google_config'),
    path('google/', GoogleAuthView.as_view(), name='google_auth'),
    path('google/complete/', GoogleCompleteProfileView.as_view(), name='google_complete_profile'),
    path('change-password/', ChangePasswordView.as_view(), name='change_password'),
    path('password-reset/', PasswordResetRequestView.as_view(), name='password_reset'),
    path('password-reset/confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('recently-viewed/', RecentlyViewedView.as_view(), name='recently_viewed'),
    path('addresses/', AddressListCreateView.as_view(), name='addresses'),
    path('addresses/<int:pk>/', AddressDetailView.as_view(), name='address_detail'),
    path('admin/customers/', AdminCustomerListView.as_view(), name='admin_customers'),
    path('admin/customers/<int:pk>/', AdminCustomerDetailView.as_view(), name='admin_customer_detail'),
    path('admin/audit-logs/', AdminAuditLogListView.as_view(), name='admin_audit_logs'),
]
