from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.conf import settings
from django.conf.urls.static import static


def health_view(_request):
    return JsonResponse({
        'status': 'ok',
    })

urlpatterns = [
    path('admin/', admin.site.urls),
    path('health', health_view),
    path('api/v1/auth/', include('authz.urls')),
    path('api/v1/documents/', include('documents.urls')),
    path('api/v1/processing/', include('processing.urls')),
    path('api/v1/fraud/', include('fraud.urls')),
    path('api/v1/audit/', include('audit_api.urls')),
    path('api/v1/search/', include('search_api.urls')),
    path('api/v1/admin/', include('admin_api.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
