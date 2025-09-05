from django.urls import path
from .views import documents_list, documents_create, documents_detail, documents_upload, documents_tags, documents_add_note, storage_presign

urlpatterns = [
    path('', documents_list, name='documents-list'),
    path('create', documents_create, name='documents-create'),
    path('<int:pk>', documents_detail, name='documents-detail'),
    path('<int:pk>/upload', documents_upload, name='documents-upload'),
    path('<int:pk>/tags', documents_tags, name='documents-tags'),
    path('<int:pk>/notes', documents_add_note, name='documents-add-note'),
    path('../storage/presign', storage_presign, name='storage-presign'),
]
