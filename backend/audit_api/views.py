from rest_framework import permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from core.models import AuditEvent


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def audit_logs(request):
    qs = AuditEvent.objects.all().order_by('-created_at')
    actor = request.query_params.get('actor')
    resource = request.query_params.get('resource')
    method = request.query_params.get('method')
    if actor:
        qs = qs.filter(actor=actor)
    if resource:
        qs = qs.filter(resource__icontains=resource)
    if method:
        qs = qs.filter(method=method)
    limit = int(request.query_params.get('limit', 25))
    offset = int(request.query_params.get('offset', 0))
    total = qs.count()
    items = qs[offset:offset + limit]
    return Response({
        'count': total,
        'results': [
            {
                'id': e.id,
                'actor': e.actor,
                'action': e.action,
                'resource': e.resource,
                'method': e.method,
                'status_code': e.status_code,
                'created_at': e.created_at,
            } for e in items
        ],
    })
