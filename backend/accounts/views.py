import json
import urllib.request
import urllib.parse
import urllib.error
import uuid
import jwt
from datetime import datetime, timedelta, timezone as dt_timezone
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import validate_email
from django.db.models import Sum, Count, Q
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from rest_framework import status, permissions, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer

from .authentication import get_password_version, issue_tokens_for_user
from .models import CustomerProfile, Address, AuditLog, RecentlyViewed, ROLE_CHOICES
from .serializers import UserSerializer, RegisterSerializer, AddressSerializer, AuditLogSerializer
from .permissions import IsSuperAdminUser, IsAdminOrViewer
from .audit import log_action
from config.utils import parse_bool
from dashboard.models import WebsiteSetting
from dashboard.notifications import dispatch_notification, is_email_configured
from products.models import Product
from products.serializers import ProductListSerializer
from orders.models import Order
from orders.serializers import OrderSerializer


def _get_google_client_id():
    env_id = getattr(settings, 'GOOGLE_OAUTH_CLIENT_ID', '').strip()
    if env_id:
        return env_id
    setting = WebsiteSetting.objects.first()
    if setting and setting.google_client_id:
        return setting.google_client_id.strip()
    return ''


def _verify_google_id_token(id_token, expected_client_id):
    """Verify Google Identity ID token using Google's tokeninfo endpoint."""
    url = f"https://oauth2.googleapis.com/tokeninfo?id_token={urllib.parse.quote(id_token)}"
    req = urllib.request.Request(url, headers={'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=10) as resp:
        payload = json.loads(resp.read().decode('utf-8'))

    if payload.get('aud') != expected_client_id:
        raise ValueError('Google token audience mismatch.')
    if payload.get('iss') not in ('accounts.google.com', 'https://accounts.google.com'):
        raise ValueError('Invalid Google token issuer.')
    if str(payload.get('email_verified', '')).lower() != 'true':
        raise ValueError('Google account email is not verified.')
    return payload


def _issue_onboarding_token(user_id):
    payload = {
        'user_id': user_id,
        'purpose': 'google_onboarding',
        'exp': datetime.now(dt_timezone.utc) + timedelta(minutes=30),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['pwd_ver'] = get_password_version(user)
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        profile, _ = CustomerProfile.objects.get_or_create(user=self.user)
        if self.user.is_superuser and profile.role != 'super_admin':
            profile.role = 'super_admin'
            profile.save()
        data['user'] = UserSerializer(self.user).data
        data['must_change_password'] = bool(profile.must_change_password)
        return data


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    throttle_scope = 'auth'


class CustomTokenRefreshSerializer(TokenRefreshSerializer):
    def validate(self, attrs):
        refresh = RefreshToken(attrs['refresh'])
        user_id = refresh.get('user_id')
        user = User.objects.filter(pk=user_id, is_active=True).first()
        if not user:
            raise InvalidToken('User account is unavailable.')
        token_pwd_ver = refresh.get('pwd_ver')
        current_pwd_ver = get_password_version(user)
        if token_pwd_ver and token_pwd_ver != current_pwd_ver:
            raise InvalidToken('Refresh token invalidated after password change. Please sign in again.')

        data = super().validate(attrs)
        refreshed = RefreshToken(data.get('refresh', attrs['refresh']))
        access = refreshed.access_token
        access['pwd_ver'] = current_pwd_ver
        data['access'] = str(access)
        return data


class CustomTokenRefreshView(TokenRefreshView):
    serializer_class = CustomTokenRefreshSerializer
    throttle_scope = 'auth'


class LogoutView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        if request.user and request.user.is_authenticated:
            log_action(request.user, 'LOGOUT', 'Accounts', request.user.id, request.user.username, 'User signed out', request)
        return Response({'message': 'Logged out successfully.'}, status=status.HTTP_200_OK)


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_scope = 'auth'

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh, access = issue_tokens_for_user(user)
            log_action(user, 'REGISTER', 'Accounts', user.id, user.username, 'New customer registration', request)
            dispatch_notification(
                recipient=user,
                audience='customer',
                notification_type='registration',
                title='Welcome to TechBazaar!',
                message=f"Hello {user.first_name or user.username}, your TechBazaar account has been created successfully.",
                related_url='/profile',
            )
            dispatch_notification(
                recipient=None,
                audience='admin',
                notification_type='new_customer',
                title='New Customer Registered',
                message=f"New customer {user.username} ({user.email or 'No email'}) joined TechBazaar.",
                related_url='/admin',
                send_email=False,
            )
            return Response({
                'user': UserSerializer(user).data,
                'access': str(access),
                'refresh': str(refresh),
                'message': 'Registration successful'
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class GoogleConfigView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        client_id = _get_google_client_id()
        return Response({
            'google_client_id': client_id,
            'enabled': bool(client_id),
        })


class GoogleAuthView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        credential = request.data.get('credential') or request.data.get('id_token')
        if not credential:
            return Response({'error': 'Google identity token is required.'}, status=status.HTTP_400_BAD_REQUEST)

        client_id = _get_google_client_id()
        if not client_id:
            return Response({
                'error': 'Google OAuth Client ID is not configured on this server. Set GOOGLE_OAUTH_CLIENT_ID in backend environment or Store Settings.',
                'google_configured': False,
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        try:
            g_data = _verify_google_id_token(credential, client_id)
        except (ValueError, urllib.error.URLError, json.JSONDecodeError) as exc:
            return Response({'error': f'Google token verification failed: {exc}'}, status=status.HTTP_401_UNAUTHORIZED)

        google_sub = g_data.get('sub', '')
        email = (g_data.get('email') or '').strip().lower()
        first_name = g_data.get('given_name', '')
        last_name = g_data.get('family_name', '')
        avatar = g_data.get('picture', '')

        if not email or not google_sub:
            return Response({'error': 'Google account did not return a verified email.'}, status=status.HTTP_400_BAD_REQUEST)

        profile = CustomerProfile.objects.filter(google_sub=google_sub).select_related('user').first()
        user = profile.user if profile else User.objects.filter(email__iexact=email).first()

        if user:
            profile, _ = CustomerProfile.objects.get_or_create(user=user)
            if not profile.google_sub:
                profile.google_sub = google_sub
            if avatar and not profile.avatar:
                profile.avatar = avatar
            profile.save()

            if not user.is_active:
                return Response({'error': 'Your account has been deactivated. Contact support.'}, status=status.HTTP_403_FORBIDDEN)

            if not profile.is_profile_complete:
                onboarding_token = _issue_onboarding_token(user.id)
                return Response({
                    'needs_profile_completion': True,
                    'onboarding_token': onboarding_token,
                    'google_profile': {
                        'email': user.email,
                        'first_name': user.first_name or first_name,
                        'last_name': user.last_name or last_name,
                        'avatar': profile.avatar or avatar,
                        'username': user.username,
                    },
                }, status=status.HTTP_200_OK)

            refresh, access = issue_tokens_for_user(user)
            log_action(user, 'GOOGLE_LOGIN', 'Accounts', user.id, user.username, 'Returning customer signed in via Google', request)
            return Response({
                'needs_profile_completion': False,
                'user': UserSerializer(user).data,
                'access': str(access),
                'refresh': str(refresh),
                'must_change_password': bool(profile.must_change_password),
            }, status=status.HTTP_200_OK)

        # First-time Google visitor: create incomplete user record and require profile + application password completion
        base_username = (email.split('@')[0] or 'customer').replace(' ', '_')[:24]
        candidate = base_username
        while User.objects.filter(username__iexact=candidate).exists():
            candidate = f"{base_username[:18]}_{uuid.uuid4().hex[:5]}"

        user = User(
            username=candidate,
            email=email,
            first_name=first_name,
            last_name=last_name,
        )
        user.set_unusable_password()
        user.save()

        CustomerProfile.objects.create(
            user=user,
            avatar=avatar,
            role='customer',
            google_sub=google_sub,
            is_profile_complete=False,
            must_change_password=False,
        )

        onboarding_token = _issue_onboarding_token(user.id)
        log_action(user, 'GOOGLE_FIRST_VISIT', 'Accounts', user.id, user.username, 'First-time Google user awaiting profile completion', request)
        return Response({
            'needs_profile_completion': True,
            'onboarding_token': onboarding_token,
            'google_profile': {
                'email': email,
                'first_name': first_name,
                'last_name': last_name,
                'avatar': avatar,
                'username': candidate,
            },
        }, status=status.HTTP_200_OK)


class GoogleCompleteProfileView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        onboarding_token = request.data.get('onboarding_token')
        if not onboarding_token:
            return Response({'error': 'Onboarding token is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            decoded = jwt.decode(onboarding_token, settings.SECRET_KEY, algorithms=['HS256'])
            if decoded.get('purpose') != 'google_onboarding':
                raise ValueError('Invalid token purpose')
            user = User.objects.get(pk=decoded['user_id'])
        except Exception:
            return Response({'error': 'Onboarding session expired or invalid. Please sign in with Google again.'}, status=status.HTTP_401_UNAUTHORIZED)

        password = request.data.get('password', '')
        phone = request.data.get('phone', '').strip()
        first_name = request.data.get('first_name', user.first_name).strip()
        last_name = request.data.get('last_name', user.last_name).strip()
        username = request.data.get('username', '').strip()

        if not password or len(password) < 6:
            return Response({'error': 'Please set an application password of at least 6 characters.'}, status=status.HTTP_400_BAD_REQUEST)
        if not phone:
            return Response({'error': 'Phone number is required to complete your profile.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            validate_password(password, user=user)
        except DjangoValidationError as exc:
            return Response({'error': ' '.join(exc.messages)}, status=status.HTTP_400_BAD_REQUEST)

        if username and username != user.username:
            if User.objects.filter(username__iexact=username).exclude(pk=user.pk).exists():
                return Response({'error': 'That username is already taken.'}, status=status.HTTP_400_BAD_REQUEST)
            user.username = username

        user.first_name = first_name
        user.last_name = last_name
        user.set_password(password)
        user.save()

        profile, _ = CustomerProfile.objects.get_or_create(user=user)
        profile.phone = phone
        profile.is_profile_complete = True
        profile.save()

        refresh, access = issue_tokens_for_user(user)
        log_action(user, 'GOOGLE_PROFILE_COMPLETE', 'Accounts', user.id, user.username, 'Completed Google onboarding profile & app password', request)
        dispatch_notification(
            recipient=user,
            audience='customer',
            notification_type='registration',
            title='Welcome to TechBazaar!',
            message=f"Hello {user.first_name or user.username}, your profile is complete and your TechBazaar account is ready.",
            related_url='/profile',
        )
        dispatch_notification(
            recipient=None,
            audience='admin',
            notification_type='new_customer',
            title='New Google Customer Onboarded',
            message=f"Customer {user.username} ({user.email}) completed registration via Google Sign-In.",
            related_url='/admin',
            send_email=False,
        )

        return Response({
            'user': UserSerializer(user).data,
            'access': str(access),
            'refresh': str(refresh),
            'message': 'Profile completed successfully!',
        }, status=status.HTTP_200_OK)


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        current_password = request.data.get('current_password', '')
        new_password = request.data.get('new_password', '')
        confirm_password = request.data.get('confirm_password', '')

        if not current_password or not new_password or not confirm_password:
            return Response({'error': 'Current password, new password, and confirm password are required.'}, status=status.HTTP_400_BAD_REQUEST)

        if new_password != confirm_password:
            return Response({'error': 'New password and confirm password do not match.'}, status=status.HTTP_400_BAD_REQUEST)

        if not user.check_password(current_password):
            return Response({'error': 'Current password is incorrect.'}, status=status.HTTP_400_BAD_REQUEST)

        if current_password == new_password:
            return Response({'error': 'New password must be different from your temporary or current password.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            validate_password(new_password, user=user)
        except DjangoValidationError as exc:
            return Response({'error': ' '.join(exc.messages)}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()

        profile, _ = CustomerProfile.objects.get_or_create(user=user)
        if profile.must_change_password:
            profile.must_change_password = False
            profile.save(update_fields=['must_change_password'])

        if hasattr(request, 'session') and request.session.session_key:
            request.session.flush()

        log_action(user, 'CHANGE_PASSWORD', 'Accounts', user.id, user.username, 'Changed account password', request)
        return Response({
            'message': 'Password changed successfully. Please sign in again with your new password.',
            'reauth_required': True,
            'user': UserSerializer(user).data,
        })


class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_scope = 'auth'

    def post(self, request):
        email = (request.data.get('email') or '').strip()
        if not email:
            return Response({'error': 'Email address is required.'}, status=status.HTTP_400_BAD_REQUEST)

        if not is_email_configured():
            return Response({
                'email_sent': False,
                'configured': False,
                'error': 'Outbound SMTP email credentials are not configured on this server. Configure EMAIL_HOST, EMAIL_HOST_USER, and EMAIL_HOST_PASSWORD in environment variables to enable password reset emails.',
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            raw_origin = (request.headers.get('Origin') or '').strip().rstrip('/')
            allowed_origins = {
                origin.rstrip('/') for origin in (
                    list(getattr(settings, 'CORS_ALLOWED_ORIGINS', []))
                    + list(getattr(settings, 'CSRF_TRUSTED_ORIGINS', []))
                ) if origin
            }
            configured_frontend = getattr(settings, 'FRONTEND_URL', '').strip().rstrip('/')
            if configured_frontend:
                allowed_origins.add(configured_frontend)
            if raw_origin and raw_origin in allowed_origins:
                frontend_origin = raw_origin
            else:
                frontend_origin = configured_frontend or request.build_absolute_uri('/').rstrip('/')
            reset_link = f"{frontend_origin}/forgot-password?uid={uid}&token={token}"
            dispatch_notification(
                recipient=user,
                audience='customer',
                notification_type='password_reset',
                title='TechBazaar Password Reset Request',
                message=f"Use the following link to reset your TechBazaar password:\n\n{reset_link}\n\nIf you did not request this, ignore this email.",
                related_url='/forgot-password',
                send_email=True,
            )

        return Response({
            'email_sent': True,
            'configured': True,
            'message': 'If an account matches that email, a password reset link has been sent.',
        })


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_scope = 'auth'

    def post(self, request):
        uidb64 = request.data.get('uid', '')
        token = request.data.get('token', '')
        new_password = request.data.get('new_password', '')

        if not uidb64 or not token or not new_password:
            return Response({'error': 'Invalid reset payload.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except Exception:
            return Response({'error': 'Invalid reset link.'}, status=status.HTTP_400_BAD_REQUEST)

        if not default_token_generator.check_token(user, token):
            return Response({'error': 'Reset token is invalid or has expired.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            validate_password(new_password, user=user)
        except DjangoValidationError as exc:
            return Response({'error': ' '.join(exc.messages)}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()
        log_action(user, 'PASSWORD_RESET', 'Accounts', user.id, user.username, 'Reset password via token', request)
        return Response({'message': 'Password has been reset successfully. You may now sign in.'})


class UserProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        CustomerProfile.objects.get_or_create(user=request.user)
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    def put(self, request):
        user = request.user
        data = request.data
        new_email = (data.get('email', user.email) or '').strip()
        if new_email and new_email != user.email:
            try:
                validate_email(new_email)
            except DjangoValidationError:
                return Response({'error': 'Please enter a valid email address.'}, status=status.HTTP_400_BAD_REQUEST)
            if User.objects.filter(email__iexact=new_email).exclude(pk=user.pk).exists():
                return Response({'error': 'That email is already registered to another account.'}, status=status.HTTP_400_BAD_REQUEST)
            user.email = new_email

        avatar_val = None
        if 'avatar' in data:
            avatar_val = (data.get('avatar') or '').strip()
            if avatar_val and not (avatar_val.startswith(('https://', 'http://', '/')) or avatar_val.startswith('data:image/')):
                return Response({'error': 'Invalid avatar URL or image format.'}, status=status.HTTP_400_BAD_REQUEST)

        user.first_name = data.get('first_name', user.first_name)
        user.last_name = data.get('last_name', user.last_name)
        user.save()

        profile, _ = CustomerProfile.objects.get_or_create(user=user)
        if 'phone' in data:
            profile.phone = data['phone']
        if avatar_val is not None:
            profile.avatar = avatar_val
        profile.save()

        log_action(user, 'UPDATE_PROFILE', 'Accounts', user.id, user.username, 'Updated profile details', request)
        return Response(UserSerializer(user).data)


class RecentlyViewedView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        items = RecentlyViewed.objects.filter(user=request.user).select_related(
            'product', 'product__brand', 'product__category'
        ).prefetch_related('product__images')[:12]
        products = [item.product for item in items if item.product and item.product.is_active]
        return Response(ProductListSerializer(products, many=True).data)

    def post(self, request):
        product_id = request.data.get('product_id')
        if not product_id:
            return Response({'error': 'product_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            product = Product.objects.get(pk=product_id, is_active=True)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        RecentlyViewed.objects.update_or_create(user=request.user, product=product)
        return Response({'status': 'recorded'})


class AddressListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        addresses = Address.objects.filter(user=request.user).order_by('-is_default', '-created_at')
        serializer = AddressSerializer(addresses, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = AddressSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            addr = serializer.save()
            log_action(request.user, 'CREATE_ADDRESS', 'Accounts', addr.id, str(addr), 'Added delivery address', request)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AddressDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk, user):
        try:
            return Address.objects.get(pk=pk, user=user)
        except Address.DoesNotExist:
            return None

    def put(self, request, pk):
        address = self.get_object(pk, request.user)
        if not address:
            return Response({'error': 'Address not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = AddressSerializer(address, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        address = self.get_object(pk, request.user)
        if not address:
            return Response({'error': 'Address not found'}, status=status.HTTP_404_NOT_FOUND)
        address.delete()
        return Response({'message': 'Address deleted successfully'}, status=status.HTTP_204_NO_CONTENT)


class AdminCustomerListView(APIView):
    permission_classes = [IsAdminOrViewer]

    def get(self, request):
        users = User.objects.select_related('profile').all().order_by('-date_joined')
        q = request.query_params.get('search', '').strip()
        if q:
            users = users.filter(
                Q(username__icontains=q) |
                Q(email__icontains=q) |
                Q(first_name__icontains=q) |
                Q(last_name__icontains=q) |
                Q(profile__phone__icontains=q)
            )
        role_filter = request.query_params.get('role', '').strip()
        if role_filter:
            users = users.filter(profile__role=role_filter)
        status_filter = request.query_params.get('status', '').strip()
        if status_filter == 'active':
            users = users.filter(is_active=True)
        elif status_filter == 'inactive':
            users = users.filter(is_active=False)

        # Annotate order counts and total spent from real orders
        order_stats = Order.objects.exclude(status='cancelled').values('user_id').annotate(
            orders_count=Count('id'),
            total_spent=Sum('grand_total'),
        )
        stats_map = {row['user_id']: row for row in order_stats}

        data = UserSerializer(users, many=True).data
        for entry in data:
            st = stats_map.get(entry['id'], {})
            entry['orders_count'] = st.get('orders_count', 0)
            entry['total_spent'] = float(st.get('total_spent') or 0.0)
        return Response(data)


class AdminCustomerDetailView(APIView):
    permission_classes = [IsAdminOrViewer]

    def get(self, request, pk):
        try:
            target_user = User.objects.select_related('profile').get(pk=pk)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

        orders = Order.objects.filter(user=target_user).prefetch_related('items', 'shipment').order_by('-created_at')
        addresses = Address.objects.filter(user=target_user).order_by('-is_default', '-created_at')
        total_spent = orders.exclude(status='cancelled').aggregate(total=Sum('grand_total'))['total'] or 0

        return Response({
            'customer': UserSerializer(target_user).data,
            'total_orders': orders.count(),
            'total_spent': float(total_spent),
            'addresses': AddressSerializer(addresses, many=True).data,
            'orders': OrderSerializer(orders, many=True).data,
        })

    def put(self, request, pk):
        if not (request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.is_super_admin())):
            return Response({'error': 'Super Admin privileges required to modify user roles or account status.'}, status=status.HTTP_403_FORBIDDEN)

        try:
            target_user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

        if target_user.is_superuser and target_user.pk != request.user.pk:
            return Response({'error': 'Super Admin accounts cannot be modified by another user.'}, status=status.HTTP_403_FORBIDDEN)

        role = request.data.get('role')
        raw_is_active = request.data.get('is_active')

        if role is not None:
            valid_roles = {choice[0] for choice in ROLE_CHOICES}
            if role not in valid_roles:
                return Response({'error': f'Invalid role. Allowed: {sorted(valid_roles)}'}, status=status.HTTP_400_BAD_REQUEST)
            if target_user.pk == request.user.pk and role != 'super_admin':
                return Response({'error': 'You cannot demote your own Super Admin role.'}, status=status.HTTP_400_BAD_REQUEST)

        parsed_is_active = None
        if raw_is_active is not None:
            parsed_is_active = parse_bool(raw_is_active, default=None)
            if parsed_is_active is None:
                return Response({'error': 'Invalid is_active boolean value.'}, status=status.HTTP_400_BAD_REQUEST)
            if target_user.pk == request.user.pk and not parsed_is_active:
                return Response({'error': 'You cannot deactivate your own Super Admin account.'}, status=status.HTTP_400_BAD_REQUEST)

        profile, _ = CustomerProfile.objects.get_or_create(user=target_user)
        if role is not None:
            profile.role = role
            target_user.is_staff = (role != 'customer')
            profile.save()

        if parsed_is_active is not None:
            target_user.is_active = parsed_is_active

        target_user.save()

        log_action(
            request.user,
            'UPDATE_ROLE',
            'Accounts',
            target_user.id,
            target_user.username,
            f"Set role to {role}, is_active to {parsed_is_active}",
            request,
        )

        return Response(UserSerializer(target_user).data)


class AdminAuditLogListView(generics.ListAPIView):
    permission_classes = [IsSuperAdminUser]
    queryset = AuditLog.objects.select_related('user').all()
    serializer_class = AuditLogSerializer
