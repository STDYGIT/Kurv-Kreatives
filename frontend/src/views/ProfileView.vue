<template>
  <div class="profile-view">
    <div class="container" style="max-width: 700px; padding-top: 40px; padding-bottom: 60px;">

      <!-- Not logged in -->
      <div v-if="!isSignedIn" class="signin-prompt animate-fade-up">
        <div class="prompt-icon"><UserIcon :size="48" /></div>
        <h2>Sign in to view your profile</h2>
        <p>Your order history, saved addresses, and account details live here.</p>
        <SignInButton mode="modal">
          <button class="btn btn-primary btn-lg" style="margin-top: 24px;">Sign In</button>
        </SignInButton>
      </div>

      <template v-else>
        <!-- Profile Header -->
        <div class="profile-header animate-fade-up">
          <div class="profile-avatar">
            <img v-if="clerkUser?.imageUrl" :src="clerkUser.imageUrl" alt="Avatar" class="avatar-img" />
            <UserIcon v-else :size="48" color="var(--clr-slate-dark)" />
          </div>
          <div>
            <h1 class="display" style="margin-bottom: 4px;">{{ store.dbUser?.name || clerkUser?.fullName || 'My Profile' }}</h1>
            <p class="subtitle">{{ store.dbUser?.email }}</p>
          </div>
        </div>

        <!-- Profile Form -->
        <div class="profile-card animate-fade-up delay-1">
          <h2 class="section-label">Account Details</h2>
          <div class="form-group">
            <label class="form-label"><UserIcon :size="14" class="input-icon" /> Full Name</label>
            <input type="text" v-model="form.name" class="form-input" placeholder="e.g. Priya Sharma" />
          </div>
          <div class="form-group">
            <label class="form-label"><MailIcon :size="14" class="input-icon" /> Email Address</label>
            <input type="email" v-model="form.email" class="form-input" placeholder="e.g. priya@example.com" disabled style="opacity:0.6;cursor:not-allowed;" />
            <span class="field-hint">Email is managed by your sign-in provider</span>
          </div>
          <div class="form-group">
            <label class="form-label"><PhoneIcon :size="14" class="input-icon" /> Phone Number</label>
            <input type="tel" v-model="form.phone" class="form-input" placeholder="e.g. +91 98765 43210" />
          </div>
          <div class="form-group">
            <label class="form-label"><PackageIcon :size="14" class="input-icon" /> Delivery Address</label>
            <textarea v-model="form.delivery_address" class="form-input" placeholder="Flat 4B, Sunrise Apartments, Mumbai – 400050" rows="3" style="resize:vertical;"></textarea>
          </div>
          <button class="btn btn-primary btn-lg save-btn" @click="saveProfile" :disabled="saving">
            <SaveIcon :size="18" /> {{ saving ? 'Saving…' : 'Save Changes' }}
          </button>

          <div style="margin-top: 48px; padding-top: 32px; border-top: 1px solid var(--clr-border);">
            <h3 style="font-size: 1.1rem; color: var(--clr-slate); margin-bottom: 16px; font-weight: 700;">Account Actions</h3>
            <SignOutButton>
              <button class="btn btn-lg" style="background: #ef4444; color: white; border: none; font-weight: 600; width: 100%;">Sign Out</button>
            </SignOutButton>
          </div>
        </div>

        <!-- Orders Section -->
        <div class="profile-card animate-fade-up delay-2" style="margin-top: var(--space-6);">
          <div class="orders-header">
            <h2 class="section-label">Recent Orders</h2>
            <RouterLink to="/orders" class="view-all-link">View all <ArrowRightIcon :size="14" /></RouterLink>
          </div>

          <div v-if="store.ordersLoading" class="orders-loading">
            <div v-for="n in 2" :key="n" class="order-skeleton">
              <div class="skel-line short"></div>
              <div class="skel-line"></div>
              <div class="skel-line medium"></div>
            </div>
          </div>

          <div v-else-if="store.orders.length === 0" class="orders-empty">
            <PackageIcon :size="36" color="var(--clr-text-muted)" />
            <p>No orders yet. <RouterLink to="/">Start shopping →</RouterLink></p>
          </div>

          <div v-else class="orders-list">
            <div v-for="order in store.orders.slice(0, 3)" :key="order.id" class="order-row">
              <div class="order-row-left">
                <span class="order-ref">{{ getOrderTitle(order) }}</span>
                <span class="order-date">{{ formatDate(order.placed_at) }}</span>
              </div>
              <div class="order-row-right">
                <span class="order-amount">₹{{ Number(order.total_amount).toLocaleString('en-IN') }}</span>
                <span class="order-status" :class="`status-${order.status.toLowerCase()}`">{{ order.status }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Success Toast -->
        <Transition name="fade-in">
          <div v-if="toastMsg" class="toast toast-success" style="bottom: 40px; display: flex; align-items: center; gap: 8px;">
            <CheckCircleIcon :size="18" /> {{ toastMsg }}
          </div>
        </Transition>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuth, useUser, SignInButton, SignOutButton } from '@clerk/vue'
import { UserIcon, MailIcon, PhoneIcon, SaveIcon, CheckCircleIcon, PackageIcon, ArrowRightIcon } from 'lucide-vue-next'
import { api } from '../api.js'
import { useKurvStore } from '../stores/store.js'

const { isSignedIn } = useAuth()
const { user: clerkUser } = useUser()
const store = useKurvStore()

const form = ref({
  name: '',
  email: '',
  phone: '',
  delivery_address: '',
})
const toastMsg = ref('')
const saving = ref(false)

