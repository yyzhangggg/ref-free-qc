import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import User


class DualJWTAuthentication(BaseAuthentication):
    """
    Tries JWT_SECRET_USER first, then JWT_SECRET_ADMIN.
    Only accepts tokens with type='access'.
    Sets request.user and attaches role to request.auth.
    """

    def authenticate(self, request):
        header = request.headers.get('Authorization', '')
        if not header.startswith('Bearer '):
            return None
        token = header.split(' ', 1)[1]

        for secret, role in [
            (settings.JWT_SECRET_USER,  'user'),
            (settings.JWT_SECRET_ADMIN, 'admin'),
        ]:
            try:
                payload = jwt.decode(token, secret, algorithms=['HS256'])
                if payload.get('type') != 'access':
                    continue
                user = User.objects.get(id=payload['user_id'], is_active=True)
                if role == 'admin' and not user.is_staff:
                    continue
                return user, {'role': role}
            except (jwt.PyJWTError, User.DoesNotExist):
                continue

        raise AuthenticationFailed('Invalid or expired token.')
