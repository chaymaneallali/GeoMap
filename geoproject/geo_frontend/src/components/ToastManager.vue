<template>
  <div class="toast-viewport">
    <div v-for="t in toasts" :key="t.id" :class="['toast', t.type]">
      <div class="toast-body">{{ t.message }}</div>
      <button class="toast-close" @click="dismiss(t.id)">×</button>
    </div>
  </div>
</template>

<script>
let idCounter = 1;
export default {
  name: "ToastManager",
  data() {
    return { toasts: [] };
  },
  methods: {
    toast(message, type = "info", ms = 3000) {
      const id = idCounter++;
      this.toasts.push({ id, message, type });
      if (ms > 0) setTimeout(() => this.dismiss(id), ms);
    },
    dismiss(id) {
      this.toasts = this.toasts.filter(t => t.id !== id);
    }
  }
};
</script>

<style scoped>
.toast-viewport {
  position: fixed;
  right: 16px;
  top: 16px;
  z-index: 1600;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.toast {
  min-width: 200px;
  padding: 0.6rem 0.8rem;
  border-radius: 8px;
  box-shadow: 0 6px 18px rgba(0,0,0,0.12);
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap: 8px;
  color: #111;
  font-size: 0.95rem;
}
.toast.info { background: #eef6ff; border-left: 4px solid #3b82f6; }
.toast.success { background: #ecfdf5; border-left: 4px solid #10b981; }
.toast.error { background: #fff2f0; border-left: 4px solid #ef4444; }
.toast-close { border: none; background: transparent; cursor:pointer; font-size: 1.1rem; line-height: 1; margin-left: 8px; }
</style>
