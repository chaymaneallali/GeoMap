<template>
  <div v-if="visible" class="confirm-backdrop" @click.self="cancel">
    <div class="confirm-card">
      <h3>{{ title }}</h3>
      <p>{{ message }}</p>
      <div class="confirm-actions">
        <button class="btn" @click="cancel">Cancel</button>
        <button class="btn danger" @click="confirm">Delete</button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: "ConfirmModal",
  props: {
    title: { type: String, default: "Confirm" },
    message: { type: String, default: "Are you sure?" },
    visible: { type: Boolean, default: false },
  },
  emits: ["update:visible", "confirmed"],
  methods: {
    cancel() {
      this.$emit("update:visible", false);
    },
    confirm() {
      this.$emit("update:visible", false);
      this.$emit("confirmed");
    },
  },
};
</script>

<style scoped>
.confirm-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(10, 10, 10, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1400;
}
.confirm-card {
  width: 360px;
  background: #fff;
  border-radius: 10px;
  padding: 1rem;
  box-shadow: 0 6px 28px rgba(0,0,0,0.18);
}
.confirm-card h3 { margin: 0 0 0.25rem 0; font-size: 1.05rem; }
.confirm-card p { margin: 0 0 1rem 0; color: #444; font-size: 0.95rem;}
.confirm-actions { display:flex; gap:0.5rem; justify-content:flex-end; }
.btn { padding: 0.4rem 0.75rem; border-radius:6px; border:1px solid #ddd; background:#fff; cursor:pointer; }
.btn.danger { background:#ff7f50; color:white; border-color:#e66a3b; }
</style>
