from rest_framework import serializers
from .models import UploadFile, LocationFeature


class UploadFileSerializer(serializers.ModelSerializer):
    """
    Serializer for user-uploaded files. Allows listing, toggling visibility, and deletion.
    """
    class Meta:
        model = UploadFile
        fields = [
            'id',
            'filename',
            'file_type',
            'uploaded_at',
            'is_visible',
            "file_size",
            "mime_type",
            "uploaded_file",
        ]
        read_only_fields = [
            'id',
            'filename',
            'file_type',
            'uploaded_at',
        ]


class LocationFeatureSerializer(serializers.ModelSerializer):
    """
    Basic serializer for features. Use for CRUD on individual features if needed.
    """
    class Meta:
        model = LocationFeature
        fields = [
            'id',
            'name',
            'geometry',
            'source_file',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'created_at',
        ]


class GeoJSONFeatureSerializer(serializers.ModelSerializer):
    type = serializers.SerializerMethodField()
    geometry = serializers.JSONField()
    properties = serializers.SerializerMethodField()

    class Meta:
        model = LocationFeature
        fields = (
            'type',
            'geometry',
            'properties',
        )

    def get_type(self, obj):
        return "Feature"

    def get_properties(self, obj):
        return {
            'id': obj.id,
            'name': obj.name,
            'source_file_id': obj.source_file_id,
        }
