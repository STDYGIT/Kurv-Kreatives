<template>
  <div class="product-detail">
    <!-- Not Found -->
    <div v-if="!product" class="container empty-state" style="padding: 120px 24px;">
      <div class="empty-icon"><SearchIcon :size="48" /></div>
      <h3>Product not found</h3>
      <RouterLink to="/" class="btn btn-primary" style="margin-top: 20px;">Back to Shop</RouterLink>
    </div>

    <template v-else>
      <!-- Breadcrumb -->
      <div class="container" style="padding-top: 40px;">
        <nav class="breadcrumb">
          <RouterLink to="/">Shop</RouterLink>
          <span class="sep">/</span>
          <span>{{ product.category }}</span>
          <span class="sep">/</span>
          <span>{{ product.name }}</span>
        </nav>
      </div>

      <!-- Main Content -->
      <section class="section-sm">
        <div class="container pd-grid">

          <!-- Left: Image Gallery -->
          <div class="pd-gallery animate-fade-up">
            <div class="gallery-main">
              <img :src="activeImage" :alt="product.name" class="gallery-main-img img-cover" />
              <div class="gallery-badges">
                <span v-if="product.stock <= 5" class="badge-low"><FlameIcon :size="14" /> Only {{ product.stock }} left</span>
              </div>
            </div>
            <div class="gallery-thumbs" v-if="product.images && product.images.length > 0">
              <button
                v-for="(imgObj, i) in product.images"
                :key="imgObj.id"
                class="thumb-btn"
                :class="{ active: activeImage === imgObj.url }"
                @click="activeImage = imgObj.url"
                :id="`thumb-${i}`"
              >
                <img :src="imgObj.url" :alt="`View ${i + 1}`" class="img-cover" />
              </button>
            </div>
          </div>

          <!-- Right: Info + Order Form -->
          <div class="pd-info animate-fade-up delay-1">
            <!-- Category -->
            <div class="pd-meta">
              <span class="tag tag-slate">{{ product.category }}</span>
            </div>

            <h1 class="pd-title display">{{ product.name }}</h1>
            <p class="pd-tagline">{{ product.tagline }}</p>

            <!-- Price -->
            <div class="pd-price-row">
              <span class="price-main">₹{{ product.price.toLocaleString('en-IN') }}</span>
            </div>

            <!-- Tags -->
            <div class="pd-tags">
              <span v-for="tag in product.tags" :key="tag" class="tag">{{ tag }}</span>
            </div>

            <div class="divider"></div>

            <!-- Order Form -->
            <div class="order-form">

              <!-- Size Selector -->
              <div class="form-group" v-if="product.sizes && product.sizes.length > 1">
                <label class="form-label">Select Size</label>
                <div class="size-grid">
                  <button
                    v-for="size in product.sizes"
                    :key="size"
                    class="size-btn"
                    :class="{ active: selectedSize === size }"
                    @click="selectedSize = size"
                    :id="`size-${size.replace(/\s/g, '-')}`"
                  >{{ size }}</button>
                </div>
              </div>

              <!-- Color Selector -->
              <div class="form-group" v-if="product.colors && product.colors.length > 0">
                <label class="form-label">Base Colour <span style="color: var(--clr-text-muted); font-weight: 400;">({{ selectedColor || 'Select one' }})</span></label>
                <div class="color-row">
                  <button
                    v-for="color in product.colors"
                    :key="color"
                    class="color-dot"
                    :class="{ active: selectedColor === color }"
                    :style="{ background: color, borderColor: color === '#FFFFFF' ? '#ccc' : color }"
                    @click="selectedColor = color"
                    :title="color"
                    :id="`color-${color.replace('#','')}`"
                  ></button>
                </div>
              </div>

              <!-- ⭐ Custom Message Box -->
              <div class="form-group message-group">
                <label class="form-label">
                  <span class="message-label-icon"><MessageSquareIcon :size="16" /></span>
                  Custom Message / Design Notes
                  <span class="optional-badge">Optional</span>
                </label>
                <div class="message-box-wrapper">
                  <textarea
                    v-model="customMessage"
                    class="form-textarea custom-message-area"
                    id="custom-message-input"
                    placeholder="E.g. 'Write PRIYA on the left tongue in gold', 'My zodiac sign is Scorpio', 'This is a birthday gift — can you add a small star?'..."
                    rows="4"
                    maxlength="500"
                  ></textarea>
                  <div class="char-count">{{ customMessage.length }}/500</div>
                </div>
                <p class="message-hint">
                  <LightbulbIcon :size="14" /> Be as detailed as possible. Our artists read every message before starting your piece.
                </p>
              </div>

              <!-- Quantity -->
              <div class="form-group">
                <label class="form-label">Quantity</label>
                <div class="qty-row">
                  <button class="qty-btn" @click="qty = Math.max(1, qty - 1)" id="qty-minus">−</button>
                  <span class="qty-val">{{ qty }}</span>
                  <button class="qty-btn" @click="qty = Math.min(product.stock, qty + 1)" id="qty-plus">+</button>
                  <span class="stock-note">{{ product.stock }} available</span>
                </div>
              </div>

              <!-- Actions -->
              <div class="pd-actions">
                <template v-if="isSignedIn">
                  <button class="btn btn-orange btn-lg pd-btn-main" @click="addToCart" id="add-to-cart-btn" :disabled="!canOrder">
                    <ShoppingBagIcon :size="18" /> Add to Cart
                  </button>
                  <button class="btn btn-primary btn-lg" @click="buyNow" id="buy-now-btn" :disabled="!canOrder">
                    Buy Now
                  </button>
                </template>
                <template v-else>
                  <SignInButton mode="modal">
                    <button class="btn btn-orange btn-lg pd-btn-main" style="width: 100%; display: flex; justify-content: center; gap: 8px;" id="signin-to-order-btn" :disabled="!canOrder">
                      <ShoppingBagIcon :size="18" /> Sign In to Add to Cart
                    </button>
                  </SignInButton>
                </template>
              </div>
              <p v-if="!canOrder" class="validation-hint">Please select {{ !selectedSize && product.sizes.length > 1 ? 'a size' : '' }}{{ !selectedSize && product.sizes.length > 1 && !selectedColor && product.colors.length > 0 ? ' and ' : '' }}{{ !selectedColor && product.colors.length > 0 ? 'a colour' : '' }} to continue.</p>

              <!-- Trust Row -->
              <div class="trust-row">
                <div class="trust-item"><ShieldCheckIcon :size="16" /> Secure Checkout</div>
                <div class="trust-item"><PaletteIcon :size="16" /> Artist Verified</div>
                <div class="trust-item"><TruckIcon :size="16" /> Fast Dispatch</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Product Details & Specs -->
      <section class="section-sm details-section" v-if="product.description || product.description_short">
        <div class="container details-grid">
          <!-- Major Description -->
          <div class="detail-block animate-fade-up" v-if="product.description">
            <h2 class="display" style="font-size: 1.5rem; margin-bottom: 16px;">Product Details</h2>
            <p class="detail-desc">{{ product.description }}</p>
          </div>
          <!-- Minor Description -->
          <div class="detail-block animate-fade-up delay-1" v-if="product.description_short">
            <h2 class="display" style="font-size: 1.5rem; margin-bottom: 16px;">More Info</h2>
            <p class="detail-desc">{{ product.description_short }}</p>
          </div>
        </div>
      </section>

      <!-- Toast -->
      <Transition name="fade-in">
        <div v-if="toast" class="toast toast-success" role="alert" style="display: flex; align-items: center; gap: 8px;">
          <CheckCircleIcon :size="18" /> {{ toast }}
        </div>
      </Transition>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuth, SignInButton } from '@clerk/vue'
