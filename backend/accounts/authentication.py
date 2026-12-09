import hashlib
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken


def get_password_version(user):
    """Return a short derived hash of user.password so password changes invalidate existing JWTs."""
    return hashlib.sha256((user.password or '').encode('utf-8')).hexdigest()[:16]


def issue_tokens_for_user(user):
    """Issue a refresh/access JWT pair tagged with the user's current password version."""
    refresh = RefreshToken.for_user(user)
    pwd_ver = get_password_version(user)
    refresh['pwd_ver'] = pwd_ver
    access = refresh.access_token
    access['pwd_ver'] = pwd_ver
    return refresh, access


class PasswordVersionJWTAuthentication(JWTAuthentication):
    """Reject JWTs issued before the user's last password change or reset."""

    def get_user(self, validated_token):
        user = super().get_user(validated_token)
        token_pwd_ver = validated_token.get('pwd_ver')
        if token_pwd_ver and token_pwd_ver != get_password_version(user):
            raise AuthenticationFailed(
                'Your session expired after a password change. Please sign in again.',
                code='token_not_valid',
            )
        return user
