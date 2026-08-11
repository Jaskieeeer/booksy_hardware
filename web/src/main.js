import { createApp } from 'vue'
import { createPinia } from 'pinia'
import './style.css'
import App from './App.vue'
import router from './router'
import { useAuthStore } from './stores/auth'

const app = createApp(App)

app.use(createPinia())

// Rehydrate/validate `user` from a surviving token before the router is even
// installed. vue-router fires its initial navigation (and beforeEach guard)
// as soon as app.use(router) runs, independent of app.mount() — so awaiting
// init() only before mount() still lets the guard run against stale
// pre-init auth state. Installing the router after init() resolves is what
// actually closes that race.
async function bootstrap() {
  await useAuthStore().init()
  app.use(router)
  app.mount('#app')
}

bootstrap()
