<template>
  <div class="map-wrapper" ref="mapWrapper">
    <ToastManager ref="toasts" />

    <ConfirmModal
      :visible="confirmVisible"
      title="Delete uploaded file"
      message="This will permanently delete the uploaded file and all features. Continue?"
      @update:visible="confirmVisible = $event"
      @confirmed="onConfirmDelete"
    />

    <!-- Draggable, collapsible panel (positioned inside mapWrapper) -->
    <div
      ref="panel"
      class="layer-panel"
      :class="{ collapsed }"
      :style="{ top: panelPos.top + 'px', left: panelPos.left + 'px' }"
      @pointerdown="onPointerDown"
      @click.stop
    >
      <div class="panel-header">
        <div class="header-left">
          <svg class="layers-icon" viewBox="0 0 24 24" width="18" height="18" aria-hidden>
            <path fill="currentColor" d="M12 2L1 7l11 5 11-5L12 2zm0 6.18L4.24 7 12 10.82 19.76 7 12 8.18zM1 13l11 5 11-5-11-5L1 13z"/>
          </svg>
          <span class="title">Layers</span>

          <span v-if="layersCount !== null" class="badge">{{ layersCount }}</span>
        </div>

        <div class="header-right">
          <label class="legend-toggle">
            <input type="checkbox" v-model="showLegend" />
            <span>Legend</span>
          </label>

          <button
            class="collapse-btn"
            :class="{ rotated: collapsed }"
            @click.stop.prevent="toggleCollapse"
            aria-label="Toggle layers"
            title="Collapse"
          >
            <svg width="12" height="12" viewBox="0 0 24 24"><path fill="currentColor" d="M7 10l5 5 5-5z"/></svg>
          </button>
        </div>
      </div>

      <div class="panel-body" v-show="!collapsed" ref="panelBody">
        <!-- Base layer & labels -->
        <div class="base-controls">
          <div class="base-title">Base Map</div>
          <div class="base-options">
            <label v-for="(label, key) in baseLabels" :key="key" class="base-option">
              <input type="radio" name="base" :value="key" v-model="baseSelection" @change="switchBaseLayer(key)" />
              <div class="base-meta">
                <div class="base-name">{{ label }}</div>
                <div class="base-sub">Preview</div>
              </div>
            </label>
          </div>


        </div>

        <hr class="divider" />

        <!-- Legend (compact) -->
        <div v-if="showLegend" class="legend">
          <div v-if="legendItems.length" class="legend-items">
            <div v-for="item in legendItems" :key="item.key" class="legend-row">
              <span class="swatch" :style="{ background: item.color, opacity: item.opacity }"></span>
              <span class="legend-text">{{ item.name }}</span>
            </div>
          </div>
          <div v-else class="no-layers">No visible layers for legend</div>
          <hr class="divider small" />
        </div>

        <!-- Layers with styling controls -->
        <div v-if="Object.keys(fileLayers).length" class="items">
          <div v-for="(layerObj, fileId) in fileLayers" :key="fileId" class="layer-item">
            <div class="left-col">
              <label class="layer-label">
                <input type="checkbox" v-model="layerObj.visible" @change="onToggleVisibility(fileId)" />
                <span class="layer-name">{{ layerObj.name }}</span>
              </label>

              <!-- inline color swatch -->
              <span class="inline-swatch" :style="{ background: (layerObj.style?.color || defaultColor), opacity: layerObj.style?.fillOpacity ?? 1 }"></span>
            </div>

            <div class="layer-actions">
              <button class="btn" title="Zoom to layer" @click="zoomToLayer(fileId)">🔍</button>
              <button class="btn" title="Style layer" @click="toggleStyleControls(fileId)">🎨</button>
              <button class="btn danger" title="Delete layer" @click="requestDelete(fileId)">🗑</button>
            </div>

            <!-- Style controls (expanded) -->
            <div v-if="layerObj.controlsShown" class="style-controls">
              <div class="control-row">
                <label>Color</label>
                <input type="color" v-model="layerObj.style.color" @input="applyStyleChange(fileId)" />
              </div>

              <div class="control-row">
                <label>Fill opacity</label>
                <input type="range" min="0" max="1" step="0.05" v-model.number="layerObj.style.fillOpacity" @input="applyStyleChange(fileId)" />
                <span class="small-val">{{ (layerObj.style.fillOpacity ?? 1).toFixed(2) }}</span>
              </div>

              <div class="control-row">
                <label>Stroke opacity</label>
                <input type="range" min="0" max="1" step="0.05" v-model.number="layerObj.style.opacity" @input="applyStyleChange(fileId)" />
                <span class="small-val">{{ (layerObj.style.opacity ?? 1).toFixed(2) }}</span>
              </div>

              <div class="control-row">
                <label>Radius</label>
                <input type="number" min="1" max="60" v-model.number="layerObj.style.radius" @input="applyStyleChange(fileId)" />
                <span class="small-val">px</span>
              </div>
            </div>
          </div>
        </div>

        <div v-else class="no-layers">No layers loaded</div>
      </div>
    </div>

    <!-- Map -->
    <div id="map" ref="mapEl" class="map"></div>
  </div>
