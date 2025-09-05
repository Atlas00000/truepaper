from django.urls import path
from .views import LoginView, RefreshView, me_view, AdminProbeView

urlpatterns = [
    path('login', LoginView.as_view(), name='auth-login'),
    path('refresh', RefreshView.as_view(), name='auth-refresh'),
    path('me', me_view, name='auth-me'),
    path('probe/admin', AdminProbeView.as_view(), name='auth-probe-admin'),
]
