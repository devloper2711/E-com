from django.db import models
from django.contrib.auth.models import User

class HomepageBanner(models.Model):
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=255, blank=True, default='')
    image_url = models.TextField(blank=True, default='')
    image_file = models.FileField(upload_to='banners/', null=True, blank=True)
    mobile_image_url = models.TextField(blank=True, default='')
    button_text = models.CharField(max_length=50, default='Shop Now')
    button_link = models.CharField(max_length=200, default='/products')
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    start_date = models.DateTimeField(null=True, blank=True)
    expiry_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', '-created_at']

    @property
    def effective_image(self):
        if self.image_file:
            return self.image_file.url
        return self.image_url

    def __str__(self):
        return self.title

class WebsiteSetting(models.Model):
    site_name = models.CharField(max_length=100, default='TechBazaar')
    site_tagline = models.CharField(max_length=200, default='SHOP • TECH • MORE')
    contact_email = models.EmailField(default='support@techbazaar.in')
    contact_phone = models.CharField(max_length=50, default='+91 80 4912 7000')
    business_address = models.TextField(default='TechBazaar Towers, 4th Cross, Koramangala 5th Block, Bengaluru, Karnataka 560095')
    gstin = models.CharField(max_length=30, default='29AABCT1337M1Z5')
    pan_number = models.CharField(max_length=20, default='AABCT1337M')
    company_legal_name = models.CharField(max_length=150, default='TechBazaar Retail Private Limited')
    store_state = models.CharField(max_length=100, default='Karnataka')
    razorpay_key_id = models.CharField(max_length=100, blank=True, default='')
    razorpay_key_secret = models.CharField(max_length=100, blank=True, default='')
    razorpay_enabled = models.BooleanField(default=False)
    stripe_publishable_key = models.CharField(max_length=200, blank=True, default='')
    stripe_enabled = models.BooleanField(default=False)
    cod_enabled = models.BooleanField(default=True)
    google_client_id = models.CharField(max_length=255, blank=True, default='')
    shiprocket_enabled = models.BooleanField(default=True)
    shipping_partner_name = models.CharField(max_length=100, default='BlueDart & Delhivery Express')
    currency_symbol = models.CharField(max_length=10, default='₹')
    free_shipping_threshold = models.DecimalField(max_digits=10, decimal_places=2, default=499.00)
    standard_shipping_rate = models.DecimalField(max_digits=10, decimal_places=2, default=49.00)
    gst_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=18.00)
    return_window_days = models.PositiveIntegerField(default=7)
    return_policy = models.TextField(default='7 days replacement policy for damaged or defective products.')
    privacy_policy = models.TextField(default='We protect and isolate all customer data in accordance with modern standards.')
    terms_conditions = models.TextField(default='Standard e-commerce terms apply.')
    social_facebook = models.CharField(max_length=200, blank=True, default='https://facebook.com')
    social_twitter = models.CharField(max_length=200, blank=True, default='https://twitter.com')
    social_instagram = models.CharField(max_length=200, blank=True, default='https://instagram.com')
    social_youtube = models.CharField(max_length=200, blank=True, default='https://youtube.com')
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.site_name} Settings"


class Notification(models.Model):
    AUDIENCE_CHOICES = (
        ('customer', 'Customer'),
        ('admin', 'Admin'),
    )

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default='customer', db_index=True)
    notification_type = models.CharField(max_length=50, db_index=True)
    title = models.CharField(max_length=200)
    message = models.TextField()
    related_url = models.CharField(max_length=255, blank=True, default='')
    is_read = models.BooleanField(default=False, db_index=True)
    email_sent = models.BooleanField(default=False)
    email_status = models.CharField(max_length=50, default='not_configured')
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.audience}] {self.title}"


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-subscribed_at']

    def __str__(self):
        return self.email


class ContactMessage(models.Model):
    STATUS_CHOICES = (
        ('new', 'New'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    )

    ticket_number = models.CharField(max_length=32, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True, default='')
    subject = models.CharField(max_length=150, default='Order Inquiry')
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', db_index=True)
    admin_notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.ticket_number} - {self.subject} ({self.email})"
