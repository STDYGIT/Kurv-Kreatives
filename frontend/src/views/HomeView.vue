<template>
  <div class="home-view">
  <!-- Hero Section -->
  <section class="hero hero-gradient">
    <div class="container hero-inner">
      <div class="hero-content animate-fade-up">
        <span class="label hero-label">{{ store.heroSettings.label }}</span>
        <h1 class="display hero-title">
          {{ store.heroSettings.title_line1 }}<br />
          <em>{{ store.heroSettings.title_line2 }}</em>
        </h1>
        <p class="hero-desc">{{ store.heroSettings.description }}</p>
        <div class="hero-actions">
          <RouterLink v-if="store.heroSettings.button_link?.startsWith('/')" :to="store.heroSettings.button_link || '/shop'" class="btn btn-primary btn-lg">{{ store.heroSettings.button_text }}</RouterLink>
          <a v-else :href="store.heroSettings.button_link || '#featured'" class="btn btn-primary btn-lg">{{ store.heroSettings.button_text }}</a>
        </div>
      </div>

      <div class="hero-visual animate-fade-up delay-2">
        <div class="hero-image-stack">
          <div class="hero-img-card hero-img-card--back">
            <img :src="store.heroSettings.image_back" alt="Art piece" />
          </div>
          <div class="hero-img-card hero-img-card--front">
            <img :src="store.heroSettings.image_front" alt="Custom sneakers" />
            <div class="hero-img-badge">
              <PaletteIcon :size="16" />
              <span>{{ store.heroSettings.badge_text }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Stats -->
    <div class="container">
      <div class="hero-stats">
        <div class="stat" v-for="s in stats" :key="s.label">
          <span class="stat-value">{{ s.value }}</span>
          <span class="stat-label">{{ s.label }}</span>
        </div>
      </div>
    </div>
  </section>

  <!-- Featured Products -->
  <section class="section" id="featured">
    <div class="container">
      <div class="featured-header text-center" style="margin-bottom: var(--space-8);">
        <span class="label">Our Collection</span>
        <h2 class="display">Featured Creations</h2>
      </div>

      <!-- Loading Skeleton -->
      <div v-if="store.productsLoading" class="products-grid">
        <div v-for="n in 4" :key="n" class="product-skeleton">
          <div class="skeleton-img"></div>
          <div class="skeleton-body">
            <div class="skeleton-line short"></div>
            <div class="skeleton-line"></div>
          </div>
        </div>
      </div>

      <!-- Error -->
      <div v-else-if="store.productsError" class="empty-state">
        <p>{{ store.productsError }}</p>
      </div>

      <!-- Grid -->
      <div v-else class="products-grid">
        <ProductCard
          v-for="(product, i) in featuredProducts"
          :key="product.id"
          :product="product"
          :class="`animate-fade-up delay-${Math.min(i + 1, 4)}`"
        />
      </div>

      <div class="text-center" style="margin-top: var(--space-8);">
        <RouterLink to="/shop" class="btn btn-outline btn-lg">See More Items</RouterLink>
      </div>
    </div>
  </section>

  <!-- Review Section -->
  <section class="section review-section">
    <div class="container">
      <!-- Review Skeleton -->
      <div v-if="pageLoading" class="review-layout">
        <div class="review-text-col">
          <div class="skeleton-line" style="width: 60%; height: 40px; margin-bottom: 24px; background: rgba(255,255,255,0.15);"></div>
          <div class="skeleton-line" style="width: 100%; height: 14px; margin-bottom: 10px; background: rgba(255,255,255,0.1);"></div>
          <div class="skeleton-line" style="width: 85%; height: 14px; margin-bottom: 10px; background: rgba(255,255,255,0.1);"></div>
          <div class="skeleton-line" style="width: 70%; height: 14px; background: rgba(255,255,255,0.1);"></div>
        </div>
        <div class="review-video-col">
          <div class="video-stack">
            <div v-for="n in 3" :key="n" style="width: 140px; aspect-ratio: 9/16; border-radius: var(--radius-lg); background: rgba(255,255,255,0.08); animation: shimmer 1.4s infinite; background-size: 200% 100%;"></div>
          </div>
        </div>
      </div>

      <!-- Review Content -->
      <div v-else class="review-layout">
        <div class="review-text-col animate-fade-up">
          <h2 class="display review-title">More Than Just Art</h2>
          <p class="review-body">{{ store.reviewSettings?.text }}</p>
          <div class="review-badge">
            <span class="stars">★★★★★</span>
            <span>Loved by 200+ Customers</span>
          </div>
        </div>
        <div class="review-video-col animate-fade-up delay-2">
          <div class="video-stack">
            <div 
              v-for="(vid, idx) in store.reviewSettings?.videos" 
              :key="idx" 
              class="video-wrapper" 
              v-show="vid?.url"
              @click="handleVideoClick($event, vid.url)"
              :title="activeVideoUrl === vid.url ? 'Click to watch full screen' : 'Click to unmute'"
            >
              <video :src="vid?.url" class="review-vid" autoplay muted loop playsinline></video>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- Video Lightbox -->
  <Teleport to="body">
    <Transition name="lightbox">
      <div v-if="lightboxUrl" class="video-lightbox-overlay" @click.self="closeLightbox">
        <div class="video-lightbox-box">
          <button class="lightbox-close" @click="closeLightbox" aria-label="Close">✕</button>
          <video 
            ref="lightboxVideoEl"
            :src="lightboxUrl" 
            class="lightbox-video" 
            autoplay 
            loop
            playsinline
            @click="toggleLightboxPlayback"
          ></video>
        </div>
      </div>
    </Transition>
  </Teleport>

  <!-- Category Bento Box -->
  <section class="section bento-section">
    <div class="container">
      <div class="text-center" style="margin-bottom: var(--space-8);">
        <span class="label">Collections</span>
        <h2 class="display">Shop by Category</h2>
      </div>

      <!-- Bento Skeleton -->
      <div v-if="pageLoading" class="bento-grid">
        <div v-for="n in 5" :key="n" class="bento-item" :class="`bento-item-${n - 1}`" style="background: linear-gradient(90deg, #e8e4dc 25%, #ddd9d0 50%, #e8e4dc 75%); background-size: 200% 100%; animation: shimmer 1.4s infinite;"></div>
      </div>

      <!-- Bento Grid -->
      <div v-else class="bento-grid">
        <RouterLink 
          v-for="(cat, idx) in bentoCategories" 
          :key="cat.id" 
          :to="`/shop?category=${cat.name}`"
          class="bento-item"
          :class="[`bento-item-${idx}`, { 'has-image': !!cat.image_url }]"
          :style="cat.image_url ? { backgroundImage: `url(${cat.image_url})`, backgroundSize: 'cover', backgroundPosition: 'center' } : {}"
        >
          <div class="bento-overlay"></div>
          <div class="bento-content">
            <h3>{{ cat.name }}</h3>
            <span>Explore &rarr;</span>
          </div>
        </RouterLink>
      </div>
    </div>
  </section>

  <!-- Why Kurv Kreatives -->
  <section class="section-sm why-section">
    <div class="container">
      <div class="why-header">
        <span class="label">Why Choose Us</span>
        <h2 class="display">The Kurv Difference</h2>
      </div>
      <div class="why-grid">
        <div class="why-card" v-for="(w, i) in whyCards" :key="w.title" :class="`animate-fade-up delay-${i + 1}`">
          <div class="why-icon"><component :is="w.icon" :size="36" color="var(--clr-orange)" /></div>
          <h3 class="why-title">{{ w.title }}</h3>
          <p class="why-desc">{{ w.desc }}</p>
        </div>
      </div>
    </div>
  </section>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { PaletteIcon, MailIcon, PackageIcon, RefreshCwIcon, Volume2Icon, MaximizeIcon } from 'lucide-vue-next'
import { useKurvStore } from '../stores/store.js'
import ProductCard from '../components/ProductCard.vue'

const store = useKurvStore()
const pageLoading = ref(true)

onMounted(async () => {
  const fetches = [
    store.fetchHeroSettings(),
    store.fetchReviewSettings(),
    store.fetchFeaturedSettings(),
  ]
  if (store.products.length === 0) fetches.push(store.fetchProducts())
  if (store.categories.length === 0) fetches.push(store.fetchCategories())
  await Promise.all(fetches)
  pageLoading.value = false
})

const featuredProducts = computed(() => {
  const settings = store.featuredSettings
  const limit = settings?.limit || 4
  const selectedIds = settings?.product_ids || []
  const active = store.products.filter(p => p.is_active)
  
  if (selectedIds.length > 0) {
    // Show specifically selected products (in selection order), then fill up to limit with others
    const selected = selectedIds.map(id => active.find(p => p.id === id)).filter(Boolean)
    return selected.slice(0, limit)
  }
  return active.slice(0, limit)
})

const bentoCategories = computed(() => {
  return store.categories.slice(0, 5) // Up to 5 for the bento layout
})

function toggleMute(e) {
  e.target.muted = !e.target.muted
}

// ─── Video Lightbox & Unmute ──────────────────────────────────
const lightboxUrl = ref(null)
const lightboxVideoEl = ref(null)
const activeVideoUrl = ref(null)

function handleVideoClick(e, url) {
  const wrapper = e.currentTarget
  const video = wrapper.querySelector('video')
  
  if (activeVideoUrl.value !== url) {
    // First click: Unmute this video and mute others
    if (video) video.muted = false;
    
    document.querySelectorAll('.review-vid').forEach(v => {
      if (v !== video) v.muted = true;
    });
    
    activeVideoUrl.value = url;
  } else {
    // Second click: Open full screen
    if (video) video.muted = true;
    activeVideoUrl.value = null;
    openVideoLightbox(url);
  }
}

function openVideoLightbox(url) {
  lightboxUrl.value = url
  document.body.style.overflow = 'hidden'
}

function toggleLightboxPlayback(e) {
  const video = e.target
  if (video.paused) {
    video.play()
  } else {
    video.pause()
  }
}

function closeLightbox() {
  lightboxUrl.value = null
  document.body.style.overflow = ''
}

function handleLightboxKey(e) {
  if (e.key === 'Escape') closeLightbox()
}

onMounted(() => window.addEventListener('keydown', handleLightboxKey))
onUnmounted(() => {
  window.removeEventListener('keydown', handleLightboxKey)
  document.body.style.overflow = ''
})

const stats = computed(() => store.heroSettings.stats || [])

const whyCards = [
  { icon: PaletteIcon, title: 'Truly Original', desc: 'Every piece is made from scratch. No prints, no mass production — only genuine hand-painted art.' },
  { icon: MailIcon, title: 'Custom Messages', desc: 'Add a personal message, quote, or special instruction with every order for a deeply personal touch.' },
  { icon: PackageIcon, title: 'Branded Packaging', desc: 'Arrives in a signature Kurv Kreatives box, gift-ready and beautifully presented.' },
  { icon: RefreshCwIcon, title: 'Revision Rounds', desc: 'Not 100% happy? We include revision rounds on commissions so you love the final piece.' },
]
</script>

<style scoped>
/* Hero */
.hero { padding: var(--space-24) 0 var(--space-16); }
.hero-inner { display: grid; grid-template-columns: 1fr 1fr; align-items: center; gap: var(--space-16); padding-bottom: var(--space-16); }
.hero-label { color: var(--clr-orange); margin-bottom: var(--space-4); display: block; }
.hero-title { font-size: clamp(2.5rem, 5vw, 4rem); color: var(--clr-slate-dark); margin-bottom: var(--space-5); line-height: 1.1; }
.hero-title em { color: var(--clr-orange); font-style: normal; }
.hero-desc { font-size: 1.05rem; color: var(--clr-text-secondary); line-height: 1.8; max-width: 440px; margin-bottom: var(--space-8); }
.hero-actions { display: flex; gap: var(--space-4); flex-wrap: wrap; }

/* Hero Visual */
.hero-visual { display: flex; justify-content: center; }
.hero-image-stack { position: relative; width: 380px; height: 420px; }
.hero-img-card { position: absolute; border-radius: var(--radius-xl); overflow: hidden; box-shadow: var(--shadow-xl); }
.hero-img-card img { width: 100%; height: 100%; object-fit: cover; }
.hero-img-card--back {
  width: 280px; height: 320px;
  top: 40px; right: 0;
  transform: rotate(6deg);
  background: var(--clr-cream);
}
.hero-img-card--front {
  width: 260px; height: 300px;
  top: 0; left: 0;
  transform: rotate(-3deg);
  border: 4px solid var(--clr-white);
}
.hero-img-badge {
  position: absolute; bottom: var(--space-4); left: var(--space-4);
  background: rgba(255,255,255,.9);
  backdrop-filter: blur(8px);
  padding: 8px 14px;
  border-radius: var(--radius-full);
  display: flex; align-items: center; gap: var(--space-2);
  font-size: 0.8rem; font-weight: 600; color: var(--clr-slate);
  box-shadow: var(--shadow-md);
}

/* Stats */
.hero-stats {
  display: flex;
  gap: 0;
  background: var(--clr-white);
  border-radius: var(--radius-xl);
  border: 1px solid var(--clr-border);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}
.stat {
  flex: 1; padding: var(--space-6) var(--space-8);
  display: flex; flex-direction: column; align-items: center; gap: var(--space-1);
  border-right: 1px solid var(--clr-border);
}
.stat:last-child { border-right: none; }
.stat-value { font-size: 1.75rem; font-weight: 800; color: var(--clr-slate); font-family: var(--font-serif); }
.stat-label { font-size: 0.78rem; color: var(--clr-text-muted); font-weight: 500; text-align: center; }

/* Catalog */
.catalog-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: var(--space-6); gap: var(--space-6); flex-wrap: wrap; }
.catalog-title { margin-top: var(--space-2); }
.catalog-controls {
  display: flex;
  gap: var(--space-4);
  align-items: center;
  flex-wrap: wrap;
}
.search-wrapper, .sort-wrapper {
  position: relative;
  height: 42px;
}
.search-wrapper {
  flex: 1;
  min-width: 240px;
}
.sort-wrapper {
  min-width: 180px;
}
.catalog-search, .catalog-sort {
  width: 100%;
  height: 100%;
  padding: 10px 16px;
  border-radius: var(--radius-lg);
  border: 1.5px solid var(--clr-border);
  background: var(--clr-white);
  font-family: var(--font-sans);
  font-size: 0.88rem;
  color: var(--clr-slate);
  transition: all var(--duration-fast) var(--ease-out);
  box-sizing: border-box;
}
.catalog-search {
  padding-left: 38px;
  padding-right: 32px;
}
.catalog-sort {
  padding-right: 36px;
  cursor: pointer;
  appearance: none;
  -webkit-appearance: none;
}
.catalog-search:focus, .catalog-sort:focus {
  outline: none;
  border-color: var(--clr-slate);
  box-shadow: 0 0 0 3px rgba(26, 26, 46, 0.05);
}
.search-icon-svg {
  position: absolute;
  left: 14px;
  top: 13px;
  color: var(--clr-text-muted);
  pointer-events: none;
}
.clear-icon-svg {
  position: absolute;
  right: 14px;
  top: 14px;
  color: var(--clr-text-muted);
  cursor: pointer;
  transition: color var(--duration-fast);
}
.clear-icon-svg:hover {
  color: var(--clr-slate);
}
.sort-icon-svg {
  position: absolute;
  right: 14px;
  top: 13px;
  color: var(--clr-text-muted);
  pointer-events: none;
}
.catalog-filters-container {
  margin-bottom: var(--space-10);
}
.catalog-filters { display: flex; gap: var(--space-2); flex-wrap: wrap; }
.filter-btn {
  padding: 8px 18px;
  border-radius: var(--radius-full);
  border: 1.5px solid var(--clr-border);
  background: var(--clr-white);
  font-family: var(--font-sans);
  font-size: 0.85rem;
  font-weight: 500;
  color: var(--clr-text-secondary);
  cursor: pointer;
  transition: all var(--duration-fast) var(--ease-out);
}
.filter-btn:hover { border-color: var(--clr-slate); color: var(--clr-slate); }
.filter-btn.active { background: var(--clr-slate); color: white; border-color: var(--clr-slate); }

