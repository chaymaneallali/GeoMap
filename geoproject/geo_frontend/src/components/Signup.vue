<template>
  <div class="page-wrapper">
    <div class="login-box">
      <div class="logo-container">
        <img src="@/assets/logo.jpeg" alt="Company Logo" class="logo" />
      </div>
      <div class="form-container">
        <h2>Sign Up</h2>
        <form @submit.prevent="onSignup" class="login-form">
          <input
            v-model="username"
            placeholder="Username"
            required
            autocomplete="username"
            :disabled="loading"
          />
          <input
            v-model="email"
            type="email"
            placeholder="Email"
            required
            autocomplete="email"
            :disabled="loading"
          />
          <input
            v-model="password"
            type="password"
            placeholder="Password"
            required
            autocomplete="new-password"
            :disabled="loading"
          />
          <input
            v-model="passwordConfirm"
            type="password"
            placeholder="Confirm Password"
            required
            autocomplete="new-password"
            :disabled="loading"
          />
          <button type="submit" :disabled="loading" class="btn">Sign Up</button>
          <p v-if="error" class="error">{{ error }}</p>
          <p v-if="success" class="success">{{ success }}</p>
        </form>
        <p class="signup-text">
          Already have an account?
          <router-link to="/login" class="signup-link">Log in</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const API = import.meta.env.VITE_API_URL || '/api'

const username = ref('')
const email = ref('')
const password = ref('')
const passwordConfirm = ref('')
const error = ref(null)
const success = ref(null)
const loading = ref(false)

async function onSignup() {
  error.value = success.value = null

  if (password.value !== passwordConfirm.value) {
    error.value = "Passwords don't match"
    return
  }

  loading.value = true
  try {
    await axios.post(`${API}/auth/users/`, {
      username: username.value,
      email: email.value,
      password: password.value,
      re_password: passwordConfirm.value,
    })
    success.value = 'Signup successful! Redirecting to login...'
    setTimeout(() => router.push('/login'), 1500)
  } catch (e) {
    error.value = e.response?.data
      ? Object.values(e.response.data).flat().join(' ')
      : 'Signup failed'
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
  font-style: normal; /* ✅ no italic */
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
</style>