import { SearchIcon, FlameIcon, MessageSquareIcon, LightbulbIcon, ShoppingBagIcon, ShieldCheckIcon, PaletteIcon, TruckIcon, CheckCircleIcon } from 'lucide-vue-next'
import { useKurvStore } from '../stores/store.js'

const store = useKurvStore()
const route = useRoute()
const router = useRouter()
const { isSignedIn } = useAuth()

onMounted(async () => {
  if (store.products.length === 0) {
    await store.fetchProducts()
  }
})

const product = computed(() => store.getProductById(route.params.id))
const activeImage = ref(product.value?.image)
const selectedSize = ref('')
const selectedColor = ref('')
const customMessage = ref('')
const qty = ref(1)
const toast = ref('')

watch(product, (p) => { if (p) activeImage.value = p.image })

const canOrder = computed(() => {
  const needsSize = product.value?.sizes?.length > 1
  const needsColor = product.value?.colors?.length > 0
  const sizeOk = !needsSize || selectedSize.value
  const colorOk = !needsColor || selectedColor.value
  return sizeOk && colorOk
})

function showToast(msg) {
  toast.value = msg
  setTimeout(() => toast.value = '', 3000)
}

function addToCart() {
  for (let i = 0; i < qty.value; i++) {
    store.addToCart(product.value, {
      size: selectedSize.value || product.value.sizes?.[0] || 'One Size',
      color: selectedColor.value || '#FFFFFF',
      customMessage: customMessage.value,
    })
  }
  showToast(`Added ${qty.value}× ${product.value.name} to cart!`)
}

