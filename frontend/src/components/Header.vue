<template>
  <header class="header" :class="{ 'header-scrolled': scrolled && !isAdminPage, 'header-admin': isAdminPage }">
    <div class="container header-inner">
      <!-- Logo -->
      <RouterLink to="/" class="logo-link">
        <img src="/logo.png" alt="Kurv Kreatives" class="logo-img" />
        <div class="logo-text">
          <span class="logo-brand">KURV</span>
          <span class="logo-sub">KREATIVES</span>
        </div>
      </RouterLink>

      <!-- Desktop Nav (hidden on admin page) -->
      <nav class="nav-desktop" v-if="!isAdminPage">
        <RouterLink to="/" class="nav-link" :class="{ active: route.path === '/' }">Home</RouterLink>
        <RouterLink to="/shop" class="nav-link" :class="{ active: route.path === '/shop' }">Shop</RouterLink>
        <RouterLink v-if="isSignedIn" to="/orders" class="nav-link" :class="{ active: route.path === '/orders' }">My Orders</RouterLink>
        <RouterLink v-if="store.dbUser?.is_admin" to="/admin" class="nav-link nav-link-partner" :class="{ active: route.path.startsWith('/admin') }">
          <TruckIcon :size="14" />
          Admin
        </RouterLink>
        <div v-else-if="isSignedIn && !store.dbUser" class="nav-link nav-link-partner" style="opacity: 0.6; cursor: wait;">
          <LoaderIcon :size="14" class="animate-spin" style="animation: spin 1s linear infinite;" />
          Wait for Admin...
        </div>
      </nav>

      <!-- Admin page: show minimal breadcrumb label -->
      <div v-if="isAdminPage" class="admin-label">
        <span>Admin Portal</span>
      </div>

      <!-- Right Actions -->
      <div class="header-actions">
        <template v-if="isSignedIn">
          <RouterLink to="/profile" class="profile-avatar" title="My Profile" id="header-profile-btn">
            <img v-if="store.dbUser?.profile_image_url" :src="store.dbUser.profile_image_url" alt="Profile" />
            <UserIcon v-else :size="20" />
          </RouterLink>
        </template>
        <template v-else>
          <SignInButton mode="modal">
            <button class="signin-trigger">Sign In</button>
          </SignInButton>
        </template>
        <RouterLink v-if="!store.dbUser?.is_admin" to="/cart" class="cart-btn" id="header-cart-btn">
          <ShoppingBagIcon :size="20" />
          <span class="cart-count" v-if="store.cartCount > 0">{{ store.cartCount }}</span>
        </RouterLink>
      </div>

      <!-- Mobile Menu Toggle — hidden on admin (admin has its own sidebar) -->
      <button v-if="!isAdminPage" class="mobile-toggle" @click="mobileOpen = !mobileOpen" id="mobile-menu-toggle">
        <MenuIcon :size="22" v-if="!mobileOpen" />
        <XIcon :size="22" v-else />
      </button>
    </div>

    <!-- Mobile Nav (not on admin page) -->
    <Transition name="mobile-nav">
      <div v-if="mobileOpen && !isAdminPage" class="mobile-nav">
        <RouterLink to="/" class="mobile-nav-link" @click="mobileOpen = false">Home</RouterLink>
        <RouterLink to="/shop" class="mobile-nav-link" @click="mobileOpen = false">Shop</RouterLink>
        <RouterLink v-if="isSignedIn" to="/orders" class="mobile-nav-link" @click="mobileOpen = false">My Orders</RouterLink>
        <RouterLink to="/profile" class="mobile-nav-link" @click="mobileOpen = false" v-if="isSignedIn">My Profile</RouterLink>
        <RouterLink to="/cart" class="mobile-nav-link" @click="mobileOpen = false">Cart ({{ store.cartCount }})</RouterLink>
        <RouterLink v-if="store.dbUser?.is_admin" to="/admin" class="mobile-nav-link" @click="mobileOpen = false">Admin</RouterLink>
      </div>
    </Transition>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { ShoppingBagIcon, MenuIcon, XIcon, TruckIcon, UserIcon, LoaderIcon } from 'lucide-vue-next'
import { SignInButton, useAuth } from '@clerk/vue'
import { useKurvStore } from '../stores/store.js'

const store = useKurvStore()
const route = useRoute()
const scrolled = ref(false)
const mobileOpen = ref(false)
const { isSignedIn } = useAuth()

const isAdminPage = computed(() => route.path.startsWith('/admin'))

function handleScroll() {
  scrolled.value = window.scrollY > 20
}
onMounted(() => window.addEventListener('scroll', handleScroll))
onUnmounted(() => window.removeEventListener('scroll', handleScroll))
</script>

<style scoped>
.header {
  position: fixed;
  top: 0; left: 0; right: 0;
  z-index: 1000;
  height: var(--header-h);
  background: rgba(250, 249, 247, 0.85);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-bottom: 1px solid transparent;
  transition: all var(--duration-base) var(--ease-out);
}
.header-scrolled {
  background: rgba(255, 255, 255, 0.95);
  border-bottom-color: var(--clr-border);
  box-shadow: var(--shadow-sm);
}

