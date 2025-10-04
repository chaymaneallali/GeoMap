import { createRouter, createWebHistory } from 'vue-router'
import Home from '@/components/Home.vue'
import Login from '@/components/Login.vue'
import Signup from '@/components/Signup.vue'
import { jwtDecode } from 'jwt-decode'

const routes = [
  { path: '/', name: 'Home', component: Home, meta: { requiresAuth: true } },
  { path: '/login',  name: 'Login',  component: Login,  meta: { guestOnly: true } },
  { path: '/signup', name: 'Signup', component: Signup, meta: { guestOnly: true } },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

function isTokenValid(token) {
  try {
    const decoded = jwtDecode(token)
    const now = Date.now() / 1000 // current time in seconds
    return decoded.exp && decoded.exp > now
  } catch (e) {
    return false
  }
}

router.beforeEach((to, from, next) => {
  const accessToken = localStorage.getItem('access_token')
  const isAuthenticated = accessToken && isTokenValid(accessToken)

  if (!isAuthenticated) {
    // Clear any stale tokens
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }

  if (to.meta.requiresAuth && !isAuthenticated) {
    return next({ name: 'Login' })
  }
  if (to.meta.guestOnly && isAuthenticated) {
    return next({ name: 'Home' })
  }
  next()
})

export default router
