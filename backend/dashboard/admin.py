from django.contrib import admin
from .models import HomepageBanner, WebsiteSetting

@admin.register(HomepageBanner)
class HomepageBannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'display_order', 'button_text', 'button_link', 'is_active', 'created_at')
    list_filter = ('is_active',)

@admin.register(WebsiteSetting)
class WebsiteSettingAdmin(admin.ModelAdmin):
    list_display = ('site_name', 'contact_email', 'contact_phone', 'updated_at')