/* Admin header — dark navy to match sidebar */
.header-admin {
  background: #1a1a2e !important;
  border-bottom-color: rgba(255,255,255,0.06) !important;
  box-shadow: 0 2px 16px rgba(0,0,0,0.25) !important;
  backdrop-filter: none;
}
.header-admin .logo-brand { color: #ffffff; }
.header-admin .logo-sub { color: #e8703a; }
.header-admin .nav-link {
  color: rgba(255,255,255,0.65);
}
.header-admin .nav-link:hover {
  background: rgba(255,255,255,0.08);
  color: #ffffff;
}
.header-admin .nav-link.active {
  background: rgba(255,255,255,0.12);
  color: #ffffff;
}
.header-admin .nav-link-partner {
  background: rgba(232,112,58,0.15);
  color: #e8703a;
}
.header-admin .nav-link-partner.active,
.header-admin .nav-link-partner:hover {
  background: #e8703a;
  color: #ffffff;
}
.header-admin .icon-btn,
.header-admin .cart-btn {
  background: rgba(255,255,255,0.08);
  border-color: rgba(255,255,255,0.1);
  color: rgba(255,255,255,0.8);
}
.header-admin .icon-btn:hover,
.header-admin .cart-btn:hover {
  background: rgba(255,255,255,0.15);
  color: #ffffff;
}
.header-admin .mobile-toggle { color: rgba(255,255,255,0.8); }
.header-admin .mobile-nav {
  background: #1e2340;
  border-bottom-color: rgba(255,255,255,0.08);
}
.header-admin .mobile-nav-link { color: rgba(255,255,255,0.75); }
.header-admin .mobile-nav-link:hover {
  background: rgba(255,255,255,0.08);
  color: #ffffff;
}
.header-inner {
  display: flex;
  align-items: center;
  height: 100%;
  gap: var(--space-6);
}

/* Logo */
.logo-link { display: flex; align-items: center; gap: var(--space-3); text-decoration: none; flex-shrink: 0; }
.logo-img { height: 40px; width: 40px; object-fit: contain; border-radius: 50%; }
.logo-text { display: flex; flex-direction: column; line-height: 1; }
.logo-brand { font-size: 0.95rem; font-weight: 800; color: var(--clr-slate); letter-spacing: 0.08em; }
.logo-sub { font-size: 0.6rem; font-weight: 500; color: var(--clr-orange); letter-spacing: 0.15em; }

/* Nav */
.nav-desktop { display: flex; align-items: center; gap: var(--space-2); margin: 0 auto; }
.nav-link {
  display: flex; align-items: center; gap: 6px;
  padding: 8px 16px;
  border-radius: var(--radius-full);
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--clr-text-secondary);
  text-decoration: none;
  transition: all var(--duration-fast) var(--ease-out);
}
.nav-link:hover { background: var(--clr-cream); color: var(--clr-slate); }
.nav-link.active { background: var(--clr-slate); color: white; }
.nav-link-partner { background: rgba(232,96,52,.08); color: var(--clr-orange-dark); }
.nav-link-partner:hover { background: var(--clr-orange); color: white; }
.nav-link-partner.active { background: var(--clr-orange); color: white; }

/* Actions */
.header-actions { display: flex; align-items: center; gap: var(--space-3); flex-shrink: 0; }
.icon-btn, .cart-btn, .profile-avatar {
  position: relative;
  display: flex; align-items: center; justify-content: center;
  width: 44px; height: 44px;
  border-radius: var(--radius-md);
  background: var(--clr-cream);
  color: var(--clr-slate);
  text-decoration: none;
  transition: all var(--duration-fast) var(--ease-out);
  border: 1px solid var(--clr-border);
  overflow: hidden;
}
.icon-btn:hover, .cart-btn:hover, .profile-avatar:hover { background: var(--clr-slate); color: white; border-color: var(--clr-slate); }
.profile-avatar img { width: 100%; height: 100%; object-fit: cover; }
@keyframes spin { 100% { transform: rotate(360deg); } }
.signin-trigger {
  padding: 8px 16px;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--clr-white);
  background: var(--clr-slate);
  border: 1px solid var(--clr-slate);
  border-radius: var(--radius-full);
  cursor: pointer;
  transition: all var(--duration-fast) var(--ease-out);
}
.signin-trigger:hover {
  background: var(--clr-orange);
  border-color: var(--clr-orange);
}
.cart-count {
  position: absolute; top: -6px; right: -6px;
  width: 18px; height: 18px;
  background: var(--clr-orange);
  color: white;
  font-size: 0.65rem;
  font-weight: 700;
  border-radius: var(--radius-full);
  display: flex; align-items: center; justify-content: center;
  border: 2px solid var(--clr-white);
  animation: scaleIn 0.2s var(--ease-out);
}

/* Admin label in header */
.admin-label {
  margin: 0 auto;
  font-size: 0.85rem;
  font-weight: 600;
  color: rgba(255,255,255,0.5);
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

/* Mobile */
.mobile-toggle {
  display: none;
  background: none; border: none;
  color: var(--clr-slate); cursor: pointer;
  padding: var(--space-2);
}
.mobile-nav {
  position: absolute;
  top: var(--header-h); left: 0; right: 0;
  background: var(--clr-white);
  border-bottom: 1px solid var(--clr-border);
  padding: var(--space-4) var(--space-6);
  display: flex; flex-direction: column; gap: var(--space-2);
  box-shadow: var(--shadow-md);
}
.mobile-nav-link {
  padding: 12px 16px;
  border-radius: var(--radius-md);
  color: var(--clr-text-primary);
  text-decoration: none;
  font-weight: 500;
  transition: background var(--duration-fast);
}
.mobile-nav-link:hover { background: var(--clr-cream); }

/* Mobile nav transition */
.mobile-nav-enter-active, .mobile-nav-leave-active { transition: opacity 0.2s, transform 0.2s var(--ease-out); }
.mobile-nav-enter-from, .mobile-nav-leave-to { opacity: 0; transform: translateY(-8px); }

@media (max-width: 768px) {
  .nav-desktop { display: none; }
  .header-actions { margin-left: auto; }
  .mobile-toggle { display: flex; }
}
</style>
