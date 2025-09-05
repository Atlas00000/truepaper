from rest_framework import permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib.auth.models import Group
from .permissions import IsInAnyAllowedGroup


class LoginView(TokenObtainPairView):
    pass


class RefreshView(TokenRefreshView):
    pass


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def me_view(request):
    user = request.user
    groups = list(Group.objects.filter(user=user).values_list('name', flat=True))
    return Response({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'is_staff': user.is_staff,
        'roles': groups,
    })


class AdminProbeView(APIView):
    permission_classes = [IsInAnyAllowedGroup]
    allowed_groups = ['admin']

    def get(self, request):
        return Response({'ok': True})