function buyNow() {
  addToCart()
  router.push('/cart')
}
</script>

<style scoped>
.product-detail { min-height: 80vh; }

/* Grid */
.pd-grid { display: grid; grid-template-columns: 1fr 1fr; gap: var(--space-16); align-items: start; }

/* Gallery */
.pd-gallery { position: sticky; top: calc(var(--header-h) + 24px); }
.gallery-main {
  position: relative;
  aspect-ratio: 1;
  border-radius: var(--radius-xl);
  overflow: hidden;
  background: var(--clr-cream);
  box-shadow: var(--shadow-lg);
  margin-bottom: var(--space-4);
}
.gallery-main-img { width: 100%; height: 100%; transition: transform 0.4s var(--ease-out); }
.gallery-main:hover .gallery-main-img { transform: scale(1.04); }
.gallery-badges { position: absolute; top: var(--space-4); left: var(--space-4); display: flex; gap: var(--space-2); flex-direction: column; }
.badge-low { padding: 4px 12px; background: rgba(232,96,52,.12); color: var(--clr-orange-dark); font-size: 0.75rem; font-weight: 600; border-radius: var(--radius-full); border: 1px solid rgba(232,96,52,.25); display: flex; align-items: center; gap: 4px; }

.gallery-thumbs { display: flex; gap: var(--space-3); }
.thumb-btn {
  width: 72px; height: 72px;
  border-radius: var(--radius-md);
  overflow: hidden;
  border: 2px solid var(--clr-border);
  cursor: pointer;
  padding: 0;
  background: none;
  transition: border-color var(--duration-fast);
  flex-shrink: 0;
}
.thumb-btn img { width: 100%; height: 100%; object-fit: cover; }
.thumb-btn.active { border-color: var(--clr-orange); box-shadow: 0 0 0 3px rgba(232,96,52,.2); }
.thumb-btn:hover { border-color: var(--clr-slate); }

/* Info */
.pd-meta { display: flex; align-items: center; gap: var(--space-4); margin-bottom: var(--space-4); flex-wrap: wrap; }
.pd-title { font-size: clamp(1.8rem, 3vw, 2.5rem); color: var(--clr-slate-dark); margin-bottom: var(--space-2); }
.pd-tagline { color: var(--clr-text-muted); font-size: 1rem; margin-bottom: var(--space-5); }
.pd-price-row { display: flex; align-items: baseline; gap: var(--space-3); margin-bottom: var(--space-5); flex-wrap: wrap; }
.pd-tags { display: flex; flex-wrap: wrap; gap: var(--space-2); margin-bottom: var(--space-5); }

/* Form Structure */
.order-form { display: flex; flex-direction: column; gap: var(--space-6); }

/* Size */
.size-grid { display: flex; flex-wrap: wrap; gap: var(--space-2); }
.size-btn {
  padding: 8px 16px;
  border-radius: var(--radius-md);
  border: 1.5px solid var(--clr-border);
  background: var(--clr-white);
  font-family: var(--font-sans);
  font-size: 0.85rem; font-weight: 500;
  cursor: pointer;
  transition: all var(--duration-fast) var(--ease-out);
  color: var(--clr-text-secondary);
}
.size-btn:hover { border-color: var(--clr-slate); color: var(--clr-slate); }
.size-btn.active { background: var(--clr-slate); color: white; border-color: var(--clr-slate); }

