<template>
  <div class="orders-view">
    <div class="container" style="max-width: 800px; padding-top: 40px; padding-bottom: 60px;">

      <!-- Header -->
      <div class="orders-page-header animate-fade-up">
        <div>
          <h1 class="display">My Orders</h1>
          <p class="subtitle">Track all your Kurv Kreatives orders</p>
        </div>
        <RouterLink to="/" class="btn btn-primary">Shop More</RouterLink>
      </div>

      <!-- Not signed in -->
      <div v-if="!isSignedIn" class="signin-prompt animate-fade-up">
        <PackageIcon :size="48" color="var(--clr-text-muted)" />
        <h2>Sign in to see your orders</h2>
        <p>All your orders are tied to your account.</p>
        <SignInButton mode="modal">
          <button class="btn btn-primary btn-lg" style="margin-top: 20px;">Sign In</button>
        </SignInButton>
      </div>

      <template v-else>
        <!-- Loading -->
        <div v-if="store.ordersLoading" class="orders-list">
          <div v-for="n in 3" :key="n" class="order-card order-card--skeleton">
            <div class="skel-header">
              <div class="skel-line short"></div>
              <div class="skel-line badge"></div>
            </div>
            <div class="skel-line medium" style="margin-top: 12px;"></div>
            <div class="skel-line" style="margin-top: 8px;"></div>
          </div>
        </div>

        <!-- Empty -->
        <div v-else-if="store.orders.length === 0" class="empty-state animate-fade-up">
          <div class="empty-icon"><PackageIcon :size="48" /></div>
          <h3>No orders yet</h3>
          <p>When you place an order it will appear here.</p>
          <RouterLink to="/" class="btn btn-primary" style="margin-top: 24px;">Browse Products</RouterLink>
        </div>

        <!-- Orders list -->
        <div v-else class="orders-list animate-fade-up delay-1">
          <div
            v-for="order in store.orders"
            :key="order.id"
            class="order-card"
            :class="{ 'order-card--expanded': expanded === order.id }"
          >
            <!-- Card header (always visible) -->
            <div class="order-card-header" @click="toggle(order.id)">
              <div class="order-card-left">
                <span class="order-ref">{{ getOrderTitle(order) }}</span>
                <span class="order-date">{{ formatDate(order.placed_at) }}</span>
              </div>
              <div class="order-card-right">
                <span class="order-amount">₹{{ Number(order.total_amount).toLocaleString('en-IN') }}</span>
                <span class="order-status" :class="`status-${order.status.toLowerCase()}`">{{ order.status }}</span>
                <ChevronDownIcon :size="16" class="chevron" :class="{ rotated: expanded === order.id }" />
              </div>
            </div>

            <!-- Progress bar -->
            <div v-if="order.status !== 'Cancelled'" class="status-track">
              <div
                v-for="(step, i) in STATUS_STEPS"
                :key="step"
                class="track-step"
                :class="{
                  'track-step--done':    statusIndex(order.status) > i,
                  'track-step--current': statusIndex(order.status) === i,
                }"
              >
                <div class="track-dot">
                  <CheckIcon v-if="statusIndex(order.status) > i" :size="10" />
                  <span v-else-if="statusIndex(order.status) === i" class="track-dot-pulse"></span>
                </div>
                <span class="track-label">{{ step }}</span>
                <div v-if="i < STATUS_STEPS.length - 1" class="track-line"
                  :class="{ 'track-line--done': statusIndex(order.status) > i }">
                </div>
              </div>
            </div>
            <div v-else class="status-track" style="background: #fef2f2; padding: 12px 24px;">
              <span style="color: #dc2626; font-weight: 600; font-size: 0.85rem;">Order Cancelled</span>
            </div>

            <!-- Expanded detail -->
            <Transition name="expand">
              <div v-if="expanded === order.id" class="order-detail">
                <div class="order-meta-grid">
                  <div class="meta-item">
                    <span class="meta-label">Order ID</span>
                    <span class="meta-val tracking">#{{ order.order_ref }}</span>
                  </div>
                  <div class="meta-item">
                    <span class="meta-label">Delivered to</span>
                    <span class="meta-val">{{ order.delivery_address }}</span>
                  </div>
                  <div class="meta-item">
                    <span class="meta-label">Payment</span>
                    <span class="meta-val">{{ order.payment_method?.toUpperCase() }}</span>
                  </div>
                  <div class="meta-item" v-if="order.tracking_number">
                    <span class="meta-label">Tracking & Updates</span>
                    <div class="tracking-row" style="margin-bottom: 8px;">
                      <span class="meta-val tracking">{{ order.tracking_number }}</span>
                      <button class="copy-btn" @click="copyTracking(order.tracking_number)" title="Copy tracking number">
                        <CopyIcon v-if="copiedTracking !== order.tracking_number" :size="13" />
                        <CheckIcon v-else :size="13" style="color: #10b981;" />
                      </button>
                    </div>
                    <a :href="'https://www.dtdc.com/track-your-shipment/?awb=' + order.tracking_number" target="_blank" class="btn btn-orange" style="display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; font-size: 0.85rem; border-radius: 6px; text-decoration: none; width: fit-content;">
                      <PackageIcon :size="14" />
                      Track Shipment (DTDC)
                    </a>
                  </div>
                  <div class="meta-item" v-if="order.partner_note">
                    <span class="meta-label">Note from us</span>
                    <span class="meta-val">{{ order.partner_note }}</span>
                  </div>
                </div>

                <div class="order-items-list">
                  <h4 class="items-title">Items</h4>
                  <div v-for="item in order.items" :key="item.id" class="order-item-row">
                    <div class="item-info">
                      <span class="item-name">{{ item.product_name }}</span>
                      <span v-if="item.size" class="item-meta">Size: {{ item.size }}</span>
                      <span v-if="item.color" class="item-meta">Colour: {{ item.color }}</span>
                      <span v-if="item.custom_message" class="item-meta custom">✏️ {{ item.custom_message }}</span>
                    </div>
                    <div class="item-price-block">
                      <span class="item-qty">× {{ item.quantity }}</span>
                      <span class="item-subtotal">₹{{ Number(item.subtotal).toLocaleString('en-IN') }}</span>
                    </div>
                  </div>
                </div>
                
                <!-- Cancel Order Block -->
                <div v-if="getCancelSeconds(order) > 0" style="margin-top: 24px; padding-top: 20px; border-top: 1px solid var(--clr-border); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
                  <span style="font-size: 0.85rem; color: #b45309;">
                    You can cancel this COD order for a short time.
                  </span>
                  <button 
                    @click="doCancelOrder(order.id)" 
                    class="btn" 
                    style="background: #ef4444; color: white;" 
                    :disabled="cancellingId === order.id"
                  >
                    {{ cancellingId === order.id ? 'Cancelling...' : `Cancel Order (${getCancelSeconds(order)}s)` }}
                  </button>
                </div>
              </div>
            </Transition>
          </div>
        </div>
      </template>
    </div>

    <!-- Custom Cancel Confirm Modal -->
    <div class="modal-overlay" v-if="showCancelConfirm" @click.self="closeCancelConfirm">
      <div class="modal-content" style="max-width: 400px;">
        <div style="padding: 24px;">
          <h3 style="margin-top: 0; margin-bottom: 12px; font-size: 1.25rem; font-weight: 700; color: #1a1a2e;">
            Cancel Order
          </h3>
          <p style="color: #64748b; font-size: 0.95rem; margin-bottom: 24px; line-height: 1.5;">
            Are you sure you want to cancel this order? This action cannot be undone.
          </p>
          <div style="display: flex; gap: 12px; justify-content: flex-end;">
            <button class="btn btn-outline" @click="closeCancelConfirm" :disabled="cancellingId">
              No, keep it
            </button>
            <button class="btn" style="background: #ef4444; color: white; display: flex; align-items: center; gap: 8px;" @click="confirmCancelOrder" :disabled="cancellingId">
              <RefreshCwIcon v-if="cancellingId" :size="16" class="spin" />
              {{ cancellingId ? 'Cancelling...' : 'Yes, cancel order' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useAuth, SignInButton } from '@clerk/vue'
import { PackageIcon, ChevronDownIcon, CheckIcon, CopyIcon, RefreshCwIcon } from 'lucide-vue-next'
import { useKurvStore } from '../stores/store.js'

const { isSignedIn } = useAuth()
const store = useKurvStore()

const expanded = ref(null)
const copiedTracking = ref(null)

// 4-stage pipeline matching backend OrderStatus values
const STATUS_STEPS = ['Ordered', 'Received', 'Dispatched']

function statusIndex(status) {
  return STATUS_STEPS.indexOf(status)
}

async function copyTracking(trackingNum) {
  try {
    await navigator.clipboard.writeText(trackingNum)
    copiedTracking.value = trackingNum
    setTimeout(() => (copiedTracking.value = null), 2000)
  } catch {}
}

function getOrderTitle(order) {
  if (!order.items || order.items.length === 0) return 'Order'
  const firstItem = order.items[0].product_name
  if (order.items.length === 1) return firstItem
  return `${firstItem} (+${order.items.length - 1} more)`
}

function toggle(id) {
  expanded.value = expanded.value === id ? null : id
}

function formatDate(iso) {
  return new Date(iso).toLocaleDateString('en-IN', {
    day: 'numeric', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit'
  })
}

const now = ref(Date.now())
let timer = null

function getCancelSeconds(order) {
  if (order.status !== 'Ordered' || order.payment_method?.toLowerCase() !== 'cod') return 0
  const placedAt = new Date(order.placed_at + 'Z').getTime() // Append Z to ensure UTC parsing
  const diff = Math.floor((60000 - (now.value - placedAt)) / 1000)
  return diff > 0 ? diff : 0
}

const showCancelConfirm = ref(false)
const cancelTargetId = ref(null)
const cancellingId = ref(null)

function doCancelOrder(orderId) {
  cancelTargetId.value = orderId
  showCancelConfirm.value = true
}

function closeCancelConfirm() {
  if (cancellingId.value) return
  showCancelConfirm.value = false
  cancelTargetId.value = null
}

async function confirmCancelOrder() {
  if (!cancelTargetId.value) return
  try {
    cancellingId.value = cancelTargetId.value
    await store.cancelOrder(cancelTargetId.value)
    closeCancelConfirm()
  } catch (e) {
    alert(e.message || 'Error cancelling order')
  } finally {
    cancellingId.value = null
  }
}

onMounted(async () => {
  timer = setInterval(() => { now.value = Date.now() }, 1000)
  if (isSignedIn.value) {
    await store.fetchMyOrders()
  }
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.orders-view { min-height: 80vh; background: var(--background); }

.orders-page-header {
  display: flex; align-items: flex-start; justify-content: space-between;
  margin-bottom: var(--space-10); gap: var(--space-4); flex-wrap: wrap;
}
.subtitle { color: var(--clr-text-muted); margin-top: 4px; }

/* ─── Modals ─────────────────────────────────────────────────── */
.modal-overlay {
  position: fixed; inset: 0;
  background: rgba(10, 14, 30, 0.65);
  display: flex; justify-content: center; align-items: center;
  z-index: 1100; padding: 20px;
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  animation: overlayIn 0.2s ease;
}
@keyframes overlayIn {
  from { opacity: 0; backdrop-filter: blur(0px); }
  to   { opacity: 1; backdrop-filter: blur(8px); }
}
.modal-content {
  background: #ffffff;
  padding: 0;
  border-radius: 16px;
  width: 100%;
  max-width: 560px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 32px 64px rgba(0,0,0,0.28), 0 0 0 1px rgba(255,255,255,0.04);
  animation: modalIn 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}
@keyframes modalIn {
  from { opacity: 0; transform: scale(0.92) translateY(12px); }
  to   { opacity: 1; transform: scale(1) translateY(0); }
}

/* Sign-in prompt */
.signin-prompt {
  display: flex; flex-direction: column; align-items: center; text-align: center;
  gap: var(--space-4); padding: var(--space-16) var(--space-8);
  background: var(--clr-white); border-radius: var(--radius-xl);
  border: 1px solid var(--clr-border); box-shadow: var(--shadow-sm);
}

/* Orders list */
.orders-list { display: flex; flex-direction: column; gap: var(--space-4); }

/* Order card */
.order-card {
  background: var(--clr-white);
  border-radius: var(--radius-xl);
  border: 1px solid var(--clr-border);
  box-shadow: var(--shadow-xs);
  overflow: hidden;
  transition: box-shadow var(--duration-base);
}
.order-card:hover { box-shadow: var(--shadow-md); }

.order-card-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: var(--space-5) var(--space-6);
  cursor: pointer;
  gap: var(--space-4);
}
.order-card-left { display: flex; flex-direction: column; gap: 4px; }
.order-ref { font-size: 1rem; font-weight: 700; color: var(--clr-slate); }
.order-date { font-size: 0.78rem; color: var(--clr-text-muted); }
.order-card-right { display: flex; align-items: center; gap: var(--space-3); }
.order-amount { font-size: 1rem; font-weight: 700; color: var(--clr-text-primary); }
.order-status { font-size: 0.75rem; font-weight: 800; padding: 6px 14px; border-radius: var(--radius-full); text-transform: uppercase; letter-spacing: 0.5px; }
.status-ordered    { background: #e0e7ff; color: #3730a3; border: 1px solid #c7d2fe; }
.status-received   { background: #dcfce7; color: #166534; border: 1px solid #bbf7d0; }
.status-dispatched { background: #ffedd5; color: #9a3412; border: 1px solid #fed7aa; }
.status-delivered  { background: #d1fae5; color: #065f46; border: 1px solid #6ee7b7; }

.chevron { color: var(--clr-text-muted); transition: transform 0.25s; }
.chevron.rotated { transform: rotate(180deg); }

/* Status track */
.status-track {
  display: flex; align-items: flex-start;
  padding: var(--space-4) var(--space-6);
  background: var(--clr-cream);
  border-top: 1px solid var(--clr-border);
  gap: 0;
}
.track-step { display: flex; flex-direction: column; align-items: center; flex: 1; position: relative; }
.track-dot {
  width: 24px; height: 24px;
  border-radius: 50%;
  background: var(--clr-border);
  border: 2px solid var(--clr-border);
  display: flex; align-items: center; justify-content: center;
  z-index: 1; transition: all 0.3s;
}
.track-step--done .track-dot    { background: #27AE60; border-color: #27AE60; color: white; }
.track-step--current .track-dot { background: var(--clr-orange); border-color: var(--clr-orange); color: white; box-shadow: 0 0 0 4px rgba(232,96,52,.2); }
.track-label { font-size: 0.7rem; font-weight: 600; color: var(--clr-text-muted); margin-top: 6px; text-align: center; }
.track-step--done .track-label, .track-step--current .track-label { color: var(--clr-slate); }
.track-line {
  position: absolute; top: 11px; left: 50%; width: 100%;
  height: 2px; background: var(--clr-border);
  z-index: 0; transition: background 0.3s;
}
.track-line--done { background: #27AE60; }

/* Expanded detail */
.order-detail {
  padding: var(--space-5) var(--space-6) var(--space-6);
  border-top: 1px solid var(--clr-border);
}
.order-meta-grid { display: grid; grid-template-columns: 1fr 1fr; gap: var(--space-4); margin-bottom: var(--space-5); }
.meta-item { display: flex; flex-direction: column; gap: 4px; }
.meta-label { font-size: 0.72rem; font-weight: 600; color: var(--clr-text-muted); text-transform: uppercase; letter-spacing: 0.05em; }
.meta-val { font-size: 0.88rem; color: var(--clr-text-primary); }
.meta-val.tracking { font-family: monospace; color: var(--clr-orange-dark); font-weight: 700; }
.tracking-row { display: flex; align-items: center; gap: 8px; }
.copy-btn {
  background: none; border: 1px solid var(--clr-border);
  border-radius: 4px; cursor: pointer; padding: 3px 6px;
  color: var(--clr-text-muted); transition: all 0.15s;
  display: inline-flex; align-items: center;
}
.copy-btn:hover { background: var(--clr-cream); color: var(--clr-slate); }

.order-items-list { border-top: 1px solid var(--clr-border); padding-top: var(--space-4); }
.items-title { font-size: 0.85rem; font-weight: 700; color: var(--clr-slate); margin-bottom: var(--space-3); }
.order-item-row {
  display: flex; align-items: flex-start; justify-content: space-between;
  padding: var(--space-3) 0;
  border-bottom: 1px solid var(--clr-cream);
  gap: var(--space-4);
}
.order-item-row:last-child { border-bottom: none; }
.item-info { display: flex; flex-direction: column; gap: 2px; }
.item-name { font-size: 0.9rem; font-weight: 600; color: var(--clr-text-primary); }
.item-meta { font-size: 0.75rem; color: var(--clr-text-muted); }
.item-meta.custom { color: var(--clr-orange-dark); }
.item-price-block { display: flex; align-items: center; gap: var(--space-3); flex-shrink: 0; }
.item-qty { font-size: 0.85rem; color: var(--clr-text-muted); }
.item-subtotal { font-size: 0.95rem; font-weight: 700; color: var(--clr-slate); }

/* Skeleton */
.order-card--skeleton { padding: var(--space-5) var(--space-6); cursor: default; }
.skel-header { display: flex; justify-content: space-between; }
.skel-line { height: 13px; border-radius: 4px; background: linear-gradient(90deg, var(--clr-cream) 25%, #ede9e2 50%, var(--clr-cream) 75%); background-size: 200% 100%; animation: shimmer 1.4s infinite; }
.skel-line.short  { width: 35%; }
.skel-line.badge  { width: 80px; }
.skel-line.medium { width: 60%; }
@keyframes shimmer { 0% { background-position: 200% 0; } 100% { background-position: -200% 0; } }

/* Expand transition */
.expand-enter-active, .expand-leave-active { transition: opacity 0.25s, transform 0.25s; }
.expand-enter-from, .expand-leave-to { opacity: 0; transform: translateY(-8px); }

@media (max-width: 640px) {
  .orders-page-header { flex-direction: column; }
  .order-card-header { flex-direction: column; align-items: flex-start; }
  .order-card-right { width: 100%; justify-content: space-between; }
  .order-meta-grid { grid-template-columns: 1fr; }
}
</style>