</template>

<script>

import L from "leaflet";
import ConfirmModal from "@/components/ConfirmModal.vue";
import ToastManager from "@/components/ToastManager.vue";
import api from "@/api/axios";

// Fullscreen plugin
import "leaflet-fullscreen";
import "leaflet-fullscreen/dist/leaflet.fullscreen.css";

// MiniMap plugin
import "leaflet-minimap";
import "leaflet-minimap/dist/Control.MiniMap.min.js";
import "leaflet-minimap/dist/Control.MiniMap.min.css";

export default {
  name: "MapView",
  components: { ConfirmModal, ToastManager },
  props: {
    initialFeatures: { type: [Object, Array], default: () => [] },
    newFeatures: { type: Object, default: null },
    newFileName: { type: String, default: null },
    newFileId: { type: [String, Number], default: null },
  },
  data() {
    return {
      map: null,
      uploadsMeta: {},
      fileLayers: {},
      activeBaseLayer: null,

      // 👇 for minimap
      miniMapControl: null,
      miniMapLayer: null,

      confirmVisible: false,
      deleteTargetId: null,

      // panel state
      collapsed: false,
      panelPos: { top: 12, left: 12 },
      dragging: false,
      dragOffset: { x: 0, y: 0 },

      // cached container rect
      containerRect: null,

      // Basemap control state
      baseLayers: {},
      baseSelection: "carto_light",
      baseLabels: {
        carto_light: "Carto Light",
        carto_dark: "Carto Dark",
        esri_satellite: "ESRI Satellite",
        opentopo: "OpenTopoMap",
        osm: "OpenStreetMap",
      },
      currentBaseKey: null,
      labelsOverlayLayer: null,
      labelsOverlay: false,

      // legend and defaults
      showLegend: false,
      defaultColor: "#ff7f50",
    };
  },
  computed: {
    layersCount() {
      try {
        return Object.keys(this.fileLayers).length;
      } catch {
        return null;
      }
    },
    legendItems() {
      return Object.entries(this.fileLayers)
        .filter(([k, v]) => v.visible)
        .map(([k, v]) => ({
          key: k,
          name: v.name,
          color: v.style?.color || this.defaultColor,
          opacity: v.style?.fillOpacity ?? 1,
        }));
    },
  },
  watch: {
    newFeatures(geojson) {
      if (geojson && this.newFileId !== null) {
        const name = this.newFileName || `File ${this.newFileId}`;
        this.addFileLayer(this.newFileId, name, geojson, { fit: true });
        this.$refs.toasts?.toast(
          `Imported ${geojson.features?.length || 0} features`,
          "success"
        );
      }
    },
    initialFeatures: { handler() { this.rebuildLayersFromInitial(); }, deep: true },
  },
  async mounted() {
    this.initMap();
    this.initBaseLayers();
    await this.fetchUploadsMeta();
    this.rebuildLayersFromInitial();

    window.addEventListener("pointermove", this.onPointerMove, { passive: false });
    window.addEventListener("pointerup", this.onPointerUp);
    window.addEventListener("resize", this.onWindowResize);

    this.$nextTick(() => this.updateContainerRect());
  },
  beforeUnmount() {
    window.removeEventListener("pointermove", this.onPointerMove);
    window.removeEventListener("pointerup", this.onPointerUp);
    window.removeEventListener("resize", this.onWindowResize);
    if (this.map) this.map.remove();
  },
  methods: {
    // --- Map & base layers ---
    initMap() {
      this.map = L.map(this.$refs.mapEl, {
        zoomControl: true,
        fullscreenControl: true,
      }).setView([0, 0], 2);

      // Scale control
      L.control
        .scale({ position: "bottomleft", imperial: false, metric: true })
        .addTo(this.map);

      // Fullscreen button titles (optional)
      if (this.map.fullscreenControl) {
        this.map.fullscreenControl.options.title = {
          false: "Enter Fullscreen",
          true: "Exit Fullscreen",
        };
      }

      this.$refs.mapEl.style.borderRadius = "12px";
      this.$refs.mapEl.style.border = "2px solid #ff7f50";
      this.$nextTick(() => setTimeout(() => this.map.invalidateSize(), 200));
    },

    initBaseLayers() {
      const cartoLight = L.tileLayer(
        "https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}.png",
        {
          subdomains: "abcd",
          attribution:
            '&copy; <a href="https://carto.com">Carto</a> &copy; OpenStreetMap contributors',
        }
      );
      const cartoDark = L.tileLayer(
        "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}.png",
        {
          subdomains: "abcd",
          attribution:
            '&copy; <a href="https://carto.com">Carto</a> &copy; OpenStreetMap contributors',
        }
      );
      const esriSat = L.tileLayer(
        "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        {
          attribution:
            "Tiles &copy; Esri — Source: Esri, Maxar, Earthstar Geographics",
        }
      );
      const topo = L.tileLayer("https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png", {
        subdomains: "abc",
        attribution: "Map data: &copy; OpenTopoMap contributors",
      });
      const osm = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        subdomains: "abc",
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
      });

      const labels = L.tileLayer(
        "https://{s}.basemaps.cartocdn.com/rastertiles/voyager_labels/{z}/{x}/{y}.png",
        { subdomains: "abcd", attribution: "" }
      );

      this.baseLayers = {
        carto_light: cartoLight,
        carto_dark: cartoDark,
        esri_satellite: esriSat,
        opentopo: topo,
        osm: osm,
      };
      this.labelsOverlayLayer = labels;

      // set default base on main map
      this.setBaseLayer(this.baseSelection);

      // 🔹 Create MiniMap using the *same URL & options* as the selected base
      const base = this.baseLayers[this.baseSelection];
      this.miniMapLayer = L.tileLayer(base._url, { ...base.options });
      this.miniMapControl = new L.Control.MiniMap(this.miniMapLayer, {
        toggleDisplay: true,
        minimized: false,
        position: "bottomright",
      }).addTo(this.map);
    },

    setBaseLayer(key) {
      try {
        if (this.currentBaseKey && this.baseLayers[this.currentBaseKey]) {
          try {
            this.map.removeLayer(this.baseLayers[this.currentBaseKey]);
          } catch (e) {}
        }
        const layer = this.baseLayers[key];
        if (!layer) return;
        layer.addTo(this.map);
        this.currentBaseKey = key;

        if (this.labelsOverlay) this.labelsOverlayLayer.addTo(this.map);
      } catch (err) {
        console.error("setBaseLayer error:", err);
      }
    },

    switchBaseLayer(key) {
      this.baseSelection = key;
      this.setBaseLayer(key);

      // 🔄 Keep the MiniMap in sync with the main basemap
      if (this.miniMapControl) {
        const base = this.baseLayers[key];
        const newMini = L.tileLayer(base._url, { ...base.options });
        this.miniMapControl.changeLayer(newMini);
        this.miniMapLayer = newMini;
      }
    },

    toggleLabelsOverlay() {
      try {
        if (this.labelsOverlay) this.labelsOverlayLayer.addTo(this.map);
        else this.map.removeLayer(this.labelsOverlayLayer);
      } catch (e) {
        console.error("toggleLabelsOverlay error:", e);
      }
    },

    // --- Uploads metadata & initial layers ---
    async fetchUploadsMeta() {
      try {
        const res = await api.get("/uploads/?only_imported=true");
        if (Array.isArray(res.data)) {
          this.uploadsMeta = res.data.reduce(
            (acc, f) => ((acc[String(f.id)] = f), acc),
            {}
          );
        }
      } catch (err) {
        console.warn("Could not fetch uploads metadata:", err);
      }
    },

    rebuildLayersFromInitial() {
      Object.keys(this.fileLayers).forEach((k) => {
        try {
          this.map.removeLayer(this.fileLayers[k].layer);
        } catch (e) {}
      });
      this.fileLayers = {};

      if (Array.isArray(this.initialFeatures)) {
        this.initialFeatures.forEach((f) => {
          if (f && f.geojson)
            this.addFileLayer(f.fileId, f.fileName, f.geojson, { fit: false });
        });
        return;
      }
      if (this.initialFeatures && this.initialFeatures.type === "FeatureCollection") {
        const groups = {};
        for (const feat of this.initialFeatures.features || []) {
          const sid = feat?.properties?.source_file_id ?? "initial";
          const key = String(sid);
          if (!groups[key]) groups[key] = { type: "FeatureCollection", features: [] };
          groups[key].features.push(feat);
        }
        Object.entries(groups).forEach(([fileId, geojson]) => {
          const name =
            this.uploadsMeta?.[fileId]?.filename ||
            (fileId === "initial" ? "Uncategorized" : `File ${fileId}`);
          this.addFileLayer(fileId, name, geojson, { fit: false });
        });
      }
    },

    // --- Add layer with default style if missing ---
    addFileLayer(fileId, fileName, geojson, options = { fit: false }) {
      try {
        if (!geojson || geojson.type !== "FeatureCollection") return;
        const key = String(fileId);
        if (this.fileLayers[key]?.layer) {
          try {
            this.map.removeLayer(this.fileLayers[key].layer);
          } catch (e) {}
        }

        const featureCount = Array.isArray(geojson.features)
          ? geojson.features.length
          : 0;

        const style = {
          color: this.defaultColor,
          fillColor: this.defaultColor,
          fillOpacity: 0.8,
          opacity: 1,
          weight: 1,
          radius: 6,
        };

        const layer = L.geoJSON(geojson, {
          pointToLayer: (feature, latlng) =>
            L.circleMarker(latlng, {
              radius: style.radius,
              color: style.color,
              fillColor: style.fillColor,
              fillOpacity: style.fillOpacity,
              opacity: style.opacity,
              weight: style.weight,
            }),
          style: () => ({
            color: style.color,
            fillColor: style.fillColor,
            fillOpacity: style.fillOpacity,
            opacity: style.opacity,
            weight: style.weight,
          }),
        }).addTo(this.map);

        this.fileLayers = {
          ...this.fileLayers,
          [key]: {
            layer,
            name: `${fileName} (${featureCount})`,
            rawName: fileName,
            visible: true,
            count: featureCount,
            style,
            controlsShown: false,
          },
        };

        if (options.fit) {
          try {
            const bounds = layer.getBounds();
            if (bounds && bounds.isValid && bounds.isValid()) {
              this.map.fitBounds(bounds.pad(0.2));
            }
          } catch (e) {}
        }

        this.updateContainerRect();
        this.clampPanelToContainer();
      } catch (err) {
        console.error("addFileLayer error:", err);
      }
    },

    // Toggle layer visibility and persist
    onToggleVisibility(fileId) {
      const key = String(fileId);
      const obj = this.fileLayers[key];
      if (!obj || !obj.layer) return;

      const newVisible = !!obj.visible;
      newVisible ? this.map.addLayer(obj.layer) : this.map.removeLayer(obj.layer);

      api
        .patch(`/uploads/${key}/`, { is_visible: newVisible })
        .then(() =>
          this.$refs.toasts?.toast(
            `Layer ${obj.rawName} visibility saved`,
            "info",
            1200
          )
        )
        .catch((err) => {
          obj.visible = !newVisible;
          obj.visible ? this.map.addLayer(obj.layer) : this.map.removeLayer(obj.layer);
          this.fileLayers = { ...this.fileLayers };
          this.$refs.toasts?.toast("Failed saving visibility", "error");
          console.error(err);
        });
    },

    // Zoom to layer
    zoomToLayer(fileId) {
      const obj = this.fileLayers[String(fileId)];
      if (!obj?.layer) return;
      const bounds = obj.layer.getBounds();
      if (bounds?.isValid?.()) this.map.fitBounds(bounds.pad(0.2));
      else {
        const layers = obj.layer.getLayers && obj.layer.getLayers();
        if (layers?.length && layers[0].getLatLng) this.map.setView(layers[0].getLatLng(), 12);
      }
    },

    // Delete flow (confirm handled elsewhere)
    requestDelete(fileId) {
      this.deleteTargetId = fileId;
      this.confirmVisible = true;
    },

    async onConfirmDelete() {
      const key = String(this.deleteTargetId);
      const obj = this.fileLayers[key];
      if (!obj) return;
      this.confirmVisible = false;
      try { this.map.removeLayer(obj.layer); } catch (e) {}
      const backup = { ...this.fileLayers };
      delete backup[key];
      this.fileLayers = backup;
      try {
        const resp = await api.delete(`/uploads/${key}/`);
        if ([200, 202, 204].includes(resp?.status) || resp?.status === 404 || typeof resp?.status === "undefined") {
          this.$refs.toasts?.toast(`Deleted ${obj.rawName}`, "success");
          this.$emit("layerDeleted", Number(key));
        } else {
          throw new Error(`Unexpected status ${resp.status}`);
        }
      } catch (err) {
        this.fileLayers = { ...this.fileLayers, [key]: obj };
        try { obj.layer.addTo(this.map); } catch (e) {}
        this.$refs.toasts?.toast("Delete failed. See console.", "error");
        console.error(err);
      }
    },

    // ---------------- Styling controls ----------------
    toggleStyleControls(fileId) {
      const key = String(fileId);
      const obj = this.fileLayers[key];
      if (!obj) return;
      this.fileLayers = {
        ...this.fileLayers,
        [key]: { ...obj, controlsShown: !obj.ontrolsShown },
      };
      this.$nextTick(() => {
        this.updateContainerRect();
        this.clampPanelToContainer();
      });
    },

    applyStyleChange(fileId) {
      const key = String(fileId);
      const obj = this.fileLayers[key];
      if (!obj || !obj.layer) return;

      const s = obj.style || {};
      try {
        obj.layer.eachLayer((ly) => {
          if (ly.setStyle) {
            const styleObj = {
              color: s.color,
              fillColor: s.fillColor ?? s.color,
              fillOpacity: typeof s.fillOpacity === "number" ? s.fillOpacity : 1,
              opacity: typeof s.opacity === "number" ? s.opacity : 1,
              weight: s.weight ?? 1,
            };
            try { ly.setStyle(styleObj); } catch (e) {}
          }
          if (ly.setRadius && typeof s.radius === "number") {
            try { ly.setRadius(s.radius); } catch (e) {}
          }
        });
      } catch (err) {
        console.error("applyStyleChange error:", err);
      }

      this.fileLayers = { ...this.fileLayers, [key]: { ...obj } };
    },

    // ---------------- Drag & collapse ----------------
    updateContainerRect() {
      try {
        this.containerRect = this.$refs.mapWrapper.getBoundingClientRect();
      } catch (e) {
        this.containerRect = null;
      }
    },

    onPointerDown(ev) {
      if (ev.button && ev.button !== 0) return;
      if (ev.target.closest(".collapse-btn")) return;

      this.updateContainerRect();
      const panelEl = this.$refs.panel;
      if (!panelEl || !this.containerRect) return;
      const rect = panelEl.getBoundingClientRect();
      this.dragging = true;
      this.dragOffset.x = ev.clientX - rect.left;
      this.dragOffset.y = ev.clientY - rect.top;
      try { ev.target.setPointerCapture && ev.target.setPointerCapture(ev.pointerId); } catch (e) {}
      ev.preventDefault();
    },

    onPointerMove(ev) {
      if (!this.dragging) return;
      if (!this.containerRect) this.updateContainerRect();
      const panelEl = this.$refs.panel;
      const mapRect = this.containerRect;
      if (!panelEl || !mapRect) return;
      const clientX = ev.clientX;
      const clientY = ev.clientY;
      let left = clientX - mapRect.left - this.dragOffset.x;
      let top = clientY - mapRect.top - this.dragOffset.y;
      left = Math.max(0, Math.min(left, mapRect.width - panelEl.offsetWidth));
      top = Math.max(0, Math.min(top, mapRect.height - panelEl.offsetHeight));
      this.panelPos.left = Math.round(left);
      this.panelPos.top = Math.round(top);
      ev.preventDefault();
    },

    onPointerUp(ev) {
      if (!this.dragging) return;
      this.dragging = false;
      try { ev.target.releasePointerCapture && ev.target.releasePointerCapture(ev.pointerId); } catch (e) {}
      this.clampPanelToContainer();
    },

    clampPanelToContainer() {
      if (!this.containerRect) this.updateContainerRect();
      const panelEl = this.$refs.panel;
      const mapRect = this.containerRect;
      if (!panelEl || !mapRect) return;
      const maxLeft = Math.max(0, mapRect.width - panelEl.offsetWidth);
      const maxTop = Math.max(0, mapRect.height - panelEl.offsetHeight);
      this.panelPos.left = Math.min(Math.max(0, this.panelPos.left), maxLeft);
      this.panelPos.top = Math.min(Math.max(0, this.panelPos.top), maxTop);
    },

    toggleCollapse() {
      this.collapsed = !this.collapsed;
      this.$nextTick(() => {
        this.updateContainerRect();
        this.clampPanelToContainer();
      });
    },

    onWindowResize() {
      this.updateContainerRect();
      this.clampPanelToContainer();
    },
    
