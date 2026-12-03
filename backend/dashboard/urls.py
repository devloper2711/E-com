from django.urls import path
from .views import (
    AdminDashboardStatsView,
    HomepageBannerListCreateView,
    HomepageBannerDetailView,
    WebsiteSettingView,
    AdminReportsView,
    AdminReportsExportCsvView,
    NotificationListView,
    NotificationMarkReadView,
    NewsletterSubscribeView,
    PublicReviewsView,
    ContactMessageCreateView,
    AdminContactMessageListView,
    AdminContactMessageDetailView,
)

urlpatterns = [
    path('stats/', AdminDashboardStatsView.as_view(), name='admin_dashboard_stats'),
    path('banners/', HomepageBannerListCreateView.as_view(), name='homepage_banners'),
    path('banners/<int:pk>/', HomepageBannerDetailView.as_view(), name='homepage_banner_detail'),
    path('settings/', WebsiteSettingView.as_view(), name='website_settings'),
    path('reports/', AdminReportsView.as_view(), name='admin_reports'),
    path('reports/export/', AdminReportsExportCsvView.as_view(), name='admin_reports_export_csv'),
    path('notifications/', NotificationListView.as_view(), name='notifications_list'),
    path('notifications/read-all/', NotificationMarkReadView.as_view(), name='notifications_mark_all_read'),
    path('notifications/<int:pk>/read/', NotificationMarkReadView.as_view(), name='notifications_mark_read'),
    path('newsletter/', NewsletterSubscribeView.as_view(), name='newsletter_subscribe'),
    path('reviews/public/', PublicReviewsView.as_view(), name='public_reviews'),
    path('contact/', ContactMessageCreateView.as_view(), name='contact_create'),
    path('admin/contact/', AdminContactMessageListView.as_view(), name='admin_contact_list'),
    path('admin/contact/<int:pk>/', AdminContactMessageDetailView.as_view(), name='admin_contact_detail'),
]
