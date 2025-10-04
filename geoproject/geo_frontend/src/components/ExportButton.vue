<template>
  <div class="export-container">
    <!-- Main Export Button -->
    <div class="export-button-wrapper">
      <button class="export-main-btn" @click="showModal = true">Export Visible Features from the Map</button>
    </div>

    <!-- Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal-content">
        <h3 class="modal-title">Export Options</h3>

        <label class="modal-label">
          Format:
          <select v-model="format" class="modal-select">
            <option value="">--- Select ---</option>
            <option value="csv">CSV</option>
            <option value="excel">Excel (.xlsx)</option>
          </select>
        </label>

        <div class="buttons">
          <button @click="exportFeatures" :disabled="!format" class="confirm-btn">
            Export
          </button>
          <button @click="showModal = false" class="cancel-btn">Cancel</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "@/api/axios";

export default {
  name: "ExportButton",
  props: {
    getFeatures: { type: Function, required: true }
  },
  data() {
    return { showModal: false, format: "" };
  },
  methods: {
    async exportFeatures() {
      try {
        const features = this.getFeatures();
        if (!features.length) {
          alert("No visible features to export.");
          return;
        }

        const res = await api.post(
          "/export-features/",
          { features, format: this.format },
          { responseType: "blob" }
        );

        const blob = new Blob([res.data]);
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");

        let filename = "exported_features";
        if (this.format === "csv") filename += ".csv";
        else if (this.format === "excel") filename += ".xlsx";
        else if (this.format === "shp") filename += ".zip";

        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);

        this.showModal = false;
      } catch (err) {
        console.error(err);
        alert("Export failed, check console.");
      }
    }
  }
};
</script>

<style scoped>
/* Center the button properly */
.export-button-wrapper {
  display: flex;
  justify-content: center;
  margin: 1rem 0;
}

/* Export Button */
.export-main-btn {
  background: linear-gradient(135deg, #ff7f50, #ff944d);
  color: #fff;
  font-weight: 600;
  border: none;
  border-radius: 10px;
  padding: 0.6rem 1.4rem;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.12);
  cursor: pointer;
  transition: all 0.25s ease-in-out;
}

.export-main-btn:hover {
  background: linear-gradient(135deg, #ff944d, #ff7f50);
  transform: translateY(-2px) scale(1.03);
  box-shadow: 0 5px 12px rgba(0, 0, 0, 0.18);
}

.export-main-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.12);
}

/* Modal Overlay */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 9999 !important;
  animation: fadeIn 0.2s ease-in-out;
}

/* Modal Content */
.modal-content {
  background: #fff;
  padding: 1.5rem;
  border-radius: 14px;
  width: 320px;
  max-width: 90%;
  box-shadow: 0 8px 18px rgba(0, 0, 0, 0.15);
  animation: slideUp 0.25s ease;
  z-index: 10000 !important;
}

.modal-title {
  margin-bottom: 1rem;
  font-size: 1.2rem;
  font-weight: 700;
  color: #ff7f50;
  text-align: center;
}

.modal-label {
  display: block;
  margin-bottom: 1rem;
  font-size: 0.95rem;
  font-weight: 500;
  color: #444;
}

.modal-select {
  margin-top: 0.4rem;
  width: 100%;
  padding: 0.5rem;
  border-radius: 8px;
  border: 1px solid #ddd;
  outline: none;
  transition: border 0.2s ease;
}

.modal-select:focus {
  border-color: #ff7f50;
  box-shadow: 0 0 0 2px rgba(255, 127, 80, 0.25);
}

/* Modal Buttons */
.buttons {
  display: flex;
  justify-content: flex-end;
  gap: 0.6rem;
}

.confirm-btn {
  background: linear-gradient(135deg, #ff7f50, #ff944d);
  color: #fff;
  font-weight: 600;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  box-shadow: 0 3px 6px rgba(0, 0, 0, 0.15);
}

.confirm-btn:hover {
  background: linear-gradient(135deg, #ff944d, #ff7f50);
  box-shadow: 0 5px 10px rgba(0, 0, 0, 0.2);
}

.confirm-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.cancel-btn {
  background: #fff;
  color: #ff7f50;
  font-weight: 600;
  border: 1px solid #ff7f50;
  padding: 0.5rem 1rem;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.cancel-btn:hover {
  background: #ff7f50;
  color: #fff;
}

/* Animations */
@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideUp {
  from { transform: translateY(15px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}
</style>
