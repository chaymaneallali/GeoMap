import os
import shutil
import tempfile
import zipfile
from django.http import HttpResponse
import pandas as pd
import fiona
from tempfile import TemporaryDirectory
from shapely.geometry import mapping
from rest_framework.parsers import JSONParser
from . import views
from rest_framework import status

from rest_framework.views import APIView
from shapely import wkt
from shapely.geometry import Point, shape, mapping
from shapely.wkt import dumps as wkt_dumps
from rest_framework import viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
import io, csv, zipfile, tempfile, os
from .models import UploadFile, LocationFeature
from .serializers import (
    UploadFileSerializer,
    LocationFeatureSerializer,
    GeoJSONFeatureSerializer
)
from rest_framework.permissions import IsAuthenticated
from django.http import FileResponse

MAX_UPLOAD_SIZE = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {'csv', 'xls', 'xlsx', 'zip'}


class FileUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        uploaded_file = request.FILES.get('file')
        if not uploaded_file:
            return Response({'error': 'No file uploaded.'}, status=status.HTTP_400_BAD_REQUEST)
        if uploaded_file.size > MAX_UPLOAD_SIZE:
            return Response({'error': 'File too large. Max size is 5 MB.'}, status=status.HTTP_400_BAD_REQUEST)

        name, ext = os.path.splitext(uploaded_file.name)
        ext = ext.lower().strip('.')
        if ext not in ALLOWED_EXTENSIONS:
            return Response({'error': f'Unsupported file type: {ext}.'}, status=status.HTTP_400_BAD_REQUEST)

        file_type = 'csv' if ext == 'csv' else 'excel' if ext in ('xls', 'xlsx') else 'shp'
        upload = UploadFile.objects.create(
            user=request.user,
            uploaded_file=uploaded_file,
            filename=uploaded_file.name,
            file_type=file_type
        )
        serializer = UploadFileSerializer(upload, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)
class FileImportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        file_id = request.data.get('fileId') or request.data.get('upload_id')
        geom_type = request.data.get('geomType') or request.data.get('geometry_type')

        mapping_data = {}
        if 'mapping' in request.data:
            mapping_data = request.data.get('mapping')
        else:
            if geom_type == 'wkt':
                mapping_data['wkt'] = request.data.get('wkt_column')
            elif geom_type == 'xy':
                mapping_data['x'] = request.data.get('x_column')
                mapping_data['y'] = request.data.get('y_column')
            elif geom_type == 'coord':
                mapping_data['coord'] = request.data.get('coord_column')
            if 'name_column' in request.data:
                mapping_data['name'] = request.data.get('name_column')

        point_limit = int(request.data.get('pointLimit') or request.data.get('limit', 100))

        if not file_id or not geom_type:
            return Response({'error': 'Missing parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            file_obj = UploadFile.objects.get(id=file_id, user=request.user)
        except UploadFile.DoesNotExist:
            return Response({'error': 'Uploaded file not found.'}, status=status.HTTP_404_NOT_FOUND)

        _, ext = os.path.splitext(file_obj.uploaded_file.name)
        ext = ext.lower()
        features = []
        skipped = []

        def to_geojson(geom_obj):
            return mapping(geom_obj)

        # CSV / Excel
        if ext in ['.csv', '.xls', '.xlsx']:
            try:
                df = pd.read_csv(file_obj.uploaded_file) if ext == '.csv' else pd.read_excel(file_obj.uploaded_file)
            except Exception as e:
                return Response({'error': f'Failed to read file: {e}'}, status=status.HTTP_400_BAD_REQUEST)

            for idx, row in df.iterrows():
                if len(features) >= point_limit:
                    break

                # Feature name
                name_col = mapping_data.get('name')
                name = str(row[name_col]) if name_col in row.index and pd.notna(row[name_col]) else str(idx + 1)

                try:
                    if geom_type == 'wkt':
                        geom_obj = wkt.loads(row[mapping_data['wkt']])
                    elif geom_type == 'xy':
                        geom_obj = Point(float(row[mapping_data['x']]), float(row[mapping_data['y']]))
                    elif geom_type == 'coord':
                        coord_col = mapping_data['coord']
                        if coord_col not in row.index:
                            raise ValueError(f"Coordinate column '{coord_col}' not found")
                        raw_val = str(row[coord_col]).strip()
                        if not raw_val:
                            raise ValueError("Empty coordinate value")
                        if raw_val.startswith("(") and raw_val.endswith(")"):
                            raw_val = raw_val[1:-1]
                        parts = [p.strip() for p in raw_val.split(",")]
                        if len(parts) != 2:
                            raise ValueError(f"Invalid coordinate format: {raw_val}")
                        x, y = map(float, parts)
                        geom_obj = Point(x, y)
                    else:
                        raise ValueError(f"Unsupported geometry type: {geom_type}")
                except Exception as e:
                    skipped.append({'row': idx, 'reason': str(e)})
                    continue

                features.append(LocationFeature(
                    user=request.user,
                    name=name,
                    geometry=to_geojson(geom_obj),
                    source_file=file_obj
                ))

        # ZIP / Shapefile
        elif ext == '.zip':
            temp_dir = tempfile.mkdtemp()
            try:
                zip_path = os.path.join(temp_dir, os.path.basename(file_obj.uploaded_file.name))
                with open(zip_path, 'wb+') as f:
                    for chunk in file_obj.uploaded_file.chunks():
                        f.write(chunk)
                if not zipfile.is_zipfile(zip_path):
                    return Response({'error': 'Invalid ZIP file.'}, status=status.HTTP_400_BAD_REQUEST)
                with zipfile.ZipFile(zip_path) as z:
                    z.extractall(temp_dir)

                for root, _, files in os.walk(temp_dir):
                    for fname in files:
                        if not fname.lower().endswith('.shp'):
                            continue
                        shp_path = os.path.join(root, fname)
                        try:
                            with fiona.open(shp_path) as src:
                                for feat_idx, feat in enumerate(src):
                                    if len(features) >= point_limit:
                                        break
                                    geom_obj = shape(feat['geometry'])
                                    props = feat.get('properties') or {}
                                    name = props.get('name', f'Feature {feat_idx + 1}')
                                    features.append(LocationFeature(
                                        user=request.user,
                                        name=name,
                                        geometry=to_geojson(geom_obj),
                                        source_file=file_obj
                                    ))
                        except Exception as e:
                            skipped.append({'feature': fname, 'reason': str(e)})
            finally:
                shutil.rmtree(temp_dir, ignore_errors=True)

        else:
            return Response({'error': f'Unsupported file type: {ext}'}, status=status.HTTP_400_BAD_REQUEST)

        # Save features
        created_count = 0
        if features:
            LocationFeature.objects.bulk_create(features)
            created_count = len(features)

        new_features_qs = LocationFeature.objects.filter(
            source_file=file_obj,
            user=request.user
        ).order_by('-created_at')[:created_count]

        geojson_serializer = GeoJSONFeatureSerializer(new_features_qs, many=True)

        return Response({
            'imported': created_count,
            'skipped': skipped,
            'geojson': {
                'type': 'FeatureCollection',
                'features': geojson_serializer.data
            }
        }, status=status.HTTP_201_CREATED if created_count else status.HTTP_200_OK)


class UploadFileViewSet(viewsets.ModelViewSet):
    serializer_class = UploadFileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        qs = UploadFile.objects.filter(user=self.request.user)

        only_imported = self.request.query_params.get("only_imported")
        if only_imported and only_imported.lower() in ("1", "true", "yes"):
            qs = qs.filter(locationfeature__isnull=False).distinct()

        return qs

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({"detail": "File and associated features deleted"})


class LocationFeatureViewSet(ReadOnlyModelViewSet):
    serializer_class = LocationFeatureSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return LocationFeature.objects.filter(source_file__user=self.request.user)


class UserFeaturesGeoJSON(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        qs = LocationFeature.objects.filter(
            user=request.user,
            source_file__is_visible=True
        )
        serializer = GeoJSONFeatureSerializer(qs, many=True)
        return Response({
            'type': 'FeatureCollection',
            'features': serializer.data
        })


class UploadFilePreview(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, upload_id, *args, **kwargs):
        try:
            upload = UploadFile.objects.get(id=upload_id, user=request.user)
        except UploadFile.DoesNotExist:
            return Response({'error': 'Upload not found.'}, status=status.HTTP_404_NOT_FOUND)

        _, ext = os.path.splitext(upload.uploaded_file.name)
        ext = ext.lower()

        if ext in ['.csv', '.xls', '.xlsx']:
            try:
                df = pd.read_csv(upload.uploaded_file, nrows=10) if ext == '.csv' else pd.read_excel(upload.uploaded_file, nrows=10)
            except Exception as e:
                return Response({'error': f'Failed to read file: {e}'}, status=status.HTTP_400_BAD_REQUEST)
            cols = list(df.columns)
            rows = df.fillna('').to_dict(orient='records')
            return Response({'file_type': 'table', 'columns': cols, 'rows': rows})

        elif ext == '.zip':
            temp_dir = tempfile.mkdtemp()
            try:
                zip_path = os.path.join(temp_dir, os.path.basename(upload.uploaded_file.name))
                with open(zip_path, 'wb+') as f:
                    for chunk in upload.uploaded_file.chunks():
                        f.write(chunk)
                if not zipfile.is_zipfile(zip_path):
                    return Response({'error': 'Invalid ZIP file.'}, status=status.HTTP_400_BAD_REQUEST)
                with zipfile.ZipFile(zip_path) as z:
                    z.extractall(temp_dir)
                for root, _, files in os.walk(temp_dir):
                    for fname in files:
                        if not fname.lower().endswith('.shp'):
                            continue
                        shp_path = os.path.join(root, fname)
                        try:
                            with fiona.open(shp_path) as src:
                                sample_props = []
                                prop_keys = set()
                                for i, feat in enumerate(src):
                                    if i >= 5:
                                        break
                                    props = feat.get('properties') or {}
                                    sample_props.append(props)
                                    prop_keys.update(props.keys())
                                return Response({
                                    'file_type': 'shapefile',
                                    'property_keys': sorted(list(prop_keys)),
                                    'sample_properties': sample_props
                                })
                        except Exception as e:
                            return Response({'error': f'Failed to read shapefile: {e}'}, status=status.HTTP_400_BAD_REQUEST)
                return Response({'error': 'No shapefile found in ZIP.'}, status=status.HTTP_400_BAD_REQUEST)
            finally:
                shutil.rmtree(temp_dir, ignore_errors=True)
        else:
            return Response({'error': f'Unsupported file type for preview: {ext}'}, status=status.HTTP_400_BAD_REQUEST)


class UploadFileGeoJSON(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, upload_id, *args, **kwargs):
        try:
            upload = UploadFile.objects.get(id=upload_id, user=request.user)
        except UploadFile.DoesNotExist:
            return Response({'error': 'Upload not found.'}, status=status.HTTP_404_NOT_FOUND)

        qs = LocationFeature.objects.filter(source_file=upload, user=request.user)
        serializer = GeoJSONFeatureSerializer(qs, many=True)
        return Response({
            'type': 'FeatureCollection',
            'features': serializer.data
        })


class UserFeatures(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        features = LocationFeature.objects.filter(user=request.user)
        geojson = {
            "type": "FeatureCollection",
            "features": [f.as_feature() for f in features]
        }
        return Response(geojson)
    
class ImportedFileViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UploadFileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Only files that have features
        return UploadFile.objects.filter(
            user=self.request.user,
            locationfeature__isnull=False
        ).distinct()


class ExportFeaturesView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser]

    def post(self, request, *args, **kwargs):
        features = request.data.get("features", [])
        export_format = request.data.get("format")
        columns = request.data.get("columns", {"name": "name", "wkt": "wkt"})

        if not features or not export_format:
            return Response(
                {"error": "Missing features or format"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Convert to DataFrame
        rows = []
        for f in features:
            name = f.get("properties", {}).get(columns["name"], "")
            geom = f.get("geometry")
            if geom:
                geom_wkt = wkt.dumps(wkt.loads(str(geom))) if isinstance(geom, str) else wkt.dumps(geom)
            else:
                geom_wkt = ""
            rows.append({columns["name"]: name, columns["wkt"]: geom_wkt})

        df = pd.DataFrame(rows)

        # === CSV Export ===
        if export_format == "csv":
            buffer = io.StringIO()
            df.to_csv(buffer, index=False)
            response = HttpResponse(buffer.getvalue(), content_type="text/csv")
            response["Content-Disposition"] = 'attachment; filename="export.csv"'
            return response

        # === Excel Export ===
        elif export_format == "excel":
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                df.to_excel(writer, index=False)
            response = HttpResponse(buffer.getvalue(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            response["Content-Disposition"] = 'attachment; filename="export.xlsx"'
            return response

        # === Shapefile Export ===
        elif export_format == "shp":
            with TemporaryDirectory() as tmpdir:
                schema = {
                    "geometry": "Unknown",
                    "properties": {columns["name"]: "str"}
                }
                shp_path = f"{tmpdir}/export.shp"
                with fiona.open(shp_path, "w", driver="ESRI Shapefile", schema=schema, crs="EPSG:4326") as shp:
                    for _, row in df.iterrows():
                        if row[columns["wkt"]]:
                            geom = wkt.loads(row[columns["wkt"]])
                            shp.write({
                                "geometry": mapping(geom),
                                "properties": {columns["name"]: str(row[columns["name"]])}
                            })

                # Zip shapefile components
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, "w") as zf:
                    for ext in [".shp", ".shx", ".dbf", ".prj", ".cpg"]:
                        try:
                            file_path = f"{tmpdir}/export{ext}"
                            zf.write(file_path, f"export{ext}")
                        except FileNotFoundError:
                            pass
                zip_buffer.seek(0)

            response = HttpResponse(zip_buffer, content_type="application/zip")
            response["Content-Disposition"] = 'attachment; filename="export_shapefile.zip"'
            return response

        else:
            return Response({"error": "Invalid format"}, status=status.HTTP_400_BAD_REQUEST)
class ExportFeaturesView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser]

    def post(self, request):
        features = request.data.get("features", [])
        export_format = request.data.get("format", "csv")
        columns = request.data.get("columns", {})

        if not features:
            return Response({"error": "No features provided"}, status=400)

        # Normalize features into a dataframe
        rows = []
        for idx, f in enumerate(features, start=1):
            geom = shape(f["geometry"])
            row = {
                "id": idx,
                "name": f["properties"].get(columns.get("name", "name"), f"Feature {idx}"),
                "wkt": geom.wkt,
            }
            rows.append(row)

        df = pd.DataFrame(rows)

        tmpdir = tempfile.mkdtemp()
        if export_format == "csv":
            out_path = os.path.join(tmpdir, "features.csv")
            df.to_csv(out_path, index=False)

        elif export_format == "excel":
            out_path = os.path.join(tmpdir, "features.xlsx")
            df.to_excel(out_path, index=False)

        elif export_format == "shp":
            out_path = os.path.join(tmpdir, "features.shp")
            schema = {
                "geometry": "Point",
                "properties": {"id": "int", "name": "str"},
            }
            with fiona.open(out_path, "w", driver="ESRI Shapefile", schema=schema, crs="EPSG:4326") as shp:
                for row in rows:
                    shp.write({
                        "geometry": mapping(wkt.loads(row["wkt"])),
                        "properties": {"id": row["id"], "name": row["name"]},
                    })
            # Zip it
            zip_path = os.path.join(tmpdir, "features.zip")
            with zipfile.ZipFile(zip_path, "w") as zipf:
                for f in os.listdir(tmpdir):
                    if f.startswith("features."):
                        zipf.write(os.path.join(tmpdir, f), arcname=f)
            out_path = zip_path

        else:
            return Response({"error": "Unsupported format"}, status=400)

        return FileResponse(open(out_path, "rb"), as_attachment=True, filename=os.path.basename(out_path))