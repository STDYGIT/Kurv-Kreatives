<template>
  <div id="app-shell">
    <AppHeader />
    <main class="main-content">
      <RouterView v-slot="{ Component, route }">
        <Transition name="page" mode="out-in">
          <component :is="Component" :key="route.fullPath" />
        </Transition>
      </RouterView>
    </main>
    <AppFooter v-if="!isAdminPage" />
  </div>
</template>

<script setup>
import { computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useAuth, useUser } from '@clerk/vue'
import { setTokenGetter, api } from './api.js'
import { useKurvStore } from './stores/store.js'
import AppHeader from './components/Header.vue'
import AppFooter from './components/Footer.vue'

const route = useRoute()
const isAdminPage = computed(() => route.path.startsWith('/admin'))

const { isSignedIn, getToken } = useAuth()
const { user } = useUser()
const store = useKurvStore()

// Wire Clerk's getToken into our global api client
setTokenGetter(getToken)

/**
 * Sync user to our DB after Clerk sign-in.
 * Clerk often reports isSignedIn=true before getToken() is ready,
 * so we retry with increasing delays until the token is available.
 */
async function syncUserWithRetry(email, name, phone, imageUrl, attempt = 1) {
  const MAX_ATTEMPTS = 5
  const DELAY_MS = [0, 500, 1000, 2000, 3000] // delays before each attempt

  if (attempt > 1) {
    await new Promise(r => setTimeout(r, DELAY_MS[attempt - 1] || 2000))
  }

  try {
    const dbUser = await api.post('/users/sync', { email, name, phone, image_url: imageUrl }, true)
    console.log(`[App] ✅ User synced to DB (attempt ${attempt}):`, dbUser)
    store.setDbUser(dbUser)
  } catch (err) {
    console.warn(`[App] Sync attempt ${attempt}/${MAX_ATTEMPTS} failed:`, err.message)
    if (attempt < MAX_ATTEMPTS) {
      return syncUserWithRetry(email, name, phone, attempt + 1)
    }
    console.error('[App] ❌ User sync failed after all retries:', err.message)
  }
}

// Every time auth state or user object changes, sync to our DB
watch(
  [() => isSignedIn.value, () => user.value],
  async ([signedIn, currentUser]) => {
    if (signedIn && currentUser) {
      const email = currentUser.primaryEmailAddress?.emailAddress
      const name  = currentUser.fullName
      const phone = currentUser.primaryPhoneNumber?.phoneNumber
      const imageUrl = currentUser.imageUrl

      if (!email) return

      await syncUserWithRetry(email, name, phone, imageUrl)
    } else if (!signedIn) {
      store.setDbUser(null)
    }
  },
  { immediate: true }
)
</script>
