<template>
  <div class="home-container">
    <!-- LEFT PANEL -->
    <div class="left-panel">
      <div class="logo-container">
        <img src="@/assets/logo.jpeg" alt="Company Logo" class="logo" />
      </div>

      <FileUpload @uploaded="onFileUploaded" />

      <div v-if="uploadedFile" class="uploaded-info">
        <p><strong>Uploaded:</strong> {{ uploadedFile.filename }}</p>
        <p>ID: {{ uploadedFile.id }}</p>
      </div>

      <!-- PREVIEW -->
      <PreviewTable
        v-if="previewData && uploadedFile.file_type !== 'shp'"
        :columns="previewData.columns"
        :rows="previewData.rows.slice(0, 5)"
      />

      <!-- COLUMN MAPPER -->
      <ColumnMapper
        v-if="previewData && uploadedFile.file_type !== 'shp'"
        :columns="previewData.columns"
        :fileId="uploadedFile.id"
        @imported="handleImportFromMapper"
      />

      <!-- SHP IMPORT -->
      <div v-if="uploadedFile && uploadedFile.file_type === 'shp'" class="shp-section">
        <label>Max Features to Import:</label>
        <input type="number" v-model.number="pointLimit" min="1" max="5000" class="point-limit" />
        <button @click="handleImport" :disabled="isImporting" class="import-btn">
          {{ isImporting ? "Importing..." : "Import SHP/ZIP" }}
        </button>
      </div>

      <button @click="handleLogout" class="logout-btn">Logout</button>
    </div>

    <!-- RIGHT PANEL -->
    <div class="right-panel">
      <MapView
        ref="mapView"
        :initial-features="allFiles"
        :new-features="importedGeoJSON"
        :new-file-name="uploadedFile?.filename"
        :new-file-id="uploadedFile?.id"
        @layerDeleted="onLayerDeleted"
      />
      <ExportButton :get-features="() => $refs.mapView.getVisibleFeatures()" />
    </div>
  </div>
</template>

<script>
import ExportButton from "@/components/ExportButton.vue";  
import FileUpload from "@/components/FileUpload.vue";
import MapView from "@/components/MapView.vue";
import PreviewTable from "@/components/PreviewTable.vue";
import ColumnMapper from "@/components/ColumnMapper.vue";
import { useAuthStore } from "@/stores/auth";
import api from "@/api/axios";

export default {
  name: "Home",
  components: { FileUpload, MapView, PreviewTable, ColumnMapper, ExportButton },
  data() {
    return {
      uploadedFile: null,
      previewData: null,
      pointLimit: 100,
      importedGeoJSON: null,
      allFiles: [],
      isImporting: false,
    };
  },
  async mounted() {
    await this.loadAllFiles();
  },
  methods: {
    async loadAllFiles() {
      try {
        const res = await api.get("/uploads/");
        if (!Array.isArray(res.data)) return;
        this.allFiles = [];
        for (const file of res.data) {
          try {
            let geoRes = await api.get(`/upload-file/${file.id}/geojson/`);
            let geojson = geoRes.data.geojson ?? geoRes.data.data ?? geoRes.data;
            if (geojson?.type === "FeatureCollection") {
              this.allFiles.push({
                fileId: file.id,
                fileName: file.filename || `File ${file.id}`,
                geojson,
              });
            }
          } catch (e) {
            console.error(`Failed to fetch geojson for file ${file.id}`, e);
          }
        }
      } catch (err) {
        console.error("Failed to load uploaded files", err);
      }
    },

    async handleLogout() {
      const authStore = useAuthStore();
      try {
        if (authStore.refreshToken) {
          await api.post("/auth/jwt/blacklist/", { refresh: authStore.refreshToken });
        }
      } catch (err) {
        console.error("Error blacklisting token:", err);
      } finally {
        authStore.accessToken = null;
        authStore.refreshToken = null;
        authStore.user = null;
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        this.$router.push({ name: "Login" });
      }
    },

    async onFileUploaded(fileData) {
      this.uploadedFile = fileData;
      this.previewData = null;
      if (fileData.file_type !== "shp") {
        try {
          const res = await api.get(`/upload-file/${fileData.id}/preview/`);
          this.previewData = res.data;
        } catch (err) {
          console.error("Preview fetch failed", err);
        }
      }
    },

    async handleImportFromMapper({ fileId, geomType, mapping, pointLimit }) {
      if (this.isImporting) return;
      this.isImporting = true;

      try {
        const res = await api.post("/import-file/", {
          fileId,
          geomType,
          mapping,
          pointLimit,
        });

        if (res.data.geojson) {
          this.importedGeoJSON = res.data.geojson;
          this.allFiles.push({
            fileId,
            fileName: this.uploadedFile.filename,
            geojson: res.data.geojson,
          });
        }
        alert(`${res.data.imported ?? res.data.geojson.features.length} features imported!`);
      } catch (err) {
        console.error("Import failed", err);
        alert("Import failed. Check console.");
      } finally {
        this.isImporting = false;
      }
    },
    getVisibleFeatures() {
  if (!this.$refs.mapView || !this.$refs.mapView.fileLayers) return [];
  return Object.values(this.$refs.mapView.fileLayers)
    .filter(l => l.isVisible)
    .flatMap(l => l.geojson.features);
},
    async handleImport() {
      if (!this.uploadedFile) return alert("No file uploaded.");
      await this.handleImportFromMapper({
        fileId: this.uploadedFile.id,
        geomType: this.uploadedFile.file_type === "shp" ? "shp" : "wkt",
        mapping: {},
        pointLimit: this.pointLimit,
      });
    },

    onLayerDeleted(fileId) {
      const targetId = String(fileId);
      this.allFiles = this.allFiles.filter(f => String(f.fileId) !== targetId);
      if (this.uploadedFile && String(this.uploadedFile.id) === targetId) {
        this.uploadedFile = null;
        this.previewData = null;
        this.pointLimit = 100;
        this.importedGeoJSON = null;
      }
    },
    
  },
};
</script>

<style scoped>
.home-container {
  display: flex;
  flex-direction: row;
  height: 100vh;
  background: #f7f8fa;
}

/* LEFT PANEL */
.left-panel {
  width: 30%;
  background: #fff;
  border-radius: 12px;
  border: 1px solid #eee;
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  overflow-y: auto;
}

.logo-container {
  display: flex;
  justify-content: center;
  margin-bottom: 1rem;
}

.logo {
  max-width: 120px;
  border-radius: 8px;
}

.uploaded-info {
  padding: 0.5rem 0.75rem;
  background: #fcfcfc;
  border-radius: 8px;
  font-size: 0.95rem;
  box-shadow: 0 2px 6px rgba(0,0,0,0.05);
}

/* RIGHT PANEL */
.right-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 0.5rem;
}

/* SHP IMPORT */
.shp-section,
.point-limit {
  margin-top: 0.5rem;
}

.import-btn,
.logout-btn {
  width: 100%;
  padding: 0.55rem 1rem;
  border: none;
  border-radius: 8px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.import-btn {
  background: #ff7f50;
  color: #fff;
  margin-top: 0.5rem;
}

.import-btn:hover {
  background: #e66e00;
}

.logout-btn {
  background: #ff7f50;
  color: #fff;
  margin-top: auto;
}

.logout-btn:hover {
  background: #e66e00;
}

/* RESPONSIVE */
@media (max-width: 900px) {
  .home-container {
    flex-direction: column;
  }
  .left-panel {
    width: 100%;
    border-radius: 0;
  }
  .right-panel {
    width: 100%;
    flex: unset;
    height: 60vh;
    margin-top: 1rem;
  }
}
</style>
