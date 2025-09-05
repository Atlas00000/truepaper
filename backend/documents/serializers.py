from rest_framework import serializers
from core.models import Document, Organization


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['id', 'organization', 'filename', 'content_type', 'size_bytes', 'status', 'metadata', 'tags', 'created_at', 'updated_at']
        read_only_fields = ['id', 'status', 'created_at', 'updated_at']


class DocumentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['organization', 'filename', 'content_type', 'size_bytes', 'metadata', 'tags']

    def validate_organization(self, value):
        if not Organization.objects.filter(id=value.id).exists():
            raise serializers.ValidationError('Invalid organization')
        return value