.products-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: var(--space-6); }

/* Loading skeleton */
.product-skeleton {
  background: var(--clr-white);
  border-radius: var(--radius-xl);
  border: 1px solid var(--clr-border);
  overflow: hidden;
}
.skeleton-img {
  aspect-ratio: 4/3;
  background: linear-gradient(90deg, var(--clr-cream) 25%, #ede9e2 50%, var(--clr-cream) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
}
.skeleton-body { padding: var(--space-5); display: flex; flex-direction: column; gap: var(--space-3); }
.skeleton-line {
  height: 14px; border-radius: var(--radius-sm);
  background: linear-gradient(90deg, var(--clr-cream) 25%, #ede9e2 50%, var(--clr-cream) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
}
.skeleton-line.short { width: 40%; }
.skeleton-line.medium { width: 65%; }
@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

/* Why Section */
.why-section { background: var(--clr-cream); border-top: 1px solid var(--clr-border); border-bottom: 1px solid var(--clr-border); padding: var(--space-16) 0; }
.why-header { text-align: center; margin-bottom: var(--space-12); }
.why-header .label { color: var(--clr-orange); }
.why-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: var(--space-6); }
.why-card { background: var(--clr-white); padding: var(--space-8); border-radius: var(--radius-xl); border: 1px solid var(--clr-border); text-align: center; transition: box-shadow var(--duration-base), transform var(--duration-base); }
.why-card:hover { box-shadow: var(--shadow-md); transform: translateY(-4px); }
.why-icon { display: flex; justify-content: center; margin-bottom: var(--space-4); }
.why-title { font-size: 1rem; font-weight: 700; margin-bottom: var(--space-3); color: var(--clr-slate); }
.why-desc { font-size: 0.875rem; color: var(--clr-text-muted); line-height: 1.7; }

/* CTA */
.cta-section { background: var(--clr-slate-dark); padding: var(--space-16) 0; }
.cta-inner { display: flex; align-items: center; justify-content: space-between; gap: var(--space-8); flex-wrap: wrap; }
.cta-title { color: white; font-size: clamp(1.5rem, 3vw, 2.25rem); margin-bottom: var(--space-3); }
.cta-desc { color: rgba(255,255,255,.6); font-size: 1rem; max-width: 480px; }
.btn-white { background: white; color: var(--clr-slate-dark); }
.btn-white:hover { background: var(--clr-cream); transform: translateY(-2px); box-shadow: var(--shadow-md); }

/* Review Section */
.review-section {
  background: var(--clr-slate-dark);
  color: var(--clr-white);
  padding: var(--space-16) 0;
}
.review-layout {
  display: grid; grid-template-columns: 1fr 1fr;
  gap: var(--space-16); align-items: center;
}
.review-title {
  color: var(--clr-white);
  margin-bottom: var(--space-6);
}
.review-body {
  font-size: 1.15rem;
  color: rgba(255,255,255,0.8);
  line-height: 1.8;
  margin-bottom: var(--space-8);
}
.review-badge {
  display: flex; flex-direction: column; gap: var(--space-2);
}
.review-badge .stars { color: #facc15; letter-spacing: 2px; font-size: 1.25rem; }
.review-badge span { font-size: 0.9rem; font-weight: 500; letter-spacing: 0.05em; color: rgba(255,255,255,0.6); text-transform: uppercase; }

.review-video-col { display: flex; justify-content: flex-end; }
.video-stack {
  display: flex; gap: var(--space-4);
}
.video-wrapper {
  width: 140px; aspect-ratio: 9/16;
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-lg);
  border: 2px solid rgba(255,255,255,0.1);
  background: #000;
}
.review-vid {
  width: 100%; height: 100%;
  object-fit: cover;
  cursor: pointer;
}

/* Lightbox */
.video-lightbox-overlay {
  position: fixed; inset: 0; z-index: 9999;
  background: rgba(0,0,0,0.9); backdrop-filter: blur(10px);
  display: flex; align-items: center; justify-content: center;
  padding: 40px 20px;
}
.video-lightbox-box {
  position: relative; width: 100%; max-width: 320px; height: 75vh;
  display: flex; justify-content: center;
}
.lightbox-video { width: 100%; height: 100%; object-fit: contain; border-radius: 12px; }
.lightbox-close {
  position: absolute; top: -36px; right: 0;
  background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2); border-radius: 50%; width: 32px; height: 32px;
  color: white; font-size: 16px; cursor: pointer; display: flex; align-items: center; justify-content: center;
  transition: background 0.2s;
}
.lightbox-close:hover { background: rgba(255,255,255,0.2); }

