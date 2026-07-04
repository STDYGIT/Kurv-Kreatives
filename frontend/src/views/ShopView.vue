<template>
  <div class="shop-view">
    <!-- Shop Header -->
    <section class="shop-header-section">
      <div class="container text-center">
        <h1 class="display">Shop Collection</h1>
        <p class="text-muted" style="max-width: 600px; margin: 16px auto 0;">Explore our full range of handcrafted and customized apparel and art pieces. Every item is painted with passion and precision.</p>
      </div>
    </section>

    <!-- Catalog -->
    <section class="catalog-section" id="catalog">
      <div class="container">
        <!-- Controls -->
        <div class="catalog-controls-bar">
          <!-- Filters -->
          <div class="catalog-filters">
            <button
              v-for="cat in categories"
              :key="cat"
              class="filter-btn"
              :class="{ active: activeCategory === cat }"
              @click="activeCategory = cat"
            >{{ cat }}</button>
          </div>
          
          <div class="catalog-controls">
            <!-- Search box -->
            <div class="search-wrapper">
              <input 
                type="text" 
                v-model="searchQuery" 
                placeholder="Search by name..." 
                class="catalog-search"
              />
              <SearchIcon :size="16" class="search-icon-svg" />
              <XIcon v-if="searchQuery" @click="searchQuery = ''" :size="14" class="clear-icon-svg" />
            </div>
            
            <!-- Sort dropdown -->
            <div class="sort-wrapper">
              <select v-model="sortBy" class="catalog-sort">
                <option value="featured">Featured</option>
                <option value="price-asc">Price: Low to High</option>
                <option value="price-desc">Price: High to Low</option>
              </select>
              <ChevronDownIcon :size="16" class="sort-icon-svg" />
            </div>
          </div>
        </div>

        <!-- Loading Skeleton -->
        <div v-if="store.productsLoading" class="products-grid">
          <div v-for="n in 8" :key="n" class="product-skeleton">
            <div class="skeleton-img"></div>
            <div class="skeleton-body">
              <div class="skeleton-line short"></div>
              <div class="skeleton-line"></div>
              <div class="skeleton-line medium"></div>
            </div>
          </div>
        </div>

        <!-- Error -->
        <div v-else-if="store.productsError" class="empty-state">
          <div class="empty-icon"><AlertCircleIcon :size="32" /></div>
          <h3>Could not load products</h3>
          <p>{{ store.productsError }}</p>
          <button class="btn btn-primary" style="margin-top: 16px" @click="store.fetchProducts()">Retry</button>
        </div>

        <!-- Grid -->
        <div v-else class="products-grid">
          <ProductCard
            v-for="(product, i) in filteredProducts"
            :key="product.id"
            :product="product"
            :class="`animate-fade-up delay-${Math.min(i + 1, 4)}`"
          />
        </div>

        <!-- Empty -->
        <div v-if="filteredProducts.length === 0 && !store.productsLoading && !store.productsError" class="empty-state">
          <div class="empty-icon"><PaletteIcon :size="32" /></div>
          <h3>{{ searchQuery ? 'No results found' : 'No products in this category yet' }}</h3>
          <p>{{ searchQuery ? 'Try adjusting your search query or filters.' : 'Check back soon — our artists are working on it!' }}</p>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { PaletteIcon, AlertCircleIcon, SearchIcon, XIcon, ChevronDownIcon } from 'lucide-vue-next'
import { useKurvStore } from '../stores/store.js'
import ProductCard from '../components/ProductCard.vue'

const store = useKurvStore()

onMounted(async () => {
  if (store.products.length === 0) {
    await store.fetchProducts()
  }
  if (store.categories.length === 0) {
    await store.fetchCategories()
  }
})

const activeCategory = ref('All')
const categories = computed(() => ['All', ...store.categories.map(c => c.name)])

const searchQuery = ref('')
const sortBy = ref('featured')

const filteredProducts = computed(() => {
  let list = [...store.products]
  
  if (activeCategory.value !== 'All') {
    list = list.filter(p => (p.category || '').toLowerCase() === activeCategory.value.toLowerCase())
  }
  
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase().trim()
    list = list.filter(p => p.name?.toLowerCase().includes(q))
  }
  
  if (sortBy.value === 'price-asc') {
    list.sort((a, b) => a.price - b.price)
  } else if (sortBy.value === 'price-desc') {
    list.sort((a, b) => b.price - a.price)
  }
  
  return list
})
</script>

