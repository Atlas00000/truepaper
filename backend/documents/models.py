from django.db import models
from django.utils import timezone
from core.models import Document


class DocumentNote(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='notes')
    author = models.CharField(max_length=150)
    note = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Note {self.id} on Doc {self.document_id} by {self.author}"
