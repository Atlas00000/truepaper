from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from core.models import Document
from processing.tasks import start_processing_chain


@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def reindex(_request):
    # Placeholder: wire to search backend in future
    return Response({'detail': 'reindex started'}, status=status.HTTP_202_ACCEPTED)


@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def recompute_features(_request, document_id: int):
    doc = get_object_or_404(Document, pk=document_id)
    task_id = start_processing_chain(doc.id)
    return Response({'detail': 'recompute started', 'task_id': task_id}, status=status.HTTP_202_ACCEPTED)
