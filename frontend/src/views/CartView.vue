<template>
  <section class="section cart-page">
    <div class="container">
      <div class="cart-header">
        <h1 class="display">Your Cart</h1>
        <span v-if="store.cartCount > 0" class="cart-item-count">{{ store.cartCount }} item{{ store.cartCount > 1 ? 's' : '' }}</span>
      </div>

      <!-- Empty State -->
      <div v-if="store.cart.length === 0" class="empty-state">
        <div class="empty-icon"><ShoppingBagIcon :size="48" /></div>
        <h3>Your cart is empty</h3>
        <p>Looks like you haven't added anything yet.</p>
        <RouterLink to="/" class="btn btn-primary" style="margin-top: 24px;" id="browse-products-btn">Browse Products</RouterLink>
      </div>

      <!-- Cart Content -->
      <div v-else class="cart-layout">

        <!-- Items List -->
        <div class="cart-items">
          <TransitionGroup name="cart-item" tag="div">
            <div
              v-for="item in store.cart"
              :key="item.key"
              class="cart-card"
              :id="`cart-item-${item.key}`"
            >
              <div class="cart-img-wrap">
                <img :src="item.image" :alt="item.name" class="cart-img img-cover" />
              </div>

              <div class="cart-item-info">
                <div class="cart-item-top">
                  <div>
                    <h3 class="cart-item-name">{{ item.name }}</h3>
                    <div class="cart-item-meta">
                      <span class="tag">{{ item.size }}</span>
                      <span class="color-swatch" :style="{ background: item.color }" :title="item.color"></span>
                    </div>
                    <div v-if="item.customMessage" class="cart-custom-message">
                      <div class="cart-message-header">
                        <MessageSquareIcon :size="14" />
                        <span>Custom Instructions</span>
                      </div>
                      <span class="cart-message-text">"{{ item.customMessage }}"</span>
                    </div>
                  </div>
                  <button class="remove-btn" @click="store.removeFromCart(item.key)" :id="`remove-${item.key}`">
                    <XIcon :size="16" />
                  </button>
                </div>

                <div class="cart-item-bottom">
                  <div class="qty-row">
                    <button class="qty-btn" @click="store.updateQuantity(item.key, -1)">−</button>
                    <span class="qty-val">{{ item.quantity }}</span>
                    <button class="qty-btn" @click="store.updateQuantity(item.key, 1)">+</button>
                  </div>
                  <span class="item-total">₹{{ (item.price * item.quantity).toLocaleString('en-IN') }}</span>
                </div>
              </div>
            </div>
          </TransitionGroup>
        </div>

        <!-- Order Summary + Checkout -->
        <div class="cart-summary">
          <div class="summary-card">
            <h2 class="summary-title">Order Summary</h2>

            <div class="summary-rows">
              <div class="summary-row" v-for="item in store.cart" :key="item.key">
                <span>{{ item.name }} × {{ item.quantity }}</span>
                <span>₹{{ (item.price * item.quantity).toLocaleString('en-IN') }}</span>
              </div>
              <div class="summary-row">
                <span>Shipping</span>
                <span v-if="store.cartShippingTotal > 0">₹{{ store.cartShippingTotal.toLocaleString('en-IN') }}</span>
                <span v-else class="free-badge">FREE</span>
              </div>
              <div class="summary-row summary-row--total">
                <span>Total</span>
                <span>₹{{ store.cartGrandTotal.toLocaleString('en-IN') }}</span>
              </div>
            </div>

            <!-- Checkout Form -->
            <div v-if="showCheckout" class="checkout-form animate-scale-in">
              <h3 class="checkout-form-title">Your Details</h3>

              <!-- Auto-filled notice for logged-in users -->
              <div v-if="isSignedIn" class="autofill-notice">
                <CheckCircleIcon :size="14" />
                <span>Details pre-filled from your profile</span>
              </div>

              <div class="form-group">
                <label class="form-label">Full Name *</label>
                <input v-model="customerName" class="form-input" id="customer-name" placeholder="Priya Sharma" />
              </div>
              <div class="form-group">
                <label class="form-label">Email *</label>
                <input v-model="customerEmail" type="email" class="form-input" id="customer-email" placeholder="priya@example.com" />
              </div>
              <div class="form-group">
                <label class="form-label">Phone Number *</label>
                <input v-model="customerPhone" class="form-input" id="customer-phone" placeholder="+91 9876543210" />
              </div>
              <div class="form-group">
                <label class="form-label">Delivery Address *</label>
                <textarea v-model="customerAddress" class="form-textarea" id="customer-address" rows="3" placeholder="Flat 4B, Sunrise Apartments, Bandra West, Mumbai – 400050"></textarea>
              </div>

              <!-- Payment Method Radio Cards -->
              <div class="form-group">
                <label class="form-label">Payment Method</label>
                <div class="payment-cards">

                  <!-- Online Payment -->
                  <label
                    class="payment-card"
                    :class="{ 'payment-card--active': paymentMethod === 'online' }"
                    for="pay-online"
                  >
                    <input
                      id="pay-online"
                      type="radio"
                      name="payment_method"
                      value="online"
                      v-model="paymentMethod"
                      class="payment-radio"
                    />
                    <div class="payment-card-icon pay-icon--online">
                      <CreditCardIcon :size="22" />
                    </div>
                    <div class="payment-card-body">
                      <span class="payment-card-title">Pay Online</span>
                      <span class="payment-card-sub">UPI · Cards · Netbanking · Wallets</span>
                    </div>
                    <div v-if="paymentMethod === 'online'" class="payment-card-amount">
                      ₹{{ store.cartGrandTotal.toLocaleString('en-IN') }}
                    </div>
                    <div class="payment-card-check">
                      <CheckCircleIcon :size="18" />
                    </div>
                  </label>

                  <!-- Cash on Delivery -->
                  <label
                    class="payment-card"
                    :class="{ 'payment-card--active': paymentMethod === 'cod' }"
                    for="pay-cod"
                  >
                    <input
                      id="pay-cod"
                      type="radio"
                      name="payment_method"
                      value="cod"
                      v-model="paymentMethod"
                      class="payment-radio"
                    />
                    <div class="payment-card-icon pay-icon--cod">
                      <PackageIcon :size="22" />
                    </div>
                    <div class="payment-card-body">
                      <span class="payment-card-title">Cash on Delivery</span>
                      <span class="payment-card-sub">Pay when your order arrives</span>
                    </div>
                    <div v-if="paymentMethod === 'cod'" class="payment-card-amount payment-card-amount--cod">
                      ₹{{ store.cartGrandTotal.toLocaleString('en-IN') }}
                    </div>
                    <div class="payment-card-check">
                      <CheckCircleIcon :size="18" />
                    </div>
                  </label>

                </div>
                
                <div v-if="paymentMethod === 'cod'" style="margin-top: 16px; font-size: 0.85rem; color: #b45309; background: #fef3c7; padding: 12px 16px; border-radius: 8px; border: 1px solid #fde68a;">
                  <strong>Note:</strong> COD orders can be cancelled within <strong>1 minute</strong> of placement by going to the <strong>Orders</strong> section. Online orders cannot be cancelled once placed.
                </div>
              </div>

              <button
                class="btn btn-orange btn-lg place-order-btn"
                id="place-order-btn"
                :disabled="!canPlace || placing"
                @click="placeOrder"
              >
                <span v-if="placing" class="placing-spinner">⏳</span>
                <template v-else>
                  <CreditCardIcon v-if="paymentMethod === 'online'" :size="18" />
                  <CheckIcon v-else :size="18" />
                </template>
                <span v-if="placing">
                  {{ paymentMethod === 'online' ? 'Opening Payment…' : 'Placing Order…' }}
                </span>
                <span v-else>
                  {{ paymentMethod === 'online'
                    ? `Pay ₹${store.cartGrandTotal.toLocaleString('en-IN')}`
                    : 'Place Order' }}
                </span>
              </button>
              <p v-if="orderError" class="order-error">{{ orderError }}</p>
            </div>

            <div v-else class="summary-actions">
              <button class="btn btn-orange btn-lg" id="proceed-checkout-btn" @click="openCheckout">Proceed to Checkout</button>
              <RouterLink to="/" class="btn btn-ghost btn-lg" id="continue-shopping-btn">Continue Shopping</RouterLink>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Success Toast -->
    <Transition name="fade-in">
      <div v-if="orderPlaced" class="toast toast-success" style="flex-direction: column; gap: 8px;">
        <div style="display: flex; align-items: center; gap: 8px;"><CheckCircleIcon :size="18" /> Order placed! Ref: <strong>{{ placedOrderRef }}</strong></div>
        <div style="font-size: 0.85rem;">You'll receive a confirmation email once we confirm your order.</div>
        <RouterLink to="/orders" class="btn btn-sm" style="margin-top:4px; font-size:0.82rem;">View My Orders →</RouterLink>
      </div>
    </Transition>
  </section>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAuth } from '@clerk/vue'
