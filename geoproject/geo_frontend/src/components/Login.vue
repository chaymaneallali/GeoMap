<template> 
  <div class="page-wrapper">
    <div class="login-box">
      <div class="logo-container">
        <img src="@/assets/logo.jpeg" alt="Company Logo" class="logo" />
      </div>
      <div class="form-container">
        <h2>Log In</h2>
        <form @submit.prevent="onLogin" class="login-form" aria-label="Login Form">
          <input
            v-model="username"
            placeholder="Username"
            required
            autocomplete="username"
            aria-label="Username"
          />
          <input
            v-model="password"
            type="password"
            placeholder="Password"
            required
            autocomplete="current-password"
            aria-label="Password"
          />
          <button type="submit" :disabled="loading" class="btn">
            <span v-if="!loading">Log In</span>
            <span v-else class="spinner"></span>
          </button>

          <transition name="fade">
            <p v-if="error" class="error">{{ error }}</p>
          </transition>
          <transition name="fade">
            <p v-if="success" class="success">{{ success }}</p>
          </transition>
        </form>

        <p class="signup-text">
          Don't have an account?
          <router-link to="/signup" class="signup-link">Sign up</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()

const username = ref('')
const password = ref('')
const error = ref(null)
const success = ref(null)
const loading = ref(false)

async function onLogin() {
  error.value = success.value = null
  loading.value = true
  try {
    await auth.login(username.value, password.value)
    success.value = "Logged in successfully!"
    setTimeout(() => router.push({ name: 'Home' }), 800)
  } catch {
    error.value = 'Invalid credentials'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600&display=swap');

html, body {
  height: 100%;
  margin: 0;
  overflow: hidden;
}

.page-wrapper {
  height: 100vh;
  background: linear-gradient(135deg, #f9f4ef 0%, #f0e5d8 100%);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 3rem 1rem;
  box-sizing: border-box;
  overflow: hidden;
}

.login-box {
  background: #ffffffdd;
  backdrop-filter: saturate(180%) blur(12px);
  display: flex;
  border-radius: 20px;
  max-width: 780px;
  width: 100%;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.logo-container {
  flex: 1.5;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 3rem 2.5rem;
  background: transparent;
}

.logo {
  max-width: 310px;
  max-height: 259px;
  object-fit: contain;
  user-select: none;
  filter: none;
}

.form-container {
  flex: 2;
  padding: 3rem 3.5rem;
  display: flex;
  flex-direction: column;
  justify-content: center;
  color: #3a3a3a;
  font-family: 'Montserrat', sans-serif;
}

h2 {
  font-family: 'Montserrat', sans-serif;
  font-weight: 600;
  font-size: 1.7rem;
  color: #d36c06;
  margin-bottom: 2rem;
  letter-spacing: 0.03em;
  text-align: center;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 1.2rem;
}

input {
  padding: 0.6rem 1rem;
  font-size: 1rem;
  border: 1.8px solid #d6b794;
  border-radius: 12px;
  outline-offset: 3px;
  transition: border-color 0.3s ease, box-shadow 0.3s ease;
  font-family: 'Montserrat', sans-serif;
  background-color: #ffffff; /* ✅ white background */
  color: #5a4c3a;
  text-align: center;
}

input::placeholder {
  color: #b8a68b;
  font-style: normal;
  text-align: center;
}

input:focus {
  border-color: #c47e14;
  box-shadow: 0 0 8px #c47e1433;
  background-color: #fffaf1;
}

.btn {
  background-color: #d36c06;
  color: white;
  font-weight: 600;
  font-size: 1.1rem;
  padding: 0.75rem;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  transition: background-color 0.25s ease;
  box-shadow: 0 4px 6px #d36c061a;
}

.btn:disabled {
  background-color: #e8b05d;
  cursor: not-allowed;
  box-shadow: none;
}

.btn:hover:not(:disabled) {
  background-color: #c45b00;
  box-shadow: 0 6px 10px #c45b0020;
}

.error {
  color: #a33333;
  font-weight: 600;
  margin-top: 1rem;
  font-size: 0.9rem;
  text-align: center;
}

.success {
  color: #3e6b3e;
  font-weight: 600;
  margin-top: 1rem;
  font-size: 0.9rem;
  text-align: center;
}

.signup-text {
  margin-top: 2rem;
  font-size: 0.95rem;
  color: #7b6e5a;
  text-align: center;
}

.signup-link {
  color: #d36c06;
  font-weight: 600;
  text-decoration: none;
  transition: color 0.3s ease;
}

.signup-link:hover {
  color: #c45b00;
}

/* Responsive */
@media (max-width: 768px) {
  .login-box {
    flex-direction: column;
    max-width: 420px;
  }
  .logo-container {
    padding: 2rem 1.5rem;
    flex: none;
  }
  .form-container {
    padding: 2rem 2rem;
  }
}

/* Spinner */
.spinner {
  display: inline-block;
  width: 1.3rem;
  height: 1.3rem;
  border: 3px solid white;
  border-top: 3px solid #d36c06;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
  margin: 0 auto;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Fade transitions for messages */
.fade-enter-active, .fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}
</style>
