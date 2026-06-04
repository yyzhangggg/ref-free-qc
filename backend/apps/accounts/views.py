import datetime
import jwt
from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import User
from .serializers import RegisterSerializer, UserSerializer


def _make_tokens(user, role):
    secret = settings.JWT_SECRET_USER if role == 'user' else settings.JWT_SECRET_ADMIN
    now = datetime.datetime.utcnow()
    access_payload = {
        'user_id': str(user.id),
        'role':    role,
        'type':    'access',
        'iat':     now,
        'exp':     now + datetime.timedelta(minutes=settings.JWT_ACCESS_TTL_MINUTES),
    }
    refresh_payload = {
        'user_id': str(user.id),
        'role':    role,
        'type':    'refresh',
        'iat':     now,
        'exp':     now + datetime.timedelta(days=settings.JWT_REFRESH_TTL_DAYS),
    }
    return {
        'access':  jwt.encode(access_payload,  secret, algorithm='HS256'),
        'refresh': jwt.encode(refresh_payload, secret, algorithm='HS256'),
    }


class UserTokenView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email    = request.data.get('email', '').lower().strip()
        password = request.data.get('password', '')
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'detail': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)
        if not user.check_password(password):
            return Response({'detail': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)
        if not user.is_active:
            return Response({'detail': 'Account disabled.'}, status=status.HTTP_403_FORBIDDEN)
        return Response(_make_tokens(user, 'user'))


class AdminTokenView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email    = request.data.get('email', '').lower().strip()
        password = request.data.get('password', '')
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'detail': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)
        if not user.check_password(password):
            return Response({'detail': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)
        if not user.is_staff:
            return Response({'detail': 'Admin access required.'}, status=status.HTTP_403_FORBIDDEN)
        if not user.is_active:
            return Response({'detail': 'Account disabled.'}, status=status.HTTP_403_FORBIDDEN)
        return Response(_make_tokens(user, 'admin'))


class TokenRefreshView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        token = request.data.get('refresh', '')
        for secret, role in [
            (settings.JWT_SECRET_USER,  'user'),
            (settings.JWT_SECRET_ADMIN, 'admin'),
        ]:
            try:
                payload = jwt.decode(token, secret, algorithms=['HS256'])
                if payload.get('type') != 'refresh':
                    continue
                user = User.objects.get(id=payload['user_id'], is_active=True)
                actual_role   = payload.get('role', role)
                access_secret = settings.JWT_SECRET_USER if actual_role == 'user' else settings.JWT_SECRET_ADMIN
                now = datetime.datetime.now(tz=datetime.timezone.utc)
                access_payload = {
                    'user_id': str(user.id),
                    'role':    actual_role,
                    'type':    'access',
                    'iat':     now,
                    'exp':     now + datetime.timedelta(minutes=settings.JWT_ACCESS_TTL_MINUTES),
                }
                return Response({'access': jwt.encode(access_payload, access_secret, algorithm='HS256')})
            except (jwt.PyJWTError, User.DoesNotExist):
                continue
        return Response({'detail': 'Invalid or expired refresh token.'}, status=status.HTTP_401_UNAUTHORIZED)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(_make_tokens(user, 'user'), status=status.HTTP_201_CREATED)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)
