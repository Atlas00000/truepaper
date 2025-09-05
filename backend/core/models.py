from django.conf import settings
from django.db import models


class Organization(models.Model):
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    organization = models.ForeignKey('Organization', on_delete=models.SET_NULL, null=True, blank=True, related_name='users')

    def __str__(self):
        return f"{self.user.username}"


class Document(models.Model):
    STATUS_CHOICES = [
        ('uploaded', 'Uploaded'),
        ('processing', 'Processing'),
        ('processed', 'Processed'),
        ('failed', 'Failed'),
    ]
    organization = models.ForeignKey('Organization', on_delete=models.CASCADE, related_name='documents')
    filename = models.CharField(max_length=512)
    content_type = models.CharField(max_length=128, blank=True)
    size_bytes = models.BigIntegerField(default=0)
    file = models.FileField(upload_to='uploads/%Y/%m/%d', null=True, blank=True)
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default='uploaded', db_index=True)
    metadata = models.JSONField(default=dict, blank=True)
    tags = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.filename} ({self.status})"


class Case(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('review', 'In Review'),
        ('closed', 'Closed'),
    ]
    document = models.ForeignKey('Document', on_delete=models.CASCADE, related_name='cases')
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default='open', db_index=True)
    risk_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    reason_summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['status', 'created_at']),
        ]

    def __str__(self):
        return f"Case {self.id} ({self.status})"


class AuditEvent(models.Model):
    actor = models.CharField(max_length=150)
    action = models.CharField(max_length=100)
    resource = models.CharField(max_length=255)
    method = models.CharField(max_length=10, blank=True)
    status_code = models.IntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=['actor', 'created_at']),
            models.Index(fields=['resource', 'created_at']),
        ]

    def __str__(self):
        return f"{self.action} {self.resource} by {self.actor}"
