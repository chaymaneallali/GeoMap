from django.contrib import admin
from .models import LocationFeature, UploadFile

@admin.register(LocationFeature)
class LocationFeatureAdmin(admin.ModelAdmin):
    list_display = ("name", "source_file", "created_at", "user")
    list_filter = ("source_file", "created_at", "user")
    search_fields = ("name", "user__username", "source_file__filename")
    ordering = ("-created_at",)
    list_per_page = 25
    readonly_fields = ("created_at",)

@admin.register(UploadFile)
class UploadFileAdmin(admin.ModelAdmin):
    list_display = ("filename", "user", "file_type", "uploaded_at", "is_visible")
    list_filter = ("file_type", "uploaded_at", "is_visible", "user")
    search_fields = ("filename", "user__username")
    ordering = ("-uploaded_at",)
    list_editable = ("is_visible",)
    readonly_fields = ("uploaded_at",)
