from django.contrib import admin
from .models import Organization, UserProfile, Document, Case, AuditEvent


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_at')
    search_fields = ('name',)
    list_filter = ('created_at',)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'organization')
    list_filter = ('organization',)
    search_fields = ('user__username', 'user__email')


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('id', 'organization', 'filename', 'status', 'created_at')
    list_filter = ('organization', 'status', 'created_at')
    search_fields = ('filename',)


@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = ('id', 'document', 'status', 'risk_score', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('document__filename',)


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ('id', 'actor', 'action', 'resource', 'status_code', 'created_at')
    list_filter = ('action', 'status_code', 'created_at')
    search_fields = ('actor', 'resource')
