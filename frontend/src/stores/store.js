import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../api.js'

export const useKurvStore = defineStore('kurv', () => {

  // ─── DB User (synced from backend after Clerk login) ──────────────────────
  const dbUser = ref(null)  // { id, name, email, phone, is_admin, ... }

  function setDbUser(user) {
    dbUser.value = user
  }

  // ─── Products (fetched from backend) ──────────────────────────────────────
  const products = ref([])
  const productsLoading = ref(false)
  const productsError = ref(null)

  async function fetchProducts() {
    productsLoading.value = true
    productsError.value = null
    try {
      const data = await api.get('/products?per_page=1000')
      products.value = data.products || data
    } catch (err) {
      productsError.value = err.message
      console.error('[Store] fetchProducts failed:', err.message)
    } finally {
      productsLoading.value = false
    }
  }

  function getProductById(id) {
    return products.value.find(p => p.id === Number(id))
  }

  // ─── Cart (local — persisted to sessionStorage) ───────────────────────────
  const _stored = sessionStorage.getItem('kurv_cart')
  const cart = ref(_stored ? JSON.parse(_stored) : [])

  function _saveCart() {
    sessionStorage.setItem('kurv_cart', JSON.stringify(cart.value))
  }

  const cartCount = computed(() => cart.value.reduce((s, i) => s + i.quantity, 0))
  const cartTotal = computed(() => cart.value.reduce((s, i) => s + i.price * i.quantity, 0))
  const cartShippingTotal = computed(() => cart.value.reduce((s, i) => s + (i.shipping_charge || 0) * i.quantity, 0))
  const cartGrandTotal = computed(() => cartTotal.value + cartShippingTotal.value)

  function addToCart(product, options) {
    const key = `${product.id}-${options.size}-${options.color}`
    const existing = cart.value.find(i => i.key === key)
    if (existing) {
      existing.quantity++
    } else {
      cart.value.push({
        key,
        id: product.id,
        name: product.name,
        price: product.price,
        shipping_charge: product.shipping_charge || 0,
        image: product.image || (product.images && product.images[0]?.url) || '',
        size: options.size,
        color: options.color,
        customMessage: options.customMessage || '',
        quantity: 1,
      })
    }
    _saveCart()
  }

  function removeFromCart(key) {
    cart.value = cart.value.filter(i => i.key !== key)
    _saveCart()
  }

  function updateQuantity(key, delta) {
    const item = cart.value.find(i => i.key === key)
    if (item) {
      item.quantity = Math.max(1, item.quantity + delta)
      _saveCart()
    }
  }

  function clearCart() {
    cart.value = []
    sessionStorage.removeItem('kurv_cart')
  }

  // ─── Orders ───────────────────────────────────────────────────────────────
  const orders = ref([])
  const ordersLoading = ref(false)

  async function fetchMyOrders() {
    ordersLoading.value = true
    try {
      orders.value = await api.get('/users/me/orders', true)
    } catch (err) {
      console.error('[Store] fetchMyOrders failed:', err.message)
    } finally {
      ordersLoading.value = false
    }
  }

  /**
   * Place order via backend API.
   * customerInfo: { name, email, phone, address, paymentMethod }
   * Returns { order_ref, order } or throws.
   */
  async function placeOrder(customerInfo, isAuthenticated = false) {
    const payload = {
      customer_name:    customerInfo.name,
      customer_email:   customerInfo.email,
      customer_phone:   customerInfo.phone,
      delivery_address: customerInfo.address,
      payment_method:   (customerInfo.paymentMethod || 'cod').toLowerCase(),
      items: cart.value.map(item => ({
        product_id:     item.id,
        quantity:       item.quantity,
        size:           item.size,
        color:          item.color,
        custom_message: item.customMessage || '',
      })),
    }

    const result = await api.post('/orders', payload, isAuthenticated)
    clearCart()
    // Refresh orders list if user is logged in
    if (isAuthenticated) fetchMyOrders()
    return result
  }

  // ─── Legacy local order status tracking (partner dashboard) ───────────────
  const STATUS_STEPS = ['Received', 'Confirmed', 'Dispatched']

  // ─── User profile (local convenience copy) ────────────────────────────────
  const userProfile = ref({ name: '', email: '', phone: '', address: '' })

  function updateProfile(newProfile) {
    userProfile.value = { ...userProfile.value, ...newProfile }
    if (dbUser.value) {
      dbUser.value.name  = newProfile.name  || dbUser.value.name
      dbUser.value.phone = newProfile.phone || dbUser.value.phone
    }
  }

  // ─── Admin Actions ─────────────────────────────────────────────────────────
  const adminUsers = ref([])
  const adminOrders = ref([])
  const adminProducts = ref([])
  const categories = ref([])

  async function fetchAllUsers() {
    try {
      const data = await api.get('/users?per_page=100', true)
      adminUsers.value = data.users || []
    } catch (err) { console.error('[Store] fetchAllUsers failed:', err) }
  }

  async function fetchAllOrders() {
    try {
      const data = await api.get('/orders?per_page=100', true)
      adminOrders.value = data.orders || []
    } catch (err) { console.error('[Store] fetchAllOrders failed:', err) }
  }

  async function fetchAllProducts() {
    try {
      const data = await api.get('/products?per_page=1000&all=true', true)
      adminProducts.value = data.products || data
    } catch (err) { console.error('[Store] fetchAllProducts failed:', err) }
  }

  async function fetchCategories() {
    try {
      categories.value = await api.get('/categories')
    } catch (err) { console.error('[Store] fetchCategories failed:', err) }
  }

  async function fetchAllCategories() {
    try {
      categories.value = await api.get('/categories?all=true')
    } catch (err) { console.error('[Store] fetchAllCategories failed:', err) }
  }

  async function createCategory(data) {
    const result = await api.post('/categories', data, true)
    await fetchAllCategories()
    return result
  }

  async function updateCategory(id, data) {
    const result = await api.put(`/categories/${id}`, data, true)
    await fetchAllCategories()
    return result
  }

  async function uploadCategoryImage(categoryId, file) {
    const formData = new FormData()
    formData.append('image', file)
    const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001'
    const token = await window.Clerk.session.getToken()
    const res = await fetch(`${BASE}/api/categories/${categoryId}/image`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
      body: formData
    })
    if (!res.ok) throw new Error(await res.text())
    await fetchAllCategories()
    return await res.json()
  }

  async function reorderCategories(orderedIds) {
    await api.put('/categories/reorder', { order: orderedIds }, true)
    await fetchAllCategories()
  }

  async function createProduct(data) {
    const result = await api.post('/products', data, true)
    await fetchAllProducts()
    return result
  }

  async function updateProduct(id, data) {
    const result = await api.put(`/products/${id}`, data, true)
    await fetchAllProducts()
    return result
  }

  async function deleteProduct(id) {
    await api.delete(`/products/${id}`, true)
    await fetchAllProducts()
  }

  async function uploadProductImage(id, file) {
    const formData = new FormData()
    formData.append('image', file)
    const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001'
    const token = await window.Clerk.session.getToken()
    const res = await fetch(`${BASE}/api/products/${id}/images`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
      body: formData
    })
    if (!res.ok) throw new Error(await res.text())
    await fetchAllProducts()
    return await res.json()
  }

  async function deleteProductImage(productId, imgId) {
    const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001'
    const token = await window.Clerk.session.getToken()
    const res = await fetch(`${BASE}/api/products/${productId}/images/${imgId}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${token}` }
    })
    if (!res.ok) throw new Error(await res.text())
    await fetchAllProducts()
  }

  async function setPrimaryProductImage(productId, imgId) {
    const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001'
    const token = await window.Clerk.session.getToken()
    const res = await fetch(`${BASE}/api/products/${productId}/images/${imgId}/primary`, {
      method: 'PUT',
      headers: { 'Authorization': `Bearer ${token}` }
    })
    if (!res.ok) throw new Error(await res.text())
    await fetchAllProducts()
  }

  async function updateOrderStatus(id, status, trackingNumber = null) {
    const payload = { status }
    if (trackingNumber) payload.tracking_number = trackingNumber
    await api.put(`/orders/${id}/status`, payload, true)
    await fetchAllOrders()
  }

  async function updateTrackingNumber(id, trackingNumber) {
    const result = await api.put(`/orders/${id}/tracking`, { tracking_number: trackingNumber }, true)
    await fetchAllOrders()
    return result
  }

  async function resendOrderEmail(id) {
    const result = await api.post(`/orders/${id}/resend-email`, {}, true)
    return result
  }

  async function cancelOrder(id) {
    const result = await api.put(`/orders/${id}/cancel`, {}, true)
    await fetchMyOrders()
    return result
  }

  const adminLogs = ref([])
  async function fetchAdminLogs() {
    try {
      adminLogs.value = await api.get('/orders/admin/logs', true)
    } catch (err) { console.error('[Store] fetchAdminLogs failed:', err) }
  }

  async function toggleUserAdmin(userId) {
    const result = await api.put(`/orders/admin/users/${userId}/toggle-admin`, {}, true)
    await fetchAllUsers()
    return result
  }

  // ─── Hero Settings ─────────────────────────────────────────────────────────
  const heroSettings = ref({
    label: "Est. 2026 — Kya Haal Hai?",
    title_line1: "Art That Wears",
    title_line2: "Your Story",
    description: "Hand-painted sneakers, bespoke canvas art & custom streetwear — each piece crafted from scratch, just for you.",
    button_text: "Explore the Collection",
    button_link: "/shop",
    image_back: "https://images.unsplash.com/photo-1579783902614-a3fb3927b6a5?w=600&auto=format&fit=crop",
    image_front: "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&auto=format&fit=crop",
    badge_text: "100% Hand-painted",
    stats: [
      { value: "200+", label: "Happy Customers" },
      { value: "100%", label: "Hand-painted" },
      { value: "4–6", label: "Days to Create" },
      { value: "5★", label: "Average Rating" }
    ]
  })

  async function fetchHeroSettings() {
    try {
      const data = await api.get('/settings/hero')
      heroSettings.value = data
    } catch (err) {
      console.error('[Store] fetchHeroSettings failed:', err)
    }
  }

  async function updateHeroSettings(payload) {
    const result = await api.put('/settings/hero', payload, true)
    heroSettings.value = result
    return result
  }

  async function uploadSettingImage(file, type) {
    const formData = new FormData()
    formData.append('image', file)
    const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001'
    const token = await window.Clerk.session.getToken()
    const res = await fetch(`${BASE}/api/settings/hero/image?type=${type}`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
      body: formData
    })
    if (!res.ok) throw new Error(await res.text())
    return await res.json()
  }

  // ─── Review Settings ───────────────────────────────────────────────────────
  const reviewSettings = ref({
    text: "We deliver memories, not just products. Every piece is handcrafted with love and care.",
    videos: []
  })

  async function fetchReviewSettings() {
    try {
      const data = await api.get('/settings/review_section')
      reviewSettings.value = data
    } catch (err) {
      console.error('[Store] fetchReviewSettings failed:', err)
    }
  }

  async function updateReviewSettings(payload) {
    const result = await api.put('/settings/review_section', payload, true)
    reviewSettings.value = result
    return result
  }

  async function uploadReviewVideo(file, slot) {
    const formData = new FormData()
    formData.append('video', file)
    const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001'
    const token = await window.Clerk.session.getToken()
    const res = await fetch(`${BASE}/api/settings/review_section/video?slot=${slot}`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
      body: formData
    })
    if (!res.ok) throw new Error(await res.text())
    return await res.json()
  }

  // ─── Featured Section Settings ─────────────────────────────────────────────
  const featuredSettings = ref({
    limit: 4,
    product_ids: []
  })

  async function fetchFeaturedSettings() {
    try {
      const data = await api.get('/settings/featured_section')
      featuredSettings.value = data
    } catch (err) {
      console.error('[Store] fetchFeaturedSettings failed:', err)
    }
  }

  async function updateFeaturedSettings(payload) {
    const result = await api.put('/settings/featured_section', payload, true)
    featuredSettings.value = result
    return result
  }

  async function sendCustomEmail(payload) {
    return await api.post('/settings/email/send-custom', payload, true)
  }

  async function fetchAdminNotificationEmails() {
    return await api.get('/settings/email/admin-notifications', true)
  }

  async function updateAdminNotificationEmails(emails) {
    return await api.put('/settings/email/admin-notifications', { emails }, true)
  }

  return {
    // user
    dbUser, setDbUser,
    // products & categories
    products, productsLoading, productsError, fetchProducts, getProductById,
    categories, fetchCategories, fetchAllCategories,
    // cart
    cart, cartCount, cartTotal, cartShippingTotal, cartGrandTotal,
    addToCart, removeFromCart, updateQuantity, clearCart,
    // orders
    orders, ordersLoading,    fetchMyOrders,
    cancelOrder,
    placeOrder,
    STATUS_STEPS,
    // profile
    userProfile, updateProfile,
    // admin
    adminUsers, adminOrders, adminProducts, adminLogs,
    fetchAllUsers, fetchAllOrders, fetchAllProducts, fetchAdminLogs,
    createCategory, updateCategory, uploadCategoryImage, reorderCategories, createProduct, updateProduct, deleteProduct, uploadProductImage, deleteProductImage, setPrimaryProductImage,
    updateOrderStatus, toggleUserAdmin, updateTrackingNumber, resendOrderEmail,
    // settings
    heroSettings, fetchHeroSettings, updateHeroSettings, uploadSettingImage,
    reviewSettings, fetchReviewSettings, updateReviewSettings, uploadReviewVideo,
    featuredSettings, fetchFeaturedSettings, updateFeaturedSettings,
    // email settings
    sendCustomEmail,
    fetchAdminNotificationEmails,
    updateAdminNotificationEmails
  }
})