getVisibleFeatures() {
  return Object.values(this.fileLayers)
    .filter(l => l.visible && l.layer && l.layer.toGeoJSON)
    .flatMap(l => {
      const gj = l.layer.toGeoJSON();
      return gj.type === "FeatureCollection" ? gj.features : [gj];
    });
},

  },
};

</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

:root{
  --primary: #ff6f3c;
  --primary-2: #ff8b56;
  --muted: #6b7280;
  --card-border: rgba(16,24,40,0.06);
  --header-dark-1: #111827; /* dark slate */
  --header-dark-2: #0f1724; /* slightly softer */
}

.map-wrapper { position: relative; height: 100%; width: 100%; display:flex; flex-direction:column; font-family: "Inter", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial; color:#111827; }
.map { flex: 1; height: 100%; border-radius: 12px; background: linear-gradient(180deg,#f7f8fa,#f3f4f6); }

.layer-panel { position:absolute; top:12px; left:12px; width:320px; max-width:calc(100% - 24px); background: rgba(255,255,255,0.98); border-radius:14px; border:1px solid var(--card-border); box-shadow:0 12px 40px rgba(15,23,42,0.12); z-index:1000; cursor:grab; user-select:none; overflow:hidden; transition: width 180ms cubic-bezier(.2,.9,.28,1), height 160ms ease, transform 120ms ease; display:flex; flex-direction:column; backdrop-filter: blur(6px); }
.layer-panel.collapsed { width:auto; min-width:72px; padding-left:10px; padding-right:10px; }

/* HEADER: background stays dark but text is black per request */
.panel-header {
  display:flex;
  align-items:center;
  justify-content:space-between;
  padding:10px 12px;
  gap:10px;
  background: linear-gradient(90deg, var(--header-dark-1), var(--header-dark-2));
  color: #000; /* <- changed to black */
  border-radius:12px 12px 0 0;
  font-weight:600;
  font-size:14px;
  box-shadow: inset 0 -6px 10px rgba(255,255,255,0.02);
}

/* left side of header with small icon + title */
.header-left { display:flex; align-items:center; gap:10px; }
/* keep icon in orange; text black */
.layers-icon { opacity:0.98; fill: var(--primary); transform: translateY(-1px); }
.title { white-space:nowrap; font-size:13px; letter-spacing:0.1px; color: #000; }

/* badge: orange accent on header; text black for readability */
.badge { margin-left:6px; background: var(--primary); color:#000; font-weight:700; font-size:12px; padding:4px 8px; border-radius:999px; display:inline-block; min-width:26px; text-align:center; box-shadow: 0 2px 8px rgba(0,0,0,0.18); }

.header-right { display:flex; align-items:center; gap:8px; }
/* legend toggle text now black */
.legend-toggle { display:flex; gap:6px; align-items:center; font-size:13px; color: #000; }
.legend-toggle input { width:16px; height:16px; }

.collapse-btn { display:inline-flex; align-items:center; justify-content:center; background: rgba(255,255,255,0.06); border:0; color:black; font-size:13px; cursor:pointer; padding:6px; border-radius:8px; transition: transform 160ms ease, background 160ms ease; }
.collapse-btn:hover { background: rgba(255,255,255,0.09); transform: translateY(-1px); }
.collapse-btn.rotated { transform: rotate(90deg); }

.panel-body { padding:12px; max-height:56vh; overflow-y:auto; background: linear-gradient(180deg, rgba(255,255,255,0.98), rgba(250,250,250,0.98)); }

/* base controls */
.base-controls { display:flex; flex-direction:column; gap:8px; margin-bottom:8px; }
.base-title { font-size:12px; color: var(--muted); font-weight:600; margin-bottom:4px; }
.base-options { display:flex; flex-direction:column; gap:6px; }
.base-option { display:flex; align-items:center; gap:10px; padding:6px 8px; border-radius:8px; cursor:pointer; transition: background 140ms; }
.base-option:hover { background: rgba(15,23,42,0.02); }
.base-option input[type="radio"] { width:16px; height:16px; }
.base-meta { display:flex; flex-direction:column; }
.base-name { font-size:13px; font-weight:600; color:#0f172a; }
.base-sub { font-size:11px; color:var(--muted); }

.labels-checkbox { display:flex; align-items:center; gap:10px; font-size:13px; color:var(--muted); padding:6px 8px; border-radius:8px; }
.divider { border:none; border-top:1px solid rgba(15,23,42,0.04); margin:8px 0; }
.divider.small { margin:6px 0; }

/* legend */
.legend { padding:6px 0 10px 0; }
.legend-items { display:flex; flex-direction:column; gap:8px; }
.legend-row { display:flex; align-items:center; gap:8px; }
.swatch { display:inline-block; width:18px; height:12px; border-radius:3px; border:1px solid rgba(0,0,0,0.06); }
.legend-text { font-size:13px; color:#111827; }

/* layers list */
.items { display:flex; flex-direction:column; gap:10px; }
.layer-item { display:flex; flex-direction:column; gap:8px; padding:8px 10px; border-radius:10px; transition: background 120ms, transform 100ms; border:1px solid rgba(15,23,42,0.03); }
.layer-item:hover { background: rgba(255,111,60,0.03); transform: translateY(-1px); }

.left-col { display:flex; align-items:center; gap:12px; }
.inline-swatch { width:14px; height:14px; border-radius:4px; border:1px solid rgba(0,0,0,0.06); display:inline-block; }

.layer-label { display:flex; align-items:center; gap:10px; font-size:13px; color:#0f172a; }
.layer-name { font-weight:600; font-size:13px; }

.layer-actions { display:flex; gap:8px; margin-left:auto; }
.btn { background:white; border:1px solid rgba(15,23,42,0.06); padding:6px 10px; border-radius:9px; cursor:pointer; font-size:13px; transition: all 140ms ease; display:inline-flex; align-items:center; justify-content:center; }
.btn:hover { transform: translateY(-2px); box-shadow: 0 8px 20px rgba(15,23,42,0.06); }
.btn.danger { background: linear-gradient(180deg,#fff7f6,#fff0ef); border-color: rgba(255,111,60,0.14); color:#b33; }

.style-controls { display:flex; flex-direction:column; gap:8px; padding-top:6px; border-top:1px dashed rgba(15,23,42,0.03); margin-top:6px; }
.control-row { display:flex; align-items:center; gap:10px; justify-content:flex-start; }
.control-row label { min-width:86px; font-size:13px; color:#374151; }
.control-row input[type="color"] { width:44px; height:30px; border:0; padding:0; border-radius:6px; }
.control-row input[type="range"] { flex:1; }
.small-val { font-size:12px; color:var(--muted); min-width:36px; text-align:right; }

/* empty state */
.no-layers { padding:10px; color: var(--muted); font-size:13px; text-align:center; }

/* responsiveness */
@media (max-width:900px) {
  .layer-panel { width:78%; left:10px; position: absolute;
  top: 12px;
  left: 12px;
  z-index: 1000; /* Make sure it's above Leaflet layers */
  transition: top 0.2s, left 0.2s;}
  .layer-panel.collapsed { width:auto; left:10px; top:10px; }
  .panel-body { max-height:40vh; padding:10px; }
}
.leaflet-container:-webkit-full-screen .layer-panel,
.leaflet-container:-moz-full-screen .layer-panel,
.leaflet-container:-ms-fullscreen .layer-panel,
.leaflet-container:fullscreen .layer-panel {
  position: fixed;
  top: 12px;
  left: 12px;
  z-index: 10000; 
}
</style>
