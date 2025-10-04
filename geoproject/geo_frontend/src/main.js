import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import naive from 'naive-ui'
import 'leaflet/dist/leaflet.css'
// Leaflet core CSS
import 'leaflet/dist/leaflet.css';

// Plugins CSS
import 'leaflet-fullscreen/dist/leaflet.fullscreen.css';
import 'leaflet-minimap/dist/Control.MiniMap.min.css';
import { createPinia } from 'pinia'
import { useAuthStore } from './stores/auth'



const app = createApp(App)

const pinia = createPinia()

app.use(pinia)          
app.use(router)
app.use(naive)
const authStore = useAuthStore()
authStore.checkTokenOnLoad()

app.mount('#app')