import {
  ShoppingBagIcon, MessageSquareIcon, CheckIcon,
  CheckCircleIcon, XIcon, CreditCardIcon, PackageIcon,
} from 'lucide-vue-next'
import { useKurvStore } from '../stores/store.js'
import { api } from '../api.js'

const store = useKurvStore()
const { isSignedIn } = useAuth()

const showCheckout    = ref(false)
const customerName    = ref('')
const customerEmail   = ref('')
const customerPhone   = ref('')
const customerAddress = ref('')
const paymentMethod   = ref('online')   // default to online
const placing         = ref(false)
const orderPlaced     = ref(false)
const placedOrderRef  = ref('')
const orderError      = ref('')

const canPlace = computed(() =>
  customerName.value.trim() &&
  customerEmail.value.trim() &&
  customerPhone.value.trim() &&
  customerAddress.value.trim()
)

function openCheckout() {
  const u = store.dbUser
  if (u) {
    customerName.value   = u.name  || ''
    customerEmail.value  = u.email || ''
    customerPhone.value  = u.phone || ''
    customerAddress.value = u.delivery_address || ''
  }
  showCheckout.value = true
}

// ── Razorpay helpers ─────────────────────────────────────────────────────────

function loadRazorpay() {
  return new Promise((resolve, reject) => {
    if (window.Razorpay) return resolve()
    const script = document.createElement('script')
    script.src = 'https://checkout.razorpay.com/v1/checkout.js'
    script.onload = resolve
    script.onerror = () => reject(new Error('Razorpay SDK failed to load. Please check your connection.'))
    document.body.appendChild(script)
  })
}

