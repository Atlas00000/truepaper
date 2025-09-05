from django.urls import path
from .views import evaluate, models_list, models_switch

urlpatterns = [
    path('evaluate/<int:document_id>', evaluate, name='fraud-evaluate'),
    path('models', models_list, name='models-list'),
    path('models/switch', models_switch, name='models-switch'),
]
