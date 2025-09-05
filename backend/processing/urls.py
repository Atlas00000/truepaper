from django.urls import path
from .views import processing_start, processing_status, processing_extractions

urlpatterns = [
    path('<int:document_id>/start', processing_start, name='processing-start'),
    path('<int:document_id>/status', processing_status, name='processing-status'),
    path('<int:document_id>/extractions', processing_extractions, name='processing-extractions'),
]
