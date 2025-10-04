from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
# Raw feature list (optional)
router.register(r'features', views.LocationFeatureViewSet, basename='features')
# CRUD on uploaded files
router.register(r'uploads', views.UploadFileViewSet, basename='uploads')
router.register(r'imported-files', views.ImportedFileViewSet, basename='imported-files')

urlpatterns = [
    # ViewSet routes under /api/
    path('api/', include(router.urls)),

    # Legacy upload/import endpoints
    path('api/upload-file/', views.FileUploadView.as_view(), name='upload-file'),
    path('api/import-file/', views.FileImportView.as_view(), name='import-file'),
    path('api/upload-file/<int:upload_id>/preview/', views.UploadFilePreview.as_view(), name='uploadfile-preview'),
    path('api/upload-file/<int:upload_id>/geojson/', views.UploadFileGeoJSON.as_view(), name='uploadfile-geojson'),
    path("api/export-features/", views.ExportFeaturesView.as_view(), name="export-features"),
    path('api/user-features/', views.UserFeatures.as_view(), name='user-features'),

    path('api/geojson/', views.UserFeaturesGeoJSON.as_view(), name='features-geojson'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
