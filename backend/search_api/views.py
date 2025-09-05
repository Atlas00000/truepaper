from rest_framework import permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from core.models import Document, Case


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def search(request):
    q = request.query_params.get('q', '').strip()
    doc_status = request.query_params.get('doc_status')
    case_status = request.query_params.get('case_status')
    limit = int(request.query_params.get('limit', 25))
    offset = int(request.query_params.get('offset', 0))

    docs = Document.objects.all()
    if q:
        docs = docs.filter(filename__icontains=q)
    if doc_status:
        docs = docs.filter(status=doc_status)

    cases = Case.objects.all()
    if case_status:
        cases = cases.filter(status=case_status)

    docs_total = docs.count()
    docs_page = docs.order_by('-created_at')[offset:offset + limit]

    cases_total = cases.count()
    cases_page = cases.order_by('-created_at')[offset:offset + limit]

    return Response({
        'documents': {
            'count': docs_total,
            'results': [
                {
                    'id': d.id,
                    'filename': d.filename,
                    'status': d.status,
                    'created_at': d.created_at,
                } for d in docs_page
            ]
        },
        'cases': {
            'count': cases_total,
            'results': [
                {
                    'id': c.id,
                    'document_id': c.document_id,
                    'status': c.status,
                    'risk_score': str(c.risk_score),
                    'created_at': c.created_at,
                } for c in cases_page
            ]
        }
    })
