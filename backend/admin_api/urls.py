from django.urls import path
from .views import reindex, recompute_features

urlpatterns = [
    path('reindex', reindex, name='admin-reindex'),
    path('recompute-features/<int:document_id>', recompute_features, name='admin-recompute-features'),
]