async function _openRazorpay(rzpOrder) {
  await loadRazorpay()
  return new Promise((resolve, reject) => {
    if (!window.Razorpay) {
      reject(new Error('Razorpay SDK not loaded.'))
      return
    }
    const options = {
      key:         import.meta.env.VITE_RAZORPAY_KEY_ID,
      amount:      rzpOrder.amount,
      currency:    rzpOrder.currency,
      order_id:    rzpOrder.order_id,
      name:        'Kurv Kreatives',
      description: 'Custom hand-painted art',
      prefill: {
        name:    customerName.value,
        email:   customerEmail.value,
        contact: customerPhone.value,
      },
      theme: { color: '#e86034' },
      modal: {
        ondismiss() {
          reject(new Error('Payment was cancelled.'))
        },
      },
      handler(response) {
        resolve(response)
      },
    }
    const rzp = new window.Razorpay(options)
    rzp.on('payment.failed', (resp) => {
      reject(new Error(resp.error?.description || 'Payment failed. Please try again.'))
    })
    rzp.open()
  })
}

async function _verifyPayment(paymentResponse) {
  return api.post('/payments/verify', {
    razorpay_order_id:   paymentResponse.razorpay_order_id,
    razorpay_payment_id: paymentResponse.razorpay_payment_id,
    razorpay_signature:  paymentResponse.razorpay_signature,
  })
}

// ── Place order ───────────────────────────────────────────────────────────────

async function placeOrder() {
  if (!canPlace.value) return
  placing.value = true
  orderError.value = ''

  try {
    if (paymentMethod.value === 'online') {
      // 1. Create Razorpay order on backend
      const amountPaise = Math.round(store.cartGrandTotal * 100)
      const rzpOrder = await api.post('/payments/create-order', {
        amount:   amountPaise,
        currency: 'INR',
        receipt:  `cart_${Date.now()}`,
      })

      // 2. Open Razorpay checkout modal
      const paymentResponse = await _openRazorpay(rzpOrder)

      // 3. Verify signature on backend
      await _verifyPayment(paymentResponse)

      // 4. Record the order in our DB
      const result = await store.placeOrder({
        name:          customerName.value,
        email:         customerEmail.value,
        phone:         customerPhone.value,
        address:       customerAddress.value,
        paymentMethod: 'online',
      }, isSignedIn.value)

      _onSuccess(result.order_ref)
    } else {
      // COD flow
      const result = await store.placeOrder({
        name:          customerName.value,
        email:         customerEmail.value,
        phone:         customerPhone.value,
        address:       customerAddress.value,
        paymentMethod: 'cod',
      }, isSignedIn.value)

      _onSuccess(result.order_ref)
    }
  } catch (err) {
    orderError.value = err.message || 'Something went wrong. Please try again.'
  } finally {
    placing.value = false
  }
}

