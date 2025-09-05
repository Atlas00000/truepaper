import json
import time
from typing import Callable
from core.models import AuditEvent


class AuditLogMiddleware:
    """Emit minimal request audit info and persist to DB."""

    def __init__(self, get_response: Callable):
        self.get_response = get_response

    def __call__(self, request):
        start = time.time()
        response = self.get_response(request)
        duration_ms = int((time.time() - start) * 1000)
        try:
            actor = request.user.username if getattr(request, 'user', None) and request.user.is_authenticated else 'anonymous'
        except Exception:
            actor = 'unknown'
        record = {
            'actor': actor,
            'method': request.method,
            'path': request.path,
            'status': getattr(response, 'status_code', 0),
            'duration_ms': duration_ms,
        }
        print(json.dumps({'audit': record}))
        try:
            # Persist selected fields
            AuditEvent.objects.create(
                actor=actor,
                action=request.method,
                resource=request.path,
                method=request.method,
                status_code=record['status'],
                metadata={},
            )
        except Exception:
            # Avoid breaking requests if audit persistence fails
            pass
        return response