/* Color */
.color-row { display: flex; gap: var(--space-3); flex-wrap: wrap; }
.color-dot {
  width: 32px; height: 32px;
  border-radius: 50%;
  border: 2.5px solid transparent;
  cursor: pointer;
  transition: all var(--duration-fast) var(--ease-out);
  padding: 0;
  box-shadow: var(--shadow-xs);
}
.color-dot:hover { transform: scale(1.15); }
.color-dot.active { box-shadow: 0 0 0 3px white, 0 0 0 5px var(--clr-orange); transform: scale(1.1); }

/* Custom Message */
.message-group { background: linear-gradient(135deg, rgba(232,96,52,.03) 0%, rgba(43,61,81,.03) 100%); border: 1.5px solid rgba(232,96,52,.2); border-radius: var(--radius-lg); padding: var(--space-5); }
.message-label-icon { font-size: 1rem; }
.optional-badge { font-size: 0.7rem; background: var(--clr-cream); color: var(--clr-text-muted); padding: 2px 8px; border-radius: var(--radius-full); margin-left: 8px; font-weight: 500; }
.message-box-wrapper { position: relative; }
.custom-message-area { border-color: rgba(232,96,52,.25); background: white; }
.custom-message-area:focus { border-color: var(--clr-orange); box-shadow: 0 0 0 3px rgba(232,96,52,.1); }
.char-count { position: absolute; bottom: 10px; right: 12px; font-size: 0.72rem; color: var(--clr-text-muted); }
.message-hint { font-size: 0.8rem; color: var(--clr-text-muted); margin-top: var(--space-3); line-height: 1.5; display: flex; align-items: flex-start; gap: 6px; }

/* Qty */
.qty-row { display: flex; align-items: center; gap: var(--space-3); }
.qty-btn { width: 36px; height: 36px; border-radius: var(--radius-md); border: 1.5px solid var(--clr-border); background: var(--clr-white); font-size: 1.2rem; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all var(--duration-fast); color: var(--clr-slate); font-weight: 600; }
.qty-btn:hover { background: var(--clr-slate); color: white; border-color: var(--clr-slate); }
.qty-val { font-size: 1.1rem; font-weight: 700; min-width: 24px; text-align: center; color: var(--clr-text-primary); }
.stock-note { font-size: 0.78rem; color: var(--clr-text-muted); margin-left: var(--space-2); }

/* Actions */
.pd-actions { display: flex; gap: var(--space-4); }
.pd-btn-main { flex: 1; }
.validation-hint { font-size: 0.8rem; color: var(--clr-orange); margin-top: -8px; }

/* Trust */
.trust-row { display: flex; gap: var(--space-6); flex-wrap: wrap; }
.trust-item { display: flex; align-items: center; gap: var(--space-2); font-size: 0.8rem; color: var(--clr-text-muted); font-weight: 500; }

/* Details Section */
.details-section { background: var(--clr-cream); border-top: 1px solid var(--clr-border); }
.details-grid { display: grid; grid-template-columns: 1fr 1fr; gap: var(--space-16); }
.detail-desc { color: var(--clr-text-secondary); line-height: 1.9; font-size: 0.95rem; }
.details-list { list-style: none; display: flex; flex-direction: column; gap: var(--space-3); }
.details-item { display: flex; align-items: flex-start; gap: var(--space-3); font-size: 0.925rem; color: var(--clr-text-secondary); line-height: 1.6; }
.details-check { color: var(--clr-orange); font-weight: 700; flex-shrink: 0; margin-top: 2px; }

/* Toast */
.fade-in-enter-active, .fade-in-leave-active { transition: opacity 0.3s, transform 0.3s var(--ease-out); }
.fade-in-enter-from, .fade-in-leave-to { opacity: 0; transform: translateY(12px) scale(0.96); }

/* Responsive */
@media (max-width: 1024px) {
  .pd-grid { grid-template-columns: 1fr; }
  .pd-gallery { position: static; }
  .details-grid { grid-template-columns: 1fr; }
}
@media (max-width: 640px) {
  .pd-actions { flex-direction: column; }
}
</style>