function _onSuccess(orderRef) {
  placedOrderRef.value = orderRef
  orderPlaced.value    = true
  showCheckout.value   = false
  customerName.value    = ''
  customerEmail.value   = ''
  customerPhone.value   = ''
  customerAddress.value = ''
  setTimeout(() => (orderPlaced.value = false), 10000)
}
</script>

<style scoped>
.cart-page { min-height: 70vh; }
.cart-header { display: flex; align-items: center; gap: var(--space-4); margin-bottom: var(--space-10); }
.cart-item-count { background: var(--clr-cream); color: var(--clr-text-secondary); font-size: 0.875rem; font-weight: 600; padding: 4px 14px; border-radius: var(--radius-full); border: 1px solid var(--clr-border); }
.cart-layout { display: flex; flex-direction: column; gap: var(--space-8); max-width: 700px; margin: 0 auto; }

/* Cart Items */
.cart-items { display: flex; flex-direction: column; gap: var(--space-4); }
.cart-card { display: flex; gap: var(--space-5); background: var(--clr-white); border-radius: var(--radius-xl); border: 1px solid var(--clr-border); padding: var(--space-5); box-shadow: var(--shadow-xs); }
.cart-img-wrap { width: 100px; height: 100px; border-radius: var(--radius-md); overflow: hidden; flex-shrink: 0; background: var(--clr-cream); }
.cart-img { width: 100%; height: 100%; }
.cart-item-info { flex: 1; display: flex; flex-direction: column; gap: var(--space-3); }
.cart-item-top { display: flex; justify-content: space-between; align-items: flex-start; gap: var(--space-3); }
.cart-item-name { font-size: 1rem; font-weight: 700; color: var(--clr-text-primary); }
.cart-item-meta { display: flex; align-items: center; gap: var(--space-2); margin-top: var(--space-2); flex-wrap: wrap; }
.color-swatch { width: 18px; height: 18px; border-radius: 50%; border: 2px solid var(--clr-border); display: inline-block; }
.cart-custom-message { display: flex; flex-direction: column; gap: 4px; margin-top: var(--space-2); background: rgba(232,96,52,.05); border: 1px solid rgba(232,96,52,.15); border-radius: var(--radius-md); padding: 8px 12px; }
.cart-message-header { display: flex; align-items: center; gap: 6px; font-size: 0.75rem; font-weight: 600; color: var(--clr-orange); }
.cart-message-text { font-size: 0.8rem; color: var(--clr-orange-dark); font-style: italic; line-height: 1.5; }
.remove-btn { background: none; border: none; color: var(--clr-text-muted); cursor: pointer; padding: 6px; border-radius: var(--radius-sm); transition: all var(--duration-fast); flex-shrink: 0; }
.remove-btn:hover { background: rgba(232,96,52,.1); color: var(--clr-orange); }
.cart-item-bottom { display: flex; align-items: center; justify-content: space-between; }
.qty-row { display: flex; align-items: center; gap: var(--space-3); }
.qty-btn { width: 32px; height: 32px; border-radius: var(--radius-sm); border: 1.5px solid var(--clr-border); background: var(--clr-white); font-size: 1.1rem; cursor: pointer; transition: all var(--duration-fast); color: var(--clr-slate); font-weight: 700; }
.qty-btn:hover { background: var(--clr-slate); color: white; border-color: var(--clr-slate); }
.qty-val { font-size: 1rem; font-weight: 700; min-width: 24px; text-align: center; }
.item-total { font-size: 1.1rem; font-weight: 700; color: var(--clr-slate); }