<style scoped>
.shop-view { }
.shop-header-section { background: var(--clr-cream); border-bottom: 1px solid var(--clr-border); padding: var(--space-8) 0 var(--space-6); }
.catalog-section { padding: var(--space-8) 0 var(--space-12); }

.catalog-controls-bar {
  display: flex; align-items: center; justify-content: space-between; margin-bottom: var(--space-8); gap: var(--space-6); flex-wrap: wrap;
}

.catalog-filters { display: flex; gap: var(--space-2); flex-wrap: wrap; }
.filter-btn {
  padding: 8px 18px; border-radius: var(--radius-full); border: 1.5px solid var(--clr-border);
  background: var(--clr-white); font-family: var(--font-sans); font-size: 0.85rem; font-weight: 500;
  color: var(--clr-text-secondary); cursor: pointer; transition: all var(--duration-fast) var(--ease-out);
}
.filter-btn:hover { border-color: var(--clr-slate); color: var(--clr-slate); }
.filter-btn.active { background: var(--clr-slate); color: white; border-color: var(--clr-slate); }

.catalog-controls { display: flex; gap: var(--space-4); align-items: center; flex-wrap: wrap; }
.search-wrapper, .sort-wrapper { position: relative; height: 42px; }
.search-wrapper { flex: 1; min-width: 240px; }
.sort-wrapper { min-width: 180px; }

.catalog-search, .catalog-sort {
  width: 100%; height: 100%; padding: 10px 16px; border-radius: var(--radius-lg);
  border: 1.5px solid var(--clr-border); background: var(--clr-white);
  font-family: var(--font-sans); font-size: 0.88rem; color: var(--clr-slate);
  transition: all var(--duration-fast) var(--ease-out); box-sizing: border-box;
}
.catalog-search { padding-left: 38px; padding-right: 32px; }
.catalog-sort { padding-right: 36px; cursor: pointer; appearance: none; -webkit-appearance: none; }
.catalog-search:focus, .catalog-sort:focus { outline: none; border-color: var(--clr-slate); box-shadow: 0 0 0 3px rgba(26, 26, 46, 0.05); }

.search-icon-svg { position: absolute; left: 14px; top: 13px; color: var(--clr-text-muted); pointer-events: none; }
.clear-icon-svg { position: absolute; right: 14px; top: 14px; color: var(--clr-text-muted); cursor: pointer; transition: color var(--duration-fast); }
.clear-icon-svg:hover { color: var(--clr-slate); }
.sort-icon-svg { position: absolute; right: 14px; top: 13px; color: var(--clr-text-muted); pointer-events: none; }

.products-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: var(--space-6); }

.product-skeleton { background: var(--clr-white); border-radius: var(--radius-xl); border: 1px solid var(--clr-border); overflow: hidden; }
.skeleton-img { aspect-ratio: 4/3; background: linear-gradient(90deg, var(--clr-cream) 25%, #ede9e2 50%, var(--clr-cream) 75%); background-size: 200% 100%; animation: shimmer 1.4s infinite; }
.skeleton-body { padding: var(--space-5); display: flex; flex-direction: column; gap: var(--space-3); }
.skeleton-line { height: 14px; border-radius: var(--radius-sm); background: linear-gradient(90deg, var(--clr-cream) 25%, #ede9e2 50%, var(--clr-cream) 75%); background-size: 200% 100%; animation: shimmer 1.4s infinite; }
.skeleton-line.short { width: 40%; }
.skeleton-line.medium { width: 65%; }

@keyframes shimmer { 0% { background-position: 200% 0; } 100% { background-position: -200% 0; } }

@media (max-width: 1024px) {
  .products-grid { grid-template-columns: repeat(3, 1fr); }
}
@media (max-width: 768px) {
  .catalog-controls-bar { flex-direction: column; align-items: flex-start; }
  .catalog-filters { overflow-x: auto; flex-wrap: nowrap; padding-bottom: 4px; width: 100%; -webkit-overflow-scrolling: touch; }
  .filter-btn { flex-shrink: 0; }
  .products-grid { grid-template-columns: repeat(2, 1fr); gap: var(--space-4); }
}
@media (max-width: 480px) {
  .products-grid { grid-template-columns: 1fr; }
}
</style>
