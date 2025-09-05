from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from celery.result import AsyncResult
from django.shortcuts import get_object_or_404
from core.models import Document
from .tasks import start_processing_chain
from django.conf import settings
from django.core.cache import cache


STATUS_KEY = 'proc_status:{doc_id}'
RESULT_KEY = 'proc_result:{doc_id}'


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def processing_start(request, document_id: int):
    doc = get_object_or_404(Document, pk=document_id)
    task_id = start_processing_chain(doc.id)
    cache.set(STATUS_KEY.format(doc_id=doc.id), {'task_id': task_id, 'state': 'PENDING'}, timeout=300)
    return Response({'task_id': task_id}, status=status.HTTP_202_ACCEPTED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def processing_status(request, document_id: int):
    doc = get_object_or_404(Document, pk=document_id)
    cached = cache.get(STATUS_KEY.format(doc_id=doc.id)) or {}
    task_id = cached.get('task_id')
    if not task_id:
        return Response({'detail': 'no task'}, status=status.HTTP_404_NOT_FOUND)
    res = AsyncResult(task_id)
    data = {'task_id': task_id, 'state': res.state}
    if res.state == 'SUCCESS':
        payload = res.result if isinstance(res.result, dict) else {}
        cache.set(RESULT_KEY.format(doc_id=doc.id), payload, timeout=3600)
        data['result'] = {'ready': True}
    return Response(data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def processing_extractions(request, document_id: int):
    doc = get_object_or_404(Document, pk=document_id)
    payload = cache.get(RESULT_KEY.format(doc_id=doc.id))
    if not payload:
        return Response({'detail': 'not ready'}, status=status.HTTP_404_NOT_FOUND)
    meta = doc.metadata or {}
    meta['extractions'] = payload
    doc.metadata = meta
    doc.status = 'processed'
    doc.save(update_fields=['metadata', 'status', 'updated_at'])
    return Response({'extractions': payload})