.lightbox-enter-active, .lightbox-leave-active { transition: opacity 0.3s ease; }
.lightbox-enter-from, .lightbox-leave-to { opacity: 0; }
.lightbox-enter-active .video-lightbox-box { transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1); }
.lightbox-enter-from .video-lightbox-box { transform: scale(0.95); }

/* Category Bento Box */
.bento-section { padding: var(--space-16) 0; }
.bento-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  grid-template-rows: repeat(2, 240px);
  gap: var(--space-4);
}
.bento-item {
  position: relative;
  border-radius: var(--radius-xl);
  overflow: hidden;
  background: var(--clr-cream);
  text-decoration: none;
  display: flex; align-items: flex-end;
  padding: var(--space-6);
  transition: transform var(--duration-base);
}
.bento-item:hover { transform: translateY(-4px); }
.bento-item-0 { grid-column: span 2; grid-row: span 2; background: linear-gradient(135deg, #fdfbf7, #f3eedc); }
.bento-item-1 { grid-column: span 2; background: linear-gradient(135deg, #1e293b, #0f172a); color: white; }
.bento-item-2 { grid-column: span 1; background: linear-gradient(135deg, #f97316, #ea580c); color: white; }
.bento-item-3 { grid-column: span 1; background: linear-gradient(135deg, #fef3c7, #fde68a); }
.bento-overlay {
  position: absolute; inset: 0;
  background: rgba(0,0,0,0.03);
  transition: background var(--duration-base);
}
.bento-item.has-image .bento-overlay { background: rgba(0,0,0,0.35); }
.bento-item.has-image .bento-content h3 { color: white; text-shadow: 0 1px 8px rgba(0,0,0,0.5); }
.bento-item.has-image .bento-content span { color: rgba(255,255,255,0.85); }
.bento-item:hover .bento-overlay { background: rgba(0,0,0,0.08); }
.bento-item.has-image:hover .bento-overlay { background: rgba(0,0,0,0.5); }
.bento-content {
  position: relative; z-index: 2;
  display: flex; flex-direction: column; gap: var(--space-2);
}
.bento-content h3 {
  font-size: 1.5rem; font-family: var(--font-serif);
  color: inherit; margin: 0; line-height: 1.1;
}
.bento-item-0 .bento-content h3 { font-size: 2.25rem; }
.bento-content span {
  font-size: 0.85rem; font-weight: 600;
  text-transform: uppercase; letter-spacing: 0.1em;
  opacity: 0.8;
}

@media (max-width: 1024px) {
  .hero-inner { grid-template-columns: 1fr; text-align: center; }
  .hero-visual { display: none; }
  .hero-desc { margin: 0 auto var(--space-8); }
  .hero-actions { justify-content: center; }
  .products-grid { grid-template-columns: repeat(2, 1fr); }
  .why-grid { grid-template-columns: repeat(2, 1fr); }
  .review-layout { grid-template-columns: 1fr; text-align: center; gap: var(--space-8); }
  .review-badge { align-items: center; }
  .review-video-col { justify-content: center; }
  .bento-grid { grid-template-columns: repeat(2, 1fr); grid-template-rows: auto; }
  .bento-item { grid-column: span 1 !important; grid-row: span 1 !important; aspect-ratio: 1; }
}
@media (max-width: 640px) {
  .hero { padding: var(--space-12) 0 var(--space-8); }
  .hero-inner { padding-bottom: var(--space-8); gap: var(--space-6); }
  .hero-title { font-size: clamp(1.9rem, 8vw, 2.6rem); }
  .hero-desc { font-size: 0.95rem; margin-bottom: var(--space-6); }
  .hero-actions { flex-direction: column; align-items: stretch; gap: var(--space-3); }
  .hero-actions .btn { text-align: center; justify-content: center; }
  .products-grid { grid-template-columns: 1fr 1fr; gap: var(--space-3); }
  .why-grid { grid-template-columns: 1fr 1fr; gap: var(--space-4); }
  .why-card { padding: var(--space-5); }
  .why-icon { font-size: 1.8rem; }
  .hero-stats { display: grid; grid-template-columns: 1fr 1fr; }
  .stat { border-right: none; border-bottom: 1px solid var(--clr-border); padding: var(--space-4); }
  .stat:nth-child(odd) { border-right: 1px solid var(--clr-border); }
  .stat:nth-last-child(-n+2) { border-bottom: none; }
  .stat-value { font-size: 1.4rem; }
  .video-stack { flex-wrap: wrap; justify-content: center; }
  .video-wrapper { width: 110px; }
  .bento-grid { grid-template-columns: 1fr; }
  .cta-section { padding: var(--space-10) 0; }
  .cta-inner { flex-direction: column; text-align: center; align-items: center; }
  .cta-desc { max-width: 100%; }
}
@media (max-width: 420px) {
  .products-grid { grid-template-columns: 1fr; }
  .why-grid { grid-template-columns: 1fr; }
}
</style>
