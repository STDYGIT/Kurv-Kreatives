<template>
  <footer class="footer">
    <div class="container footer-inner">
      <div class="footer-brand">
        
        <img src="/logo.png" alt="Kurv Kreatives" class="footer-logo" />
        <p class="footer-tagline">Kya Haal Hai? — Est. 2026</p>
        <p class="footer-desc">Hand-painted, curated, and crafted with love from our studio to your door.</p>
      </div>
      <div class="footer-links">
        <h4 class="footer-heading">Shop</h4>
        <RouterLink to="/Shop" class="footer-link">All Products</RouterLink>
        <RouterLink to="/cart" class="footer-link">Your Cart</RouterLink>
      </div>
      <div class="footer-links">
        <h4 class="footer-heading">Studio</h4>
        <a href="#" class="footer-link">Our Story</a>
      </div>
      <div class="footer-links">
        <h4 class="footer-heading">Connect</h4>
        <a href="#" class="footer-link">kurvedits@gmail.com</a>
      </div>
    </div>
    <div class="footer-bottom">
      <div class="container footer-bottom-inner">
        <p>© {{ year }} Kurv Kreatives. All rights reserved.</p>
        <div class="footer-badges">
          <span class="tag tag-slate">100% Handcrafted</span>
          <span class="tag tag-orange">Made in India</span>
        </div>
      </div>
    </div>
  </footer>
</template>

<script setup>
const year = new Date().getFullYear()
</script>

<style scoped>
.footer { background: var(--clr-slate-dark); color: rgba(255,255,255,0.8); padding-top: var(--space-16); }
.footer-inner { display: grid; grid-template-columns: 2fr 1fr 1fr 1fr; gap: var(--space-12); padding-bottom: var(--space-12); }
.footer-logo { height: 56px; width: 56px; object-fit: contain; border-radius: 50%; margin-bottom: var(--space-4); opacity: 0.9; }
.footer-tagline { font-size: 0.8rem; color: var(--clr-orange-light); font-weight: 600; letter-spacing: 0.05em; margin-bottom: var(--space-3); }
.footer-desc { font-size: 0.875rem; color: rgba(255,255,255,0.5); line-height: 1.7; }
.footer-heading { font-size: 0.75rem; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: rgba(255,255,255,0.4); margin-bottom: var(--space-4); }
.footer-links { display: flex; flex-direction: column; gap: var(--space-3); }
.footer-link { font-size: 0.875rem; color: rgba(255,255,255,0.65); text-decoration: none; transition: color var(--duration-fast); }
.footer-link:hover { color: var(--clr-orange-light); }
.footer-bottom { border-top: 1px solid rgba(255,255,255,0.08); padding: var(--space-5) 0; }
.footer-bottom-inner { display: flex; align-items: center; justify-content: space-between; font-size: 0.8rem; color: rgba(255,255,255,0.35); }
.footer-badges { display: flex; gap: var(--space-2); }

@media (max-width: 1024px) { .footer-inner { grid-template-columns: 1fr 1fr; } }
@media (max-width: 768px) {
  .footer-inner { grid-template-columns: 1fr; gap: var(--space-8); }
  .footer-bottom-inner { flex-direction: column; gap: var(--space-3); text-align: center; }
}
</style>
