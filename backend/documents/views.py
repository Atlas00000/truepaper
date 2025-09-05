from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.conf import settings
from core.models import Document
from .models import DocumentNote
from .serializers import DocumentSerializer, DocumentCreateSerializer


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def documents_list(request):
    qs = Document.objects.all()
    status_param = request.query_params.get('status')
    if status_param:
        qs = qs.filter(status=status_param)
    limit = int(request.query_params.get('limit', 25))
    offset = int(request.query_params.get('offset', 0))
    total = qs.count()
    items = qs.order_by('-created_at')[offset:offset + limit]
    data = DocumentSerializer(items, many=True).data
    return Response({'count': total, 'results': data})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def documents_create(request):
    serializer = DocumentCreateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    doc = serializer.save(status='uploaded')
    return Response(DocumentSerializer(doc).data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def documents_detail(request, pk: int):
    doc = get_object_or_404(Document, pk=pk)
    return Response(DocumentSerializer(doc).data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def documents_upload(request, pk: int):
    doc = get_object_or_404(Document, pk=pk)
    uploaded = request.FILES.get('file')
    if not uploaded:
        return Response({'detail': 'file is required'}, status=status.HTTP_400_BAD_REQUEST)
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if uploaded.size > max_bytes:
        return Response({'detail': f'max size {settings.MAX_UPLOAD_MB}MB exceeded'}, status=status.HTTP_400_BAD_REQUEST)
    if uploaded.content_type not in settings.ALLOWED_UPLOAD_MIME:
        return Response({'detail': 'unsupported content type'}, status=status.HTTP_400_BAD_REQUEST)
    doc.file = uploaded
    doc.size_bytes = uploaded.size
    doc.content_type = uploaded.content_type or doc.content_type
    doc.status = 'uploaded'
    doc.save(update_fields=['file', 'size_bytes', 'content_type', 'status', 'updated_at'])
    return Response(DocumentSerializer(doc).data, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticated])
def documents_tags(request, pk: int):
    doc = get_object_or_404(Document, pk=pk)
    if request.method == 'GET':
        return Response({'tags': doc.tags or []})
    body = request.data
    tags = body.get('tags') if isinstance(body, dict) else None
    if not isinstance(tags, list):
        return Response({'detail': 'tags (list) required'}, status=status.HTTP_400_BAD_REQUEST)
    doc.tags = tags
    doc.save(update_fields=['tags', 'updated_at'])
    return Response({'tags': doc.tags})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def documents_add_note(request, pk: int):
    doc = get_object_or_404(Document, pk=pk)
    note_text = request.data.get('note')
    if not note_text:
        return Response({'detail': 'note required'}, status=status.HTTP_400_BAD_REQUEST)
    note = DocumentNote.objects.create(document=doc, author=request.user.username or 'unknown', note=note_text)
    return Response({'id': note.id, 'note': note.note, 'author': note.author, 'created_at': note.created_at})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def storage_presign(_request):
    return Response({'detail': 'Not implemented'}, status=status.HTTP_501_NOT_IMPLEMENTED)