onMounted(async () => {
  if (!isSignedIn.value) return

  // Load user profile from DB
  try {
    const u = store.dbUser || await api.get('/users/me', true)
    store.setDbUser(u)
    form.value.name  = u.name  || ''
    form.value.email = u.email || ''
    form.value.phone = u.phone || ''
    form.value.delivery_address = u.delivery_address || ''
  } catch (e) {
    console.error('Could not load profile:', e.message)
  }

  // Load orders
  await store.fetchMyOrders()
})

async function saveProfile() {
  saving.value = true
  try {
    const updated = await api.put('/users/me', {
      name:  form.value.name,
      phone: form.value.phone,
      delivery_address: form.value.delivery_address,
    }, true)
    store.setDbUser(updated)
    showToast('Profile saved!')
  } catch (e) {
    showToast('Could not save — ' + e.message)
  } finally {
    saving.value = false
  }
}

function showToast(msg) {
  toastMsg.value = msg
  setTimeout(() => toastMsg.value = '', 3500)
}

function formatDate(iso) {
  if (!iso) return ''
  return new Date(iso).toLocaleDateString('en-IN', {
    day: 'numeric', month: 'short', year: 'numeric'
  })
}

function getOrderTitle(order) {
  if (!order.items || order.items.length === 0) return 'Empty Order'
  const names = order.items.map(i => i.product_name)
  if (names.length === 1) return names[0]
  return `${names[0]} + ${names.length - 1} more`
}
</script>

<style scoped>
.profile-view { min-height: 80vh; background: var(--background); }

/* Sign-in prompt */
.signin-prompt {
  text-align: center;
  padding: var(--space-20) var(--space-8);
  background: var(--clr-white);
  border-radius: var(--radius-xl);
  border: 1px solid var(--clr-border);
  box-shadow: var(--shadow-sm);
}
.prompt-icon {
  width: 96px; height: 96px;
  background: var(--clr-cream); border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  margin: 0 auto var(--space-5);
}

/* Header */
.profile-header {
  display: flex; align-items: center; gap: var(--space-5);
  margin-bottom: var(--space-8);
}
.profile-avatar {
  width: 80px; height: 80px;
  background: var(--clr-cream);
  border: 2px solid var(--clr-border);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0; overflow: hidden;
}
.avatar-img { width: 100%; height: 100%; object-fit: cover; }
.subtitle { color: var(--clr-text-muted); font-size: 0.95rem; }

/* Card */
.profile-card {
  background: var(--clr-white);
  padding: var(--space-8);
  border-radius: var(--radius-xl);
  border: 1px solid var(--clr-border);
  box-shadow: var(--shadow-sm);
  display: flex; flex-direction: column; gap: var(--space-5);
}
.section-label { font-size: 1rem; font-weight: 700; color: var(--clr-slate); }
.form-group { display: flex; flex-direction: column; gap: var(--space-2); }
.input-icon { margin-right: 4px; color: var(--clr-text-muted); vertical-align: -2px; }
.field-hint { font-size: 0.75rem; color: var(--clr-text-muted); }
.save-btn { width: 100%; justify-content: center; }
.save-btn:disabled { opacity: 0.6; cursor: not-allowed; }

/* Orders */
.orders-header { display: flex; align-items: center; justify-content: space-between; }
.view-all-link { display: flex; align-items: center; gap: 4px; font-size: 0.85rem; font-weight: 600; color: var(--clr-orange); text-decoration: none; }
.view-all-link:hover { text-decoration: underline; }

.orders-loading { display: flex; flex-direction: column; gap: var(--space-3); }
.order-skeleton { background: var(--clr-cream); border-radius: var(--radius-md); padding: var(--space-4); display: flex; flex-direction: column; gap: var(--space-2); }
.skel-line { height: 12px; border-radius: 4px; background: #e8e3dc; }
.skel-line.short  { width: 30%; }
.skel-line.medium { width: 55%; }

.orders-empty { display: flex; flex-direction: column; align-items: center; gap: var(--space-3); padding: var(--space-8) 0; text-align: center; color: var(--clr-text-muted); }
.orders-empty a { color: var(--clr-orange); font-weight: 600; }

.orders-list { display: flex; flex-direction: column; gap: var(--space-3); }
.order-row {
  display: flex; align-items: center; justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  background: var(--clr-cream);
  border-radius: var(--radius-md);
  border: 1px solid var(--clr-border);
  gap: var(--space-4);
}
.order-row-left { display: flex; flex-direction: column; gap: 2px; }
.order-ref { font-size: 0.9rem; font-weight: 700; color: var(--clr-slate); }
.order-date { font-size: 0.78rem; color: var(--clr-text-muted); }
.order-row-right { display: flex; align-items: center; gap: var(--space-3); }
.order-amount { font-size: 0.95rem; font-weight: 700; color: var(--clr-text-primary); }
.order-status { font-size: 0.75rem; font-weight: 600; padding: 3px 10px; border-radius: var(--radius-full); }
.status-received   { background: rgba(43,61,81,.1);   color: var(--clr-slate); }
.status-confirmed  { background: rgba(39,174,96,.12);  color: #1a7a42; }
.status-dispatched { background: rgba(232,96,52,.12);  color: var(--clr-orange-dark); }

.fade-in-enter-active, .fade-in-leave-active { transition: all 0.3s; }
.fade-in-enter-from, .fade-in-leave-to { opacity: 0; transform: translateY(8px); }

@media (max-width: 640px) {
  .profile-card { padding: var(--space-5); }
  .profile-header { flex-direction: column; text-align: center; }
  .order-row { flex-direction: column; align-items: flex-start; }
}
</style>
