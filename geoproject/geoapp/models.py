import os
from django.db import models
from django.conf import settings


class UploadFile(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='upload_files'
    )
    uploaded_file = models.FileField(upload_to='uploads/')
    filename = models.CharField(max_length=255, blank=True)
    file_type = models.CharField(max_length=10, blank=True)  # csv, excel, shp
    uploaded_at = models.DateTimeField(auto_now_add=True, db_index=True)
    is_visible = models.BooleanField(default=True)  # Toggle for map display

    # Optional: store file size and MIME type for UI/validation (nullable)
    file_size = models.BigIntegerField(null=True, blank=True)
    mime_type = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.filename or os.path.basename(self.uploaded_file.name)

    def save(self, *args, **kwargs):
        # Auto-fill filename
        if not self.filename and self.uploaded_file:
            self.filename = os.path.basename(self.uploaded_file.name)

        # Try to store size and content type when available
        try:
            if self.uploaded_file and hasattr(self.uploaded_file, 'size'):
                self.file_size = self.uploaded_file.size
        except Exception:
            
            pass

        try:
            content_type = getattr(self.uploaded_file, 'content_type', '') or ''
            # some storages may provide file.file.content_type
            if not content_type and hasattr(self.uploaded_file, 'file') and hasattr(self.uploaded_file.file, 'content_type'):
                content_type = getattr(self.uploaded_file.file, 'content_type', '')
            self.mime_type = content_type or self.mime_type
        except Exception:
            pass

        super().save(*args, **kwargs)


class LocationFeature(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='features'
    )
    source_file = models.ForeignKey(
        UploadFile,
        on_delete=models.CASCADE,
        related_name='features'
    )
    name = models.CharField(max_length=255, blank=True)
    geometry = models.JSONField()  # Keep GeoJSON-compatible dict (no PostGIS)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    def __str__(self):
        return self.name or f"Feature {self.id}"

    def as_feature(self):
        return {
            "type": "Feature",
            "geometry": self.geometry,
            "properties": {
                "id": self.id,
                "name": self.name,
                "source_file_id": self.source_file_id,
            }
        }
