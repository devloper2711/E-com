from rest_framework import serializers
from .models import HomepageBanner, WebsiteSetting, Notification, NewsletterSubscriber, ContactMessage
from config.utils import validate_uploaded_image


class HomepageBannerSerializer(serializers.ModelSerializer):
    image = serializers.CharField(source='effective_image', read_only=True)

    class Meta:
        model = HomepageBanner
        fields = [
            'id', 'title', 'subtitle', 'image_url', 'image_file', 'image',
            'mobile_image_url', 'button_text', 'button_link',
            'display_order', 'is_active', 'start_date', 'expiry_date', 'created_at',
        ]

    def validate_image_file(self, value):
        return validate_uploaded_image(value)


class WebsiteSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebsiteSetting
        fields = '__all__'


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            'id', 'audience', 'notification_type', 'title', 'message',
            'related_url', 'is_read', 'email_sent', 'email_status', 'created_at',
        ]


class NewsletterSubscriberSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewsletterSubscriber
        fields = ['id', 'email', 'is_active', 'subscribed_at']


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = [
            'id', 'ticket_number', 'name', 'email', 'phone', 'subject',
            'message', 'status', 'admin_notes', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'ticket_number', 'created_at', 'updated_at']