/* Summary */
.cart-summary { width: 100%; }
.summary-card { background: var(--clr-white); border-radius: var(--radius-xl); border: 1px solid var(--clr-border); padding: var(--space-8); box-shadow: var(--shadow-sm); }
.summary-title { font-size: 1.2rem; font-weight: 700; margin-bottom: var(--space-6); color: var(--clr-slate-dark); }
.summary-rows { display: flex; flex-direction: column; gap: var(--space-4); margin-bottom: var(--space-6); }
.summary-row { display: flex; justify-content: space-between; align-items: center; font-size: 0.9rem; color: var(--clr-text-secondary); }
.summary-row--total { font-size: 1.1rem; font-weight: 800; color: var(--clr-text-primary); padding-top: var(--space-4); border-top: 2px solid var(--clr-border); }
.free-badge { color: #27AE60; font-weight: 700; font-size: 0.85rem; }
.summary-actions { display: flex; flex-direction: column; gap: var(--space-3); }
.place-order-btn { width: 100%; justify-content: center; display: flex; align-items: center; gap: 8px; }
.place-order-btn:disabled { opacity: 0.6; cursor: not-allowed; }
.checkout-form { display: flex; flex-direction: column; gap: var(--space-4); margin-top: var(--space-4); }
.checkout-form-title { font-size: 1rem; font-weight: 700; color: var(--clr-slate); margin-bottom: var(--space-2); }
.autofill-notice { display: flex; align-items: center; gap: 6px; font-size: 0.8rem; color: #27AE60; background: rgba(39,174,96,.08); border: 1px solid rgba(39,174,96,.2); border-radius: var(--radius-md); padding: 8px 12px; }
.order-error { font-size: 0.82rem; color: var(--clr-orange); margin-top: 4px; }
.placing-spinner { font-size: 1rem; }

/* ── Payment Radio Cards ──────────────────────────────────────────────────── */
.payment-cards {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: 4px;
}

.payment-radio {
  position: absolute;
  width: 1px; height: 1px;
  opacity: 0;
  pointer-events: none;
}

.payment-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 16px;
  border: 2px solid var(--clr-border);
  border-radius: var(--radius-lg);
  background: var(--clr-white);
  cursor: pointer;
  transition: border-color 0.18s ease, background 0.18s ease, box-shadow 0.18s ease;
  position: relative;
  user-select: none;
}

.payment-card:hover {
  border-color: rgba(232, 96, 52, 0.4);
  background: rgba(232, 96, 52, 0.03);
}

.payment-card--active {
  border-color: var(--clr-orange);
  background: rgba(232, 96, 52, 0.05);
  box-shadow: 0 0 0 3px rgba(232, 96, 52, 0.12);
}

.payment-card-icon {
  width: 42px; height: 42px;
  border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
  transition: background 0.18s ease, color 0.18s ease;
}

.pay-icon--online { background: rgba(232, 96, 52, 0.12); color: var(--clr-orange); }
.payment-card--active .pay-icon--online { background: var(--clr-orange); color: #fff; }

.pay-icon--cod { background: rgba(39, 174, 96, 0.12); color: #27AE60; }
.payment-card--active .pay-icon--cod { background: #27AE60; color: #fff; }

.payment-card-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.payment-card-title { font-size: 0.9rem; font-weight: 700; color: var(--clr-text-primary); }
.payment-card-sub   { font-size: 0.75rem; color: var(--clr-text-muted); }

.payment-card-amount {
  font-size: 0.9rem;
  font-weight: 800;
  color: var(--clr-orange);
  white-space: nowrap;
  animation: fade-pop 0.2s ease;
}
.payment-card-amount--cod { color: #27AE60; }

.payment-card-check {
  color: var(--clr-border);
  flex-shrink: 0;
  transition: color 0.18s ease, transform 0.18s ease;
}
.payment-card--active .payment-card-check { color: var(--clr-orange); transform: scale(1.15); }

@keyframes fade-pop {
  from { opacity: 0; transform: scale(0.8); }
  to   { opacity: 1; transform: scale(1); }
}
/* ─────────────────────────────────────────────────────────────────────────── */

/* Cart item transition */
.cart-item-enter-active, .cart-item-leave-active { transition: all 0.3s var(--ease-out); }
.cart-item-enter-from { opacity: 0; transform: translateX(-20px); }
.cart-item-leave-to { opacity: 0; transform: translateX(20px); }

/* Toast */
.fade-in-enter-active, .fade-in-leave-active { transition: all 0.3s var(--ease-out); }
.fade-in-enter-from, .fade-in-leave-to { opacity: 0; transform: translateY(12px); }

@media (max-width: 1024px) {
}
@media (max-width: 640px) {
  .cart-card { flex-direction: row; gap: var(--space-3); padding: var(--space-4); }
  .cart-img-wrap { width: 80px; height: 80px; flex-shrink: 0; }
  .cart-item-name { font-size: 0.9rem; }
  .cart-header { margin-bottom: var(--space-6); }
  .summary-card { padding: var(--space-5); }
  .summary-actions .btn { width: 100%; }
}
@media (max-width: 400px) {
  .cart-card { flex-direction: column; }
  .cart-img-wrap { width: 100%; height: 160px; }
}
</style>
