<template>
  <div class="file-upload-wrapper">
    <div
      class="drop-area"
      @dragover.prevent
      @drop.prevent="handleDrop"
      @click="$refs.fileInput.click()"
    >
      <input type="file" @change="handleFile" ref="fileInput" hidden />

      <svg
        xmlns="http://www.w3.org/2000/svg"
        class="folder-icon"
        viewBox="0 0 24 24"
        fill="none"
        stroke="#f06c00"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
      >
        <path d="M3 7h5l2 3h11v9a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2z" />
      </svg>

      <p class="title">Drag & drop file here</p>
      <p class="subtitle">or click to select</p>
      <p class="upload-label">Upload File</p>

      <span v-if="uploading" class="spinner"></span>
    </div>
  </div>
</template>

<script>
import api from "@/api/axios";

export default {
  name: "FileUpload",
  emits: ["uploaded"],
  data() {
    return {
      uploading: false,
    };
  },
  methods: {
    async handleFile(e) {
      const file = e.target.files[0];
      if (file) this.upload(file);
    },
    async handleDrop(e) {
      const file = e.dataTransfer.files[0];
      if (file) this.upload(file);
    },
    async upload(file) {
      this.uploading = true;
      const formData = new FormData();
      formData.append("file", file);
      try {
        const res = await api.post("/upload-file/", formData, {
          headers: { "Content-Type": "multipart/form-data" },
        });
        this.$emit("uploaded", res.data);
      } catch (err) {
        console.error("Upload failed", err);
        alert("Upload failed");
      } finally {
        this.uploading = false;
      }
    },
  },
};
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600&display=swap');

.file-upload-wrapper {
  font-family: 'Montserrat', sans-serif;
  display: flex;
  justify-content: center;
  margin: 2rem auto;
  max-width: 600px; /* wider */
}

.drop-area {
  background: #fff;
  border: 1.8px dashed #ddd;
  border-radius: 12px;
  padding: 1.5rem 1rem; /* shorter height */
  text-align: center;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
  transition: border-color 0.3s ease, transform 0.2s ease, box-shadow 0.2s ease;
  width: 100%;
  display: flex;
  flex-direction: row; /* icon + text side by side */
  align-items: center;
  justify-content: center;
  gap: 1rem;
}

.drop-area:hover {
  border-color: #f06c00;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.06);
}

.folder-icon {
  width: 40px;
  height: 40px;
}

.title {
  font-weight: 500;
  color: #333;
  margin: 0;
}

.subtitle {
  color: #777;
  font-size: 0.85rem;
  margin: 0;
}

.upload-label {
  font-size: 0.75rem;
  color: #aaa;
  font-weight: 500;
  margin-top: 0.2rem;
}

.spinner {
  display: inline-block;
  width: 1.3rem;
  height: 1.3rem;
  border: 3px solid #f06c00;
  border-top: 3px solid transparent;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
  margin-left: 1rem;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* Responsive */
@media (max-width: 500px) {
  .file-upload-wrapper {
    margin: 1rem;
  }
  .drop-area {
    flex-direction: column;
    padding: 1rem;
  }
}
</style>
