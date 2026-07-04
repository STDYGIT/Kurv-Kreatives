<template>
  <RouterLink :to="`/product/${product.id}`" class="product-card" :id="`product-card-${product.id}`">
    <div class="card-image-wrap">
      <img :src="productImage" :alt="product.name" class="card-image img-cover" loading="lazy" />
      <div class="card-overlay">
        <span class="btn btn-orange btn-sm overlay-btn">View Details</span>
      </div>
      <div class="card-badges">
        <span v-if="product.stock <= 5" class="badge-low">Only {{ product.stock }} left</span>
      </div>
    </div>

    <div class="card-body">
      <div class="card-meta">
        <span class="label">{{ product.category }}</span>
      </div>

      <h3 class="card-title">{{ product.name }}</h3>
      <p class="card-tagline">{{ product.tagline }}</p>

      <div class="card-tags" v-if="productTags.length">
        <span v-for="tag in productTags.slice(0, 3)" :key="tag" class="tag">{{ tag }}</span>
      </div>

      <div class="card-footer">
        <div class="price-block">
          <span class="price-main">₹{{ Number(product.price).toLocaleString('en-IN') }}</span>
        </div>
        <div class="card-action">
          <ArrowRightIcon :size="18" />
        </div>
      </div>
    </div>
  </RouterLink>
</template>

<script setup>
import { computed } from 'vue'
import { ArrowRightIcon } from 'lucide-vue-next'

const props = defineProps({
  product: { type: Object, required: true },
})

// Backend returns images array; old local data has a flat `image` field
const productImage = computed(() =>
  props.product.image ||
  (props.product.images && props.product.images[0]?.url) ||
  'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&auto=format&fit=crop'
)

// Backend may return attributes with attr_type='tag', or a tags array
const productTags = computed(() => {
  if (Array.isArray(props.product.tags)) return props.product.tags
  if (Array.isArray(props.product.attributes)) {
    return props.product.attributes
      .filter(a => a.attr_type === 'tag' || a.attr_type === 'detail')
      .map(a => a.value)
  }
  return []
})
</script>

<style scoped>
.product-card {
  display: flex;
  flex-direction: column;
  background: var(--clr-white);
  border-radius: var(--radius-xl);
  border: 1px solid var(--clr-border);
  overflow: hidden;
  text-decoration: none;
  color: inherit;
  box-shadow: var(--shadow-xs);
  transition: box-shadow var(--duration-base) var(--ease-out), transform var(--duration-base) var(--ease-out);
}
.product-card:hover {
  box-shadow: var(--shadow-lg);
  transform: translateY(-6px);
}
.product-card:hover .card-image { transform: scale(1.05); }
.product-card:hover .card-overlay { opacity: 1; }
.product-card:hover .card-action { background: var(--clr-orange); color: white; }

/* Image */
.card-image-wrap { position: relative; aspect-ratio: 4/3; overflow: hidden; background: var(--clr-cream); }
.card-image { width: 100%; height: 100%; transition: transform var(--duration-slow) var(--ease-out); }

/* Overlay */
.card-overlay {
  position: absolute; inset: 0;
  display: flex; align-items: center; justify-content: center;
  background: rgba(43,61,81,.4);
  backdrop-filter: blur(2px);
  opacity: 0;
  transition: opacity var(--duration-base) var(--ease-out);
}

/* Badges */
.card-badges { position: absolute; top: var(--space-3); left: var(--space-3); display: flex; flex-direction: column; gap: var(--space-1); }
.badge-low {
  padding: 3px 10px; border-radius: var(--radius-full);
  background: rgba(232,96,52,.15); color: var(--clr-orange-dark);
  font-size: 0.7rem; font-weight: 600;
  border: 1px solid rgba(232,96,52,.3);
}

/* Body */
.card-body { padding: var(--space-5); display: flex; flex-direction: column; gap: var(--space-3); flex: 1; }
.card-meta { display: flex; align-items: center; justify-content: space-between; }
.card-title { font-size: 1.05rem; font-weight: 700; color: var(--clr-text-primary); line-height: 1.3; }
.card-tagline { font-size: 0.825rem; color: var(--clr-text-muted); line-height: 1.5; }
.card-tags { display: flex; flex-wrap: wrap; gap: var(--space-1); }
.review-count { color: var(--clr-text-muted); font-size: 0.75rem; margin-left: 4px; }

/* Footer */
.card-footer { display: flex; align-items: center; justify-content: space-between; margin-top: auto; padding-top: var(--space-3); border-top: 1px solid var(--clr-border); }
.price-block { display: flex; align-items: baseline; gap: var(--space-2); }
.card-action {
  width: 36px; height: 36px;
  border-radius: var(--radius-md);
  background: var(--clr-cream);
  display: flex; align-items: center; justify-content: center;
  color: var(--clr-slate);
  transition: all var(--duration-base) var(--ease-out);
  flex-shrink: 0;
}
</style>
