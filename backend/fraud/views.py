from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.contrib.auth.decorators import user_passes_test
from django.utils.decorators import method_decorator
import json
import redis as redis_lib
from core.models import Document

MODEL_KEY = 'fraud_active_model'


def get_redis():
    return redis_lib.Redis.from_url(settings.REDIS_URL)


def get_active_model():
    r = get_redis()
    v = r.get(MODEL_KEY)
    return (v.decode('utf-8') if v else 'v1')


def set_active_model(version: str):
    r = get_redis()
    r.set(MODEL_KEY, version)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def evaluate(request, document_id: int):
    doc = get_object_or_404(Document, pk=document_id)
    meta = doc.metadata or {}
    extr = meta.get('extractions') or {}
    rules = []
    score = 0.0

    # simple rule examples
    if doc.content_type not in ('application/pdf', 'image/png', 'image/jpeg', 'text/plain'):
        rules.append('unsupported_content_type')
        score += 10
    length = (extr.get('features') or {}).get('length', 0)
    if length < 5:
        rules.append('too_short_text')
        score += 20

    # mock model factor based on active version
    model_version = get_active_model()
    model_factor = 1.0 if model_version == 'v1' else 0.9
    final_score = min(100.0, round(score * model_factor, 2))

    result = {
        'document_id': doc.id,
        'model_version': model_version,
        'score': final_score,
        'reasons': rules,
    }
    return Response(result)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def models_list(_request):
    active = get_active_model()
    return Response({'active': active, 'available': ['v1', 'v2']})


@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def models_switch(request):
    version = (request.data or {}).get('version')
    if version not in ['v1', 'v2']:
        return Response({'detail': 'invalid version'}, status=status.HTTP_400_BAD_REQUEST)
    set_active_model(version)
    return Response({'active': version})
