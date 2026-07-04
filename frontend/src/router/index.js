import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import ShopView from '../views/ShopView.vue'
import ProductDetailView from '../views/ProductDetailView.vue'
import CartView from '../views/CartView.vue'
import AdminDashboardView from '../views/AdminDashboardView.vue'
import ProfileView from '../views/ProfileView.vue'
import OrdersView from '../views/OrdersView.vue'

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: () => ({ top: 0, behavior: 'smooth' }),
  routes: [
    { path: '/',          name: 'home',    component: HomeView },
    { path: '/shop',      name: 'shop',    component: ShopView },
    { path: '/product/:id', name: 'product', component: ProductDetailView, props: true },
    { path: '/cart',      name: 'cart',    component: CartView },
    { path: '/profile',   name: 'profile', component: ProfileView },
    { path: '/orders',    name: 'orders',  component: OrdersView },
    { path: '/tracking',  redirect: '/orders' },
    { path: '/admin',     name: 'admin',   component: AdminDashboardView },
  ],
})

export default router
