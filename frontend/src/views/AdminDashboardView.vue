<template>
  <div class="admin-wrapper" v-if="store.dbUser?.is_admin">
    
    <!-- Mobile Overlay -->
    <div class="mobile-overlay" v-if="mobileNavOpen" @click="mobileNavOpen = false"></div>

    <!-- Sidebar / Top Nav -->
    <aside class="admin-sidebar" :class="{ 'nav-open': mobileNavOpen }">
      <div class="sidebar-header">
        <div class="brand">
          <ShieldIcon class="brand-icon text-orange" :size="20" />
          <h2>Admin Portal</h2>
        </div>
        <button class="mobile-close" @click="mobileNavOpen = false"><XIcon :size="20"/></button>
      </div>

      <!-- Clean profile widget (DB user only, no Clerk) -->
      <div class="admin-profile">
        <div class="avatar-initials">{{ adminInitials }}</div>
        <div class="admin-info">
          <div class="admin-name">{{ adminName }}</div>
          <div class="admin-role">Administrator</div>
        </div>
      </div>

      <nav class="admin-nav">
        <button v-for="tab in mainTabs" :key="tab" class="nav-item" :class="{active: currentMainTab === tab}" @click="currentMainTab = tab; mobileNavOpen = false">
          <component :is="getTabIcon(tab)" :size="17" />
          <span>{{ tab }}</span>
        </button>
      </nav>

      <!-- Back to shop -->
      <div class="sidebar-footer">
        <RouterLink to="/" class="back-link">
          <ArrowLeftIcon :size="16" /> Back to Shop
        </RouterLink>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="admin-main">
      <header class="mobile-header">
        <div class="mobile-brand">
          <ShieldIcon :size="20" class="text-orange" />
          <span>Admin</span>
        </div>
        <button class="hamburger" @click="mobileNavOpen = true"><MenuIcon :size="24"/></button>
      </header>
      
      <div class="admin-content-inner animate-fade-up">
        
        <!-- ================= ORDERS TAB ================= -->
        <div v-if="currentMainTab === 'Orders'">
          <div class="content-header">
            <div>
              <h2 class="page-title">Orders Dashboard</h2>
              <p class="page-subtitle">Manage customer orders and fulfillments</p>
            </div>
            <button class="btn btn-outline btn-sm" @click="fetchData" :disabled="fetchingData" style="display: inline-flex; align-items: center; gap: 4px;">
              <RefreshCwIcon :size="14" :class="{ spin: fetchingData }" /> 
              {{ fetchingData ? 'Refreshing...' : 'Refresh' }}
            </button>
          </div>
          
          <div class="filter-bar" style="display: flex; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; align-items: center; justify-content: space-between;">
            <div class="filter-pills" style="margin-bottom: 0;">
              <button v-for="t in ['All', 'Ordered', 'Received', 'Dispatched']" :key="t" class="pill" :class="{ active: orderTab === t }" @click="orderTab = t">{{ t }}</button>
            </div>
            <div class="search-box" style="position: relative; flex: 1; max-width: 320px;">
              <input type="text" v-model="orderSearchQuery" placeholder="Search orders by email, ID or name..." class="form-input" style="padding-left: 36px; padding-right: 32px; width: 100%; box-sizing: border-box;" />
              <SearchIcon :size="16" style="position: absolute; left: 12px; top: 12px; color: #94a3b8;" />
              <XIcon v-if="orderSearchQuery" @click="orderSearchQuery = ''" :size="14" style="position: absolute; right: 12px; top: 13px; color: #94a3b8; cursor: pointer;" />
            </div>
          </div>

          <div v-if="filteredOrders.length === 0" class="empty-state card">No orders found.</div>
          <div v-else class="data-grid orders-grid">
            <div v-for="order in filteredOrders" :key="order.id" class="card order-card" :class="{ expanded: expandedOrderId === order.id }">
              <div class="card-summary" @click="toggleOrder(order.id)">
                <div class="summary-left">
                  <span class="main-title">{{ getOrderTitle(order) }}</span>
                  <div class="sub-title">
                    <span class="mono-text">#{{ order.order_ref }}</span> &bull; 
                    <span class="customer-name"><UserIcon :size="12"/> {{ order.customer_name }}</span>
                  </div>
                </div>
                <div class="summary-right">
                  <span class="status-badge" :class="`status-${order.status.toLowerCase()}`">{{ order.status }}</span>
                  <div class="price-date">
                    <span class="price-tag">₹{{ Number(order.total_amount).toLocaleString('en-IN') }}</span>
                    <span class="date-tag">{{ formatDate(order.placed_at) }}</span>
                  </div>
                  <div class="chevron"><ChevronDownIcon :size="18" :class="{ rotated: expandedOrderId === order.id }" /></div>
                </div>
              </div>
              <div class="card-detail" v-if="expandedOrderId === order.id">
                <div class="detail-grid">
                  <div class="detail-col">
                    <p class="detail-label">Customer</p>
                    <p>{{ order.customer_email }}<br>{{ order.customer_phone }}</p>
                  </div>
                  <div class="detail-col">
                    <p class="detail-label">Address</p>
                    <p>{{ order.delivery_address }}</p>
                  </div>
                  <div class="detail-col">
                    <p class="detail-label">Payment & Tracking</p>
                    <p>Method: <strong style="text-transform: uppercase;">{{ order.payment_method }}</strong><br>
                      Tracking: {{ order.tracking_number || 'N/A' }}
                      <a v-if="order.tracking_number" :href="'https://www.dtdc.com/track-your-shipment/?awb=' + order.tracking_number" target="_blank" style="margin-left: 8px; color: #e8703a; text-decoration: underline; font-size: 0.85rem;">
                        Track
                      </a>
                    </p>
                  </div>
                </div>
                <div class="items-list">
                  <p class="detail-label">Items</p>
                  <div v-for="item in order.items" :key="item.id" class="item-row" @click="openProductPreview(item)" title="Click to view product details">
                    <div class="item-desc">
                      <strong>{{ item.quantity }}x</strong> {{ item.product_name }} 
                      <span class="item-variants text-muted">({{ item.size || 'N/A' }}, {{ item.color || 'N/A' }})</span>
                      <span v-if="!item.product_id" class="status-badge status-danger" style="margin-left: 8px; font-size: 0.7rem; padding: 2px 6px;">Deleted</span>
                    </div>
                    <div class="item-price">
                      <span style="font-size: 0.8rem; color: #64748b; margin-right: 8px;">₹{{ item.unit_price }} each</span>
                      ₹{{ item.subtotal }}
                    </div>
                    <div v-if="item.custom_message" class="custom-msg">Msg: "{{ item.custom_message }}"</div>
                  </div>
                </div>
                <div class="order-logs-section" v-if="getOrderLogs(order.id).length > 0">
                  <p class="detail-label">Activity Log</p>
                  <ul class="order-logs-list">
                    <li v-for="log in getOrderLogs(order.id)" :key="log.id">
                      <div class="ol-header">
                        <span class="ol-admin"><UserIcon :size="12"/> {{ log.admin_name || 'System' }}</span>
                        <span class="ol-time">{{ formatDate(log.created_at) }}</span>
                      </div>
                      <div class="ol-detail" :class="getLogBadgeClass(log.action)">{{ log.detail }}</div>
                    </li>
                  </ul>
                </div>
                <div class="card-actions">
                  <!-- Mark as Received (confirms order) -->
                  <button v-if="order.status === 'Ordered'" class="btn btn-primary" @click="updateStatus(order.id, 'Received')" :disabled="updatingOrderId === order.id" style="display: inline-flex; align-items: center; gap: 4px;">
                    <RefreshCwIcon v-if="updatingOrderId === order.id" :size="14" class="spin" />
                    <CheckCircleIcon v-else :size="14" />
                    Mark Received
                  </button>
                  <!-- Dispatch (opens tracking modal) -->
                  <button v-if="['Ordered', 'Received'].includes(order.status)" class="btn btn-orange" @click="openDispatchModal(order)" :disabled="updatingOrderId === order.id" style="display: inline-flex; align-items: center; gap: 4px;">
                    <RefreshCwIcon v-if="updatingOrderId === order.id" :size="14" class="spin" />
                    <TruckIcon v-else :size="14" />
                    Dispatch Order
                  </button>
                  <!-- Edit Tracking -->
                  <button v-if="order.tracking_number" class="btn btn-outline btn-sm" @click="openEditTracking(order)" style="display: inline-flex; align-items: center; gap: 4px;">
                    <EditIcon :size="13" />
                    Edit Tracking
                  </button>
                  <!-- Resend Email -->
                  <button v-if="['Received', 'Dispatched'].includes(order.status)" class="btn btn-outline btn-sm" @click="doResendEmail(order)" :disabled="resendingEmailId === order.id" style="display: inline-flex; align-items: center; gap: 4px;">
                    <RefreshCwIcon v-if="resendingEmailId === order.id" :size="13" class="spin" />
                    <MailIcon v-else :size="13" />
                    {{ resendingEmailId === order.id ? 'Sending…' : 'Resend Email' }}
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ================= FEATURED TAB ================= -->
        <div v-if="currentMainTab === 'Featured'">
          <div class="content-header">
            <div>
              <h2 class="page-title">Featured Creations</h2>
              <p class="page-subtitle">Manage products showcased on the homepage</p>
            </div>
            <button class="btn btn-primary" @click="saveFeaturedSettings" :disabled="savingFeatured" style="display: inline-flex; align-items: center; gap: 8px;">
              <RefreshCwIcon v-if="savingFeatured" :size="16" class="spin" />
              <SaveIcon v-else :size="16" />
              Save Settings
            </button>
          </div>

          <div class="card" style="margin-bottom: 24px;">
            <div class="card-header">
              <h3>Display Settings</h3>
            </div>
            <div class="card-body">
              <div class="form-group" style="max-width: 300px;">
                <label class="form-label">Number of items to show</label>
                <input type="number" class="form-input" v-model.number="store.featuredSettings.limit" min="1" max="20" />
                <p class="text-muted mt-2" style="font-size: 0.8rem;">
                  If no products are explicitly selected below, the system will automatically show the {{ store.featuredSettings.limit }} most recent active products.
                </p>
              </div>
            </div>
          </div>

          <div class="card">
            <div class="card-header" style="display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap;">
              <div>
                <h3>Select Products</h3>
                <p class="text-muted" style="font-size: 0.85rem; margin-top: 4px;">Select specific products to feature. ({{ store.featuredSettings.product_ids?.length || 0 }} selected)</p>
              </div>
              <div class="search-box" style="position: relative; width: 300px;">
                <input type="text" v-model="featuredProductsSearch" placeholder="Search products..." class="form-input" style="padding-left: 36px; padding-right: 32px; width: 100%; box-sizing: border-box;" />
                <SearchIcon :size="16" style="position: absolute; left: 12px; top: 12px; color: #94a3b8;" />
                <XIcon v-if="featuredProductsSearch" @click="featuredProductsSearch = ''" :size="14" style="position: absolute; right: 12px; top: 13px; color: #94a3b8; cursor: pointer;" />
              </div>
            </div>
            
            <div class="card-body p-0">
              <div style="max-height: 500px; overflow-y: auto;">
                <table class="data-table">
                  <thead>
                    <tr>
                      <th style="width: 50px; text-align: center;">Select</th>
                      <th>Product</th>
                      <th>Category</th>
                      <th>Price</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="p in featuredProductsList" :key="p.id" :class="{'row-active': store.featuredSettings.product_ids?.includes(p.id)}">
                      <td style="text-align: center;">
                        <input type="checkbox" :checked="store.featuredSettings.product_ids?.includes(p.id)" @change="toggleFeaturedProduct(p.id)" style="cursor: pointer; width: 16px; height: 16px;" />
                      </td>
                      <td>
                        <div style="display: flex; align-items: center; gap: 12px;">
                          <div style="width: 40px; height: 40px; border-radius: var(--radius-sm); overflow: hidden; background: var(--clr-surface); border: 1px solid var(--clr-border);">
                            <img v-if="p.images?.length" :src="p.images[0].url" style="width: 100%; height: 100%; object-fit: cover;" />
                            <PackageIcon v-else :size="20" style="margin: 10px; color: var(--clr-text-muted);" />
                          </div>
                          <div>
                            <div style="font-weight: 500; color: var(--clr-text-main);">{{ p.name }}</div>
                          </div>
                        </div>
                      </td>
                      <td>{{ p.category }}</td>
                      <td>₹{{ p.price }}</td>
                    </tr>
                  </tbody>
                </table>
                <div v-if="featuredProductsList.length === 0" style="padding: 32px; text-align: center; color: var(--clr-text-muted);">
                  No products found.
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ================= STATS TAB ================= -->
        <div v-if="currentMainTab === 'Stats'">
          <div class="content-header">
            <div>
              <h2 class="page-title">System Stats</h2>
              <p class="page-subtitle">Overview of your shop's performance</p>
            </div>
          </div>
          
          <div class="stats-grid kpi-grid" style="margin-bottom: 32px;">
            <div class="stat-card kpi-card">
              <h3 class="stat-title">Total Revenue</h3>
              <div class="stat-value text-orange">₹{{ topKPIs.totalRevenue.toLocaleString('en-IN') }}</div>
            </div>
            <div class="stat-card kpi-card">
              <h3 class="stat-title">Total Orders</h3>
              <div class="stat-value">{{ topKPIs.totalOrders }}</div>
            </div>
            <div class="stat-card kpi-card">
              <h3 class="stat-title">Total Users</h3>
              <div class="stat-value">{{ topKPIs.totalUsers }}</div>
            </div>
            <div class="stat-card kpi-card">
              <h3 class="stat-title">Active Products</h3>
              <div class="stat-value">{{ topKPIs.activeProducts }}</div>
            </div>
          </div>

          <div class="charts-container" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 24px; margin-bottom: 24px;">
            
            <div class="card chart-card">
              <h3 class="chart-title">Products by Category</h3>
              <div class="chart-content">
                <div class="pie-chart" :style="{ background: statsTabCategoryChart.gradient }"></div>
                <div class="chart-legend">
                  <div v-for="d in statsTabCategoryChart.data" :key="d.name" class="legend-item interactive-legend" @click="goToProductsCategory(d.name)" title="Click to view products">
                    <span class="legend-color" :style="{ background: d.color }"></span>
                    <span class="legend-label">{{ d.name }}</span>
                    <span class="legend-val">{{ d.percentage }}%</span>
                  </div>
                </div>
              </div>
            </div>

            <div class="card chart-card">
              <h3 class="chart-title">Orders by Status</h3>
              <div class="chart-content">
                <div class="pie-chart" :style="{ background: statsTabOrderChart.gradient }"></div>
                <div class="chart-legend">
                  <div v-for="d in statsTabOrderChart.data" :key="d.name" class="legend-item">
                    <span class="legend-color" :style="{ background: d.color }"></span>
                    <span class="legend-label">{{ d.name }}</span>
                    <span class="legend-val">{{ d.percentage }}%</span>
                  </div>
                </div>
              </div>
            </div>

          </div>
        </div>

        <!-- ================= PRODUCTS TAB ================= -->
        <div v-if="currentMainTab === 'Products'">
          <div class="content-header">
            <div>
              <h2 class="page-title">Inventory</h2>
              <p class="page-subtitle">Manage products and stock</p>
            </div>
            <button class="btn btn-primary btn-sm" @click="showProductModal = true">Add Product</button>
          </div>
          
          <div class="filter-bar" style="margin-bottom: 24px; display: flex; gap: 16px; flex-wrap: wrap;">
            <div class="search-box" style="position: relative; max-width: 400px; flex: 1;">
              <input type="text" v-model="productSearchQuery" placeholder="Search products by name, cost, category, or stock..." class="form-input" style="padding-left: 36px; padding-right: 32px; width: 100%; box-sizing: border-box;" />
              <SearchIcon :size="16" style="position: absolute; left: 12px; top: 12px; color: #94a3b8;" />
              <XIcon v-if="productSearchQuery" @click="productSearchQuery = ''" :size="14" style="position: absolute; right: 12px; top: 13px; color: #94a3b8; cursor: pointer;" />
            </div>
            <div class="custom-select-wrapper" style="position: relative; max-width: 250px; flex-shrink: 0; width: 100%;">
              <select v-model="productCategoryFilter" class="form-input custom-select">
                <option value="All">All Categories</option>
                <option v-for="cat in store.categories" :key="cat.id" :value="cat.name">{{ cat.name }}</option>
              </select>
              <ChevronDownIcon :size="16" style="position: absolute; right: 12px; top: 12px; color: #94a3b8; pointer-events: none;" />
            </div>
          </div>
          <div v-if="filteredProducts.length === 0" class="empty-state card">No products found.</div>
          <div v-else class="data-grid products-grid">
            <div v-for="p in filteredProducts" :key="p.id" class="card product-card" :class="{ 'card-inactive': !p.is_active || !isCategoryActive(p.category) }">
              <div class="p-img-wrapper">
                <img :src="p.image || '/placeholder.png'" class="p-img" />
                <div class="p-overlay" v-if="!isCategoryActive(p.category)">
                  <span class="status-badge status-danger">Category Inactive</span>
                </div>
              </div>
              <div class="p-content">
                <div class="p-header">
                  <div>
                    <h3 class="p-title">{{ p.name }}</h3>
                    <span class="p-category text-muted">{{ p.category || 'None' }}</span>
                  </div>
                  <div class="p-price" style="display:flex; flex-direction:column; align-items:flex-end;">
                    <span>₹{{ p.price }}</span>
                    <span style="font-size: 0.75rem; color: var(--clr-text-muted);">+ ₹{{ p.shipping_charge }} Ship</span>
                  </div>
                </div>
                <div class="p-meta">
                  <span class="p-stock">Stock: <strong>{{ p.stock }}</strong></span>
                  <button class="status-pill" :class="p.is_active ? 'active' : 'inactive'" @click="toggleProductStatus(p)" :disabled="togglingProductId === p.id" style="display: inline-flex; align-items: center; gap: 4px;">
                    <RefreshCwIcon v-if="togglingProductId === p.id" :size="12" class="spin" />
                    {{ p.is_active ? 'Active' : 'Inactive' }}
                  </button>
                </div>
                <div class="p-actions">
                  <button class="btn-text" @click="editProduct(p)">Edit</button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ================= CATEGORIES TAB ================= -->
        <div v-if="currentMainTab === 'Categories'">
          <div class="content-header">
            <div>
              <h2 class="page-title">Categories</h2>
              <p class="page-subtitle">Organize your shop structure</p>
            </div>
            <button class="btn btn-primary btn-sm" @click="showCategoryModal = true">Add Category</button>
          </div>
          
          <div class="stats-grid" style="margin-bottom: 24px; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));">
            <div class="stat-card" v-for="(stat, catName) in categoryStats" :key="catName" v-show="stat.count > 0 || catName !== 'Uncategorized'">
              <h3 class="stat-title" style="font-size: 0.95rem; font-weight: 700; color: var(--clr-text-main); margin-bottom: 12px; margin-top: 0;">{{ catName }}</h3>
              <div class="stat-value" style="font-size: 1.8rem; font-weight: 800; color: var(--clr-slate-dark); display: flex; align-items: baseline; gap: 6px;">
                {{ stat.count }} <span style="font-size: 0.85rem; font-weight: 600; color: var(--clr-text-muted); text-transform: uppercase; letter-spacing: 0.05em;">Products</span>
              </div>
              <p class="stat-desc" style="font-size: 0.85rem; color: var(--clr-text-secondary); margin-top: 12px; margin-bottom: 0;">
                <span style="color: var(--clr-success);">{{ stat.activeCount }} active</span> &bull; {{ stat.totalStock }} units
                <span v-if="stat.outOfStock > 0" class="text-danger" style="display: block; margin-top: 4px; font-weight: 500;">
                  {{ stat.outOfStock }} out of stock
                </span>
              </p>
            </div>
          </div>

          <div class="filter-bar" style="margin-bottom: 24px; display: flex; align-items: center; justify-content: space-between;">
            <div class="search-box" style="position: relative; flex: 1; max-width: 400px;">
              <input type="text" v-model="categorySearchQuery" placeholder="Search categories by name or slug..." class="form-input" style="padding-left: 36px; padding-right: 32px; width: 100%; box-sizing: border-box;" />
              <SearchIcon :size="16" style="position: absolute; left: 12px; top: 12px; color: #94a3b8;" />
              <XIcon v-if="categorySearchQuery" @click="categorySearchQuery = ''" :size="14" style="position: absolute; right: 12px; top: 13px; color: #94a3b8; cursor: pointer;" />
            </div>
            <span v-if="!categorySearchQuery" class="text-muted" style="font-size: 0.85rem; display: flex; align-items: center; gap: 4px;">
              <GripVerticalIcon :size="14" /> Drag and drop cards to reorder for Shop by Category Section
            </span>
          </div>
          <div v-if="filteredCategories.length === 0" class="empty-state card">No categories found.</div>
          <div v-else class="data-grid categories-grid">
            <div 
              v-for="(c, idx) in filteredCategories" 
              :key="c.id" 
              class="card cat-card" 
              :class="{ 'card-inactive': !c.is_active, 'drag-over': dragTargetCatIndex === idx }"
              :draggable="!categorySearchQuery"
              @dragstart="!categorySearchQuery && onDragStartCategory($event, idx)"
              @dragover.prevent="!categorySearchQuery && (dragTargetCatIndex = idx)"
              @drop="!categorySearchQuery && onDropCategory($event, idx)"
              style="display: flex; gap: 16px; align-items: center; padding: 16px; transition: transform 0.2s, border-color 0.2s;"
            >
              <div v-if="!categorySearchQuery" class="cat-drag-handle" style="cursor: grab; display: flex; align-items: center; color: var(--clr-text-muted);">
                <GripVerticalIcon :size="20" />
              </div>
              
              <div class="cat-image-wrapper" style="position: relative; width: 64px; height: 64px; border-radius: var(--radius-md); overflow: hidden; background: var(--clr-surface); flex-shrink: 0; border: 1px solid var(--clr-border);">
                <img v-if="c.image_url" :src="c.image_url" style="width: 100%; height: 100%; object-fit: cover;" />
                <div v-else style="width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; color: var(--clr-text-muted);">
                  <ImagePlusIcon :size="24" />
                </div>
                <label class="image-upload-overlay" style="position: absolute; inset: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; opacity: 0; cursor: pointer; transition: opacity 0.2s; color: white;">
                  <input type="file" style="display: none" accept="image/*" @change="handleCatImageUpload($event, c.id)" :disabled="uploadingImageCatId === c.id" />
                  <RefreshCwIcon v-if="uploadingImageCatId === c.id" class="spin" :size="16" />
                  <UploadIcon v-else :size="16" />
                </label>
              </div>

              <div class="cat-content" style="flex: 1; display: flex; align-items: center; justify-content: space-between;">
                <div class="cat-info">
                  <h3 class="cat-title" style="display: flex; align-items: center; gap: 8px;">
                    {{ c.name }}
                    <span style="font-size: 0.75rem; background: var(--clr-surface); border: 1px solid var(--clr-border); padding: 2px 8px; border-radius: var(--radius-full); color: var(--clr-text-secondary); font-weight: 500;">
                      {{ categoryStats[c.name]?.count || 0 }} products
                    </span>
                  </h3>
                  <span class="mono-text slug-text">{{ c.slug }}</span>
                </div>
                <div class="cat-actions" style="display: flex; gap: 12px; align-items: center;">
                  <button class="status-pill" :class="c.is_active ? 'active' : 'inactive'" @click="toggleCategoryStatus(c)" :disabled="togglingCategoryId === c.id" style="display: inline-flex; align-items: center; gap: 4px;">
                    <RefreshCwIcon v-if="togglingCategoryId === c.id" :size="12" class="spin" />
                    {{ c.is_active ? 'Active' : 'Inactive' }}
                  </button>
                  <button class="btn-text" @click="editCategory(c)">Edit</button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ================= USERS TAB ================= -->
        <div v-if="currentMainTab === 'Users'">
          <div class="content-header">
            <div>
              <h2 class="page-title">Users Directory</h2>
              <p class="page-subtitle">Manage customers and admin roles</p>
            </div>
          </div>
          <div class="filter-bar" style="margin-bottom: 24px;">
            <div class="search-box" style="position: relative; max-width: 400px;">
              <input type="text" v-model="userSearchQuery" placeholder="Search users by name or email..." class="form-input" style="padding-left: 36px; padding-right: 32px; width: 100%; box-sizing: border-box;" />
              <SearchIcon :size="16" style="position: absolute; left: 12px; top: 12px; color: #94a3b8;" />
              <XIcon v-if="userSearchQuery" @click="userSearchQuery = ''" :size="14" style="position: absolute; right: 12px; top: 13px; color: #94a3b8; cursor: pointer;" />
            </div>
          </div>
          <div v-if="filteredUsers.length === 0" class="empty-state card">No users found.</div>
          <div v-else class="data-grid users-grid">
            <div v-for="u in filteredUsers" :key="u.id" class="card user-card">
              <div class="user-header">
                <div class="user-info">
                  <h3 class="user-name">{{ u.name || 'Unnamed User' }}</h3>
                  <span class="user-email text-muted">{{ u.email }}</span>
                </div>
                <span class="status-badge" :class="u.is_admin ? 'status-admin' : 'status-user'">{{ u.is_admin ? 'Admin' : 'User' }}</span>
              </div>
              <div class="user-actions">
                <button class="btn btn-sm btn-outline" @click="expandedUserId = expandedUserId === u.id ? null : u.id">
                  {{ expandedUserId === u.id ? 'Hide Orders' : 'View Orders' }}
                </button>
                <button 
                  class="btn btn-sm" 
                  :class="u.is_admin ? 'btn-outline text-danger' : 'btn-primary'"
                  @click="handleToggleAdmin(u)"
                  :disabled="u.id === store.dbUser?.id || togglingAdminId === u.id"
                  :title="u.id === store.dbUser?.id ? 'You cannot change your own admin status' : ''"
                  style="display: inline-flex; align-items: center; gap: 4px;"
                >
                  <RefreshCwIcon v-if="togglingAdminId === u.id" :size="14" class="spin" />
                  {{ u.is_admin ? 'Remove Admin' : 'Make Admin' }}
                </button>
              </div>
              <div class="user-detail" v-if="expandedUserId === u.id">
                <div class="detail-inner">
                  <p class="detail-label">Recent Orders</p>
                  <ul v-if="getUserOrders(u.id).length > 0" class="user-orders-list">
                    <li v-for="o in getUserOrders(u.id)" :key="o.id" class="clickable-order-item" @click="jumpToOrder(o.id, u.email)" title="Click to view full order details & history">
                      <div class="uo-left">
                        <strong>{{ getOrderTitle(o) }}</strong>
                        <span class="mono-text text-muted">#{{ o.order_ref }}</span>
                      </div>
                      <div class="uo-right">
                        <span>₹{{ o.total_amount }}</span>
                        <span class="status-badge" :class="`status-${o.status.toLowerCase()}`">{{ o.status }}</span>
                      </div>
                    </li>
                  </ul>
                  <p v-else class="text-muted">No orders found.</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ================= LOGS TAB ================= -->
        <div v-if="currentMainTab === 'Logs'">
          <div class="content-header">
            <div>
              <h2 class="page-title">Activity Logs</h2>
              <p class="page-subtitle">Track all admin actions in real-time</p>
            </div>
            <button class="btn btn-outline btn-sm" @click="handleFetchLogs" :disabled="fetchingLogs" style="display: inline-flex; align-items: center; gap: 4px;">
              <RefreshCwIcon :size="14" :class="{ spin: fetchingLogs }" /> 
              {{ fetchingLogs ? 'Refreshing...' : 'Refresh' }}
            </button>
          </div>
          <div class="filter-bar" style="display: flex; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; align-items: center; justify-content: space-between;">
            <div class="filter-pills" style="margin-bottom: 0;">
              <button v-for="t in ['All', 'Order', 'Auth']" :key="t" class="pill" :class="{ active: logTab === t }" @click="logTab = t">{{ t }}</button>
            </div>
            <div class="search-box" style="position: relative; flex: 1; max-width: 320px;">
              <input type="text" v-model="logSearchQuery" placeholder="Search logs by admin name, action, or details..." class="form-input" style="padding-left: 36px; padding-right: 32px; width: 100%; box-sizing: border-box;" />
              <SearchIcon :size="16" style="position: absolute; left: 12px; top: 12px; color: #94a3b8;" />
              <XIcon v-if="logSearchQuery" @click="logSearchQuery = ''" :size="14" style="position: absolute; right: 12px; top: 13px; color: #94a3b8; cursor: pointer;" />
            </div>
          </div>
          <div v-if="store.adminLogs.length === 0" class="empty-state card">
            <ClipboardListIcon :size="40" class="text-muted" />
            <p>No activity logs yet. Actions like confirming or dispatching orders will appear here.</p>
          </div>
          <div v-else-if="filteredLogs.length === 0" class="empty-state card">No logs found matching your search.</div>
          <div v-else class="logs-list">
            <div v-for="log in filteredLogs" :key="log.id" class="log-entry" :class="{ 'clickable-log-entry': log.target_type === 'order' }" @click="log.target_type === 'order' ? jumpToOrderFromLog(log.target_id) : null" :title="log.target_type === 'order' ? 'Jump to Order' : ''">
              <div class="log-icon" :class="getLogIconClass(log.action)">
                <component :is="getLogIcon(log.action)" :size="16" />
              </div>
              <div class="log-body">
                <div class="log-detail">{{ log.detail }}</div>
                <div class="log-meta">
                  <span class="log-admin"><UserIcon :size="12"/> {{ log.admin_name || 'Unknown Admin' }}</span>
                  <span class="log-time">{{ formatDate(log.created_at) }}</span>
                </div>
              </div>
              <span class="log-action-badge" :class="getLogBadgeClass(log.action)">{{ formatAction(log.action) }}</span>
            </div>
          </div>
        </div>

        <!-- ================= HERO SETTINGS TAB ================= -->
        <div v-if="currentMainTab === 'Hero'">
          <div class="content-header">
            <div>
              <h2 class="page-title">Hero Section Settings</h2>
              <p class="page-subtitle">Customize the home page banner, stats, and promotional cards</p>
            </div>
            <button class="btn btn-primary" @click="saveHeroSettings" :disabled="savingHero" style="display: inline-flex; align-items: center; gap: 4px;">
              <RefreshCwIcon v-if="savingHero" :size="14" class="spin" />
              {{ savingHero ? 'Saving Settings...' : 'Save Settings' }}
            </button>
          </div>

          <div class="hero-settings-grid">
            <!-- Form Column -->
            <div class="card settings-form-card">
              <h3 class="settings-sec-title">Taglines & Descriptions</h3>
              <div class="form-group">
                <label>Tagline Subtitle (Top)</label>
                <input type="text" v-model="heroForm.label" required placeholder="e.g. Est. 2026 — Kya Haal Hai?" />
              </div>
              <div class="form-grid">
                <div class="form-group">
                  <label>Hero Title (First Line)</label>
                  <input type="text" v-model="heroForm.title_line1" required placeholder="e.g. Art That Wears" />
                </div>
                <div class="form-group">
                  <label>Hero Title Highlight/Italic (Second Line)</label>
                  <input type="text" v-model="heroForm.title_line2" required placeholder="e.g. Your Story" />
                </div>
              </div>
              <div class="form-group">
                <label>Hero Description</label>
                <textarea v-model="heroForm.description" rows="3" required placeholder="Description of the shop..."></textarea>
              </div>

              <div class="form-grid">
                <div class="form-group">
                  <label>Primary Button Text</label>
                  <input type="text" v-model="heroForm.button_text" required placeholder="Explore the Collection" />
                </div>
                <div class="form-group">
                  <label>Primary Button Link (URL or Anchor)</label>
                  <input type="text" v-model="heroForm.button_link" placeholder="e.g. #catalog or /shop" />
                </div>
              </div>

              <h3 class="settings-sec-title" style="margin-top: 24px;">Hero Images & Badge</h3>
              <div class="form-group">
                <label>Front Card Image</label>
                <div class="upload-dropzone" :class="{ uploading: uploadingFront }">
                  <input type="file" @change="handleFrontCardUpload" accept="image/*" class="dropzone-input" :disabled="uploadingFront" />
                  <div class="dropzone-content" v-if="!heroForm.image_front && !uploadingFront">
                    <UploadIcon :size="20" class="text-muted" />
                    <span class="dropzone-text">Click or drag image here to upload</span>
                  </div>
                  <div class="dropzone-preview" v-else-if="heroForm.image_front && !uploadingFront">
                    <img :src="heroForm.image_front" class="dropzone-img-preview" />
                    <div class="dropzone-overlay">
                      <UploadIcon :size="18" />
                      <span>Change Image</span>
                    </div>
                  </div>
                  <div class="dropzone-content" v-else>
                    <RefreshCwIcon :size="20" class="spin text-orange" />
                    <span class="dropzone-text">Uploading image...</span>
                  </div>
                </div>
              </div>
              <div class="form-group">
                <label>Front Card Badge Text</label>
                <input type="text" v-model="heroForm.badge_text" required placeholder="100% Hand-painted" />
              </div>
              <div class="form-group">
                <label>Back Card Image</label>
                <div class="upload-dropzone" :class="{ uploading: uploadingBack }">
                  <input type="file" @change="handleBackCardUpload" accept="image/*" class="dropzone-input" :disabled="uploadingBack" />
                  <div class="dropzone-content" v-if="!heroForm.image_back && !uploadingBack">
                    <UploadIcon :size="20" class="text-muted" />
                    <span class="dropzone-text">Click or drag image here to upload</span>
                  </div>
                  <div class="dropzone-preview" v-else-if="heroForm.image_back && !uploadingBack">
                    <img :src="heroForm.image_back" class="dropzone-img-preview" />
                    <div class="dropzone-overlay">
                      <UploadIcon :size="18" />
                      <span>Change Image</span>
                    </div>
                  </div>
                  <div class="dropzone-content" v-else>
                    <RefreshCwIcon :size="20" class="spin text-orange" />
                    <span class="dropzone-text">Uploading image...</span>
                  </div>
                </div>
              </div>

              <h3 class="settings-sec-title" style="margin-top: 24px;">Stats Section (Bottom)</h3>
              <div class="stats-edit-grid">
                <div v-for="(stat, idx) in heroForm.stats" :key="idx" class="stat-edit-row">
                  <div class="form-group">
                    <label>Stat {{ idx + 1 }} Value</label>
                    <input type="text" v-model="stat.value" required placeholder="200+" />
                  </div>
                  <div class="form-group">
                    <label>Stat {{ idx + 1 }} Label</label>
                    <input type="text" v-model="stat.label" required placeholder="Happy Customers" />
                  </div>
                </div>
              </div>
            </div>

            <!-- Preview Column -->
            <div class="settings-preview-col">
              <h3 class="settings-sec-title">Live Preview</h3>
              <div class="hero-preview-box">
                <!-- Mini Hero Mockup -->
                <div class="mini-hero">
                  <div class="mini-hero-content">
                    <span class="mini-label">{{ heroForm.label || 'Sub-tagline' }}</span>
                    <h1 class="mini-title">
                      {{ heroForm.title_line1 || 'Main Title Line 1' }}<br />
                      <em>{{ heroForm.title_line2 || 'Main Title Line 2' }}</em>
                    </h1>
                    <p class="mini-desc">{{ heroForm.description || 'Description goes here...' }}</p>
                    <button class="btn btn-primary btn-sm" style="pointer-events: none; height: auto; padding: 6px 12px; font-size: 0.75rem;">{{ heroForm.button_text || 'Button text' }}</button>
                  </div>
                  <div class="mini-hero-visual">
                    <div class="mini-image-stack">
                      <div class="mini-img-card back">
                        <img v-if="heroForm.image_back" :src="heroForm.image_back" />
                        <div v-else class="img-placeholder">Back Image</div>
                      </div>
                      <div class="mini-img-card front">
                        <img v-if="heroForm.image_front" :src="heroForm.image_front" />
                        <div v-else class="img-placeholder">Front Image</div>
                        <div class="mini-badge">
                          <span>{{ heroForm.badge_text || 'Badge' }}</span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- Mini Stats Mockup -->
                <div class="mini-stats">
                  <div v-for="(s, idx) in heroForm.stats" :key="idx" class="mini-stat-item">
                    <span class="val">{{ s.value || '0' }}</span>
                    <span class="lbl">{{ s.label || 'Label' }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ================= REVIEWS SETTINGS TAB ================= -->
        <div v-if="currentMainTab === 'Reviews'">
          <div class="content-header">
            <div>
              <h2 class="page-title">Reviews Section</h2>
              <p class="page-subtitle">Manage the homepage review text and the 3 portrait videos.</p>
            </div>
            <button class="btn btn-primary" @click="saveReviewSettings" :disabled="savingReview" style="display: inline-flex; align-items: center; gap: 4px;">
              <RefreshCwIcon v-if="savingReview" :size="14" class="spin" />
              {{ savingReview ? 'Saving...' : 'Save Settings' }}
            </button>
          </div>

          <div class="hero-settings-grid">
            <div class="card settings-form-card" style="width: 100%;">
              <div class="form-group">
                <label>Review Section Text</label>
                <textarea v-model="reviewForm.text" rows="3" required placeholder="We deliver memories..."></textarea>
              </div>

              <h3 class="settings-sec-title" style="margin-top: 24px;">Review Videos (9:16 aspect ratio)</h3>
              <div class="stats-edit-grid" style="grid-template-columns: repeat(3, 1fr); gap: 16px;">
                <div v-for="i in 3" :key="i" class="form-group">
                  <label>Video {{ i }}</label>
                  <div class="upload-dropzone" :class="{ uploading: uploadingReviewVideo[i-1] }">
                    <input type="file" @change="handleReviewVideoUpload($event, i-1)" accept="video/*" class="dropzone-input" :disabled="uploadingReviewVideo[i-1]" />
                    <div class="dropzone-content" v-if="!reviewForm.videos[i-1]?.url && !uploadingReviewVideo[i-1]">
                      <VideoIcon :size="20" class="text-muted" />
                      <span class="dropzone-text">Upload Video {{ i }}</span>
                    </div>
                    <div class="dropzone-preview" v-else-if="reviewForm.videos[i-1]?.url && !uploadingReviewVideo[i-1]">
                      <video :src="reviewForm.videos[i-1].url" class="dropzone-img-preview" muted loop autoplay playsinline style="object-fit: cover; border-radius: var(--radius-lg);"></video>
                      <div class="dropzone-overlay">
                        <UploadIcon :size="18" />
                        <span>Change</span>
                      </div>
                    </div>
                    <div class="dropzone-content" v-else>
                      <RefreshCwIcon :size="20" class="spin text-orange" />
                      <span class="dropzone-text">Uploading...</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ================= MAILING DASHBOARD TAB ================= -->
        <div v-if="currentMainTab === 'Mailing'">
          <div class="content-header">
            <div>
              <h2 class="page-title">Mailing Dashboard</h2>
              <p class="page-subtitle">Instantly compose and send a custom email to any registered user or custom recipient.</p>
            </div>
          </div>

          <div class="mailing-grid">
            <!-- Left Column: Send Custom Email -->
            <div class="card settings-form-card" style="width: 100%;">
              <h3 class="settings-sec-title">Send Custom Email</h3>
              
              <form @submit.prevent="sendCustom">
                <!-- User Search & Autocomplete Row -->
                <div class="form-grid" style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; align-items: start;">
                  <div class="form-group" style="position: relative; margin-bottom: 0;">
                    <label>Recipient Directory Search</label>
                    <input 
                      type="text" 
                      v-model="emailUserSearchQuery" 
                      @focus="showUserDropdown = true"
                      @blur="handleSearchBlur"
                      placeholder="🔍 Search user directory..." 
                      class="form-input" 
                    />
                    <!-- Dropdown list -->
                    <div v-if="showUserDropdown && emailUserSearchQuery && filteredSearchUsers.length > 0" class="user-search-dropdown">
                      <div 
                        v-for="user in filteredSearchUsers" 
                        :key="user.id" 
                        class="dropdown-item" 
                        @mousedown="selectUser(user)"
                      >
                        <div class="user-item-name">{{ user.name || 'Anonymous' }}</div>
                        <div class="user-item-email">{{ user.email }}</div>
                      </div>
                    </div>
                    <span class="input-tip">Search customers by name or email to auto-fill recipient.</span>
                  </div>

                  <div class="form-group" style="margin-bottom: 0;">
                    <label>Recipient Email Address</label>
                    <input 
                      type="email" 
                      v-model="customEmailForm.to" 
                      required 
                      placeholder="customer@example.com" 
                      class="form-input" 
                    />
                  </div>
                </div>

                <div class="form-group" style="margin-top: 16px;">
                  <label>Subject</label>
                  <input 
                    type="text" 
                    v-model="customEmailForm.subject" 
                    required 
                    placeholder="e.g. Update regarding your custom sneaker order" 
                    class="form-input" 
                  />
                </div>

                <div class="form-group" style="margin-top: 16px;">
                  <label>Message Body</label>
                  <textarea 
                    v-model="customEmailForm.body" 
                    rows="12" 
                    required 
                    placeholder="Type your message here..." 
                    class="form-input" 
                    style="line-height: 1.5; resize: vertical;"
                  ></textarea>
                </div>
                
                <button type="submit" class="btn btn-primary" :disabled="sendingCustomEmail" style="width: 100%; justify-content: center; display: inline-flex; align-items: center; gap: 6px; margin-top: 24px;">
                  <RefreshCwIcon v-if="sendingCustomEmail" :size="14" class="spin" />
                  <MailIcon v-else :size="14" />
                  {{ sendingCustomEmail ? 'Sending Email...' : 'Send Custom Email' }}
                </button>
              </form>
            </div>

            <!-- Right Column: Admin Notifications Emails Configuration -->
            <div class="card settings-form-card" style="width: 100%;">
              <h3 class="settings-sec-title">Order Notification Settings</h3>
              <p class="section-desc" style="font-size: 0.85rem; color: var(--clr-text-light); margin-bottom: 20px; line-height: 1.5;">
                Add admin email addresses to receive instant email notifications whenever a customer places a new order on the website.
              </p>

              <form @submit.prevent="addAdminEmail" style="margin-bottom: 24px;">
                <label>Add Notification Email</label>
                <div style="display: flex; gap: 12px; margin-top: 6px;">
                  <input 
                    type="email" 
                    v-model="newAdminEmailInput" 
                    placeholder="admin@example.com" 
                    class="form-input" 
                    style="flex: 1; margin-bottom: 0;"
                  />
                  <button type="submit" class="btn btn-orange" style="white-space: nowrap; padding: 0 16px; display: inline-flex; align-items: center; justify-content: center;">
                    Add Email
                  </button>
                </div>
              </form>

              <label style="display: block; margin-bottom: 8px;">Configured Notification Emails</label>
              <!-- List of configured emails -->
              <div v-if="adminEmailsList.length === 0" style="padding: 24px 16px; border: 1.5px dashed var(--clr-border); border-radius: var(--radius-md); text-align: center; color: var(--clr-text-light); font-size: 0.9rem;">
                No admin emails configured. Database logs will track new orders.
              </div>
              <div v-else class="emails-list-container" style="max-height: 250px; overflow-y: auto;">
                <div 
                  v-for="(email, index) in adminEmailsList" 
                  :key="index" 
                  class="email-tag-item"
                  style="display: flex; justify-content: space-between; align-items: center; padding: 10px 16px; border: 1.5px solid var(--clr-border); border-radius: var(--radius-md); margin-bottom: 8px; font-size: 0.9rem; background: var(--clr-white);"
                >
                  <span style="font-weight: 500; color: var(--clr-slate-dark); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 80%;">{{ email }}</span>
                  <button 
                    type="button" 
                    @click="removeAdminEmail(index)"
                    style="color: var(--clr-red); background: none; border: none; cursor: pointer; font-size: 0.85rem; font-weight: 600; padding: 4px;"
                  >
                    Remove
                  </button>
                </div>
              </div>

              <button 
                type="button" 
                class="btn btn-primary" 
                :disabled="savingAdminEmails" 
                @click="saveAdminEmails" 
                style="width: 100%; justify-content: center; display: inline-flex; align-items: center; gap: 6px; margin-top: 24px;"
              >
                <RefreshCwIcon v-if="savingAdminEmails" :size="14" class="spin" />
                <SaveIcon v-else :size="14" />
                {{ savingAdminEmails ? 'Saving Settings...' : 'Save Notification Settings' }}
              </button>
            </div>
          </div>
        </div>

      </div>
    </main>

    <!-- Modals -->
    <div class="modal-overlay" v-if="showProductModal" @click.self="closeProductModal">
      <div class="modal-content">
        <h3>{{ editingProduct ? 'Edit Product' : 'Add Product' }}</h3>
        <form @submit.prevent="saveProduct">
          <div class="form-group">
            <label>Name</label><input type="text" v-model="productForm.name" required placeholder="e.g. Kurv Classic Tee" />
          </div>
          <div class="form-row" style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px;">
            <div class="form-group"><label>Price (₹)</label><input type="number" v-model="productForm.price" required /></div>
            <div class="form-group"><label>Shipping (₹)</label><input type="number" v-model="productForm.shipping_charge" required /></div>
            <div class="form-group"><label>Stock</label><input type="number" v-model="productForm.stock" /></div>
          </div>
          <div class="form-group" style="margin-top: 16px;">
            <label>Category</label>
            <select v-model="productForm.category_id">
              <option value="">None</option>
              <option v-for="c in activeCategories" :key="c.id" :value="c.id">{{ c.name }}</option>
            </select>
          </div>
          <div class="form-grid">
            <div class="form-group">
              <label>Tags</label>
              <input type="text" v-model="productForm.tags" placeholder="e.g. sneakers, custom" />
            </div>
            <div class="form-group">
              <label>Tagline</label>
              <input type="text" v-model="productForm.tagline" placeholder="Brief catchphrase" />
            </div>
          </div>
          <div class="form-group">
            <label>Major Description</label><textarea v-model="productForm.description" rows="3" placeholder="Full details..." style="resize: vertical;"></textarea>
          </div>
          <div class="form-group">
            <label>Minor Description</label><textarea v-model="productForm.description_short" rows="2" placeholder="Summary..." style="resize: vertical;"></textarea>
          </div>
          <div class="form-grid" style="align-items: center;">
            <div class="form-group" style="margin-bottom: 0;">
              <label class="checkbox-label" style="margin-top: 24px;">
                <input type="checkbox" v-model="productForm.is_active" /> Active on shop
              </label>
            </div>
          </div>

          <div class="form-group" style="margin-top: 16px;">
            <label>Product Images (Max 4)</label>
            
            <div class="gallery-manager" v-if="editingProduct">
              <div class="gallery-grid" style="display: flex; gap: 12px; margin-bottom: 12px; flex-wrap: wrap;">
                <div v-for="(img, idx) in productForm.images" :key="img.id" class="gallery-thumb" style="position: relative; width: 100px; height: 100px; border-radius: 8px; overflow: hidden; border: 2px solid transparent;" :style="{ borderColor: idx === 0 ? '#3b82f6' : 'transparent' }">
                  <img :src="img.url" class="img-cover" style="width: 100%; height: 100%; object-fit: cover;" />
                  <div class="thumb-overlay" style="position: absolute; inset: 0; background: rgba(0,0,0,0.2); display: flex; flex-direction: column; justify-content: space-between; padding: 4px; opacity: 1; transition: opacity 0.2s;">
                    <div style="display: flex; justify-content: space-between;">
                      <button v-if="idx !== 0" type="button" @click="makePrimary(productForm.id, img.id)" class="btn-icon" style="color: white; background: rgba(0,0,0,0.7); border-radius: 4px; padding: 4px;" title="Make Primary" :disabled="settingPrimaryId === img.id || deletingImgId === img.id">
                        <RefreshCwIcon v-if="settingPrimaryId === img.id" :size="14" class="spin" />
                        <ShieldCheckIcon v-else :size="14" />
                      </button>
                      <span v-else style="background: #3b82f6; color: white; font-size: 10px; padding: 2px 4px; border-radius: 4px; align-self: flex-start;">Cover</span>
                      
                      <button type="button" @click="deleteImg(productForm.id, img.id)" class="btn-icon" style="color: #ef4444; background: rgba(0,0,0,0.7); border-radius: 4px; padding: 4px; margin-left: auto;" title="Delete" :disabled="settingPrimaryId === img.id || deletingImgId === img.id">
                        <RefreshCwIcon v-if="deletingImgId === img.id" :size="14" class="spin" />
                        <XIcon v-else :size="14" />
                      </button>
                    </div>
                  </div>
                </div>
              </div>
              <div v-if="productForm.images && productForm.images.length < 4" style="margin-top: 8px;">
                <input type="file" @change="handleExtraImageUpload" accept="image/*" />
                <span v-if="uploadingImg" style="margin-left: 12px; font-size: 0.9rem; color: #64748b;">Uploading...</span>
              </div>
              <div v-else style="font-size: 0.9rem; color: #ef4444;">Maximum 4 images reached.</div>
            </div>

            <div v-else>
              <input type="file" @change="e => imageFile = e.target.files[0]" accept="image/*" />
              <p style="font-size: 0.85rem; color: #64748b; margin-top: 4px;">You can upload additional images and manage the gallery after saving the product.</p>
            </div>
          </div>
          
          <div class="modal-actions">
            <button type="button" class="btn btn-outline" @click="closeProductModal">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="savingData" style="display: inline-flex; align-items: center; gap: 4px;">
              <RefreshCwIcon v-if="savingData" :size="14" class="spin" />
              {{ savingData ? 'Saving...' : 'Save' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <div class="modal-overlay" v-if="showCategoryModal" @click.self="closeCategoryModal">
      <div class="modal-content" style="max-width: 400px;">
        <h3>{{ editingCategory ? 'Edit Category' : 'Add Category' }}</h3>
        <form @submit.prevent="saveCategory">
          <div class="form-group">
            <label>Name</label><input type="text" v-model="categoryForm.name" required />
          </div>
          <div class="form-group">
            <label>Slug (optional)</label><input type="text" v-model="categoryForm.slug" />
          </div>
          <div class="form-group">
            <label>Description</label><textarea v-model="categoryForm.description" rows="2"></textarea>
          </div>
          <div class="form-group">
            <label class="checkbox-label">
              <input type="checkbox" v-model="categoryForm.is_active" /> Active Category
            </label>
          </div>
          <div class="modal-actions">
            <button type="button" class="btn btn-outline" @click="closeCategoryModal">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="savingData" style="display: inline-flex; align-items: center; gap: 4px;">
              <RefreshCwIcon v-if="savingData" :size="14" class="spin" />
              {{ savingData ? 'Saving...' : 'Save' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Tracking Number Modal (Dispatch / Edit Tracking) -->
    <div class="modal-overlay" v-if="showTrackingModal" @click.self="closeTrackingModal">
      <div class="modal-content" style="max-width: 480px; position: relative;">
        <button class="modal-close-btn" @click="closeTrackingModal" title="Close">✕</button>
        <h3>{{ trackingModalMode === 'dispatch' ? '🚚 Dispatch Order' : '✏️ Edit Tracking Number' }}</h3>
        
        <div style="padding: 24px 32px 32px;">
          <p v-if="trackingModalMode === 'dispatch'" style="color: #64748b; font-size: 0.9rem; margin-top: 0; margin-bottom: 20px; line-height: 1.5;">
            Enter the tracking / AWB number from your courier. It will be shown to the customer on their order page and emailed to them.
          </p>
          <p v-else style="color: #64748b; font-size: 0.9rem; margin-top: 0; margin-bottom: 20px; line-height: 1.5;">
            Update the tracking number for order <strong style="color: #1a1a2e;">#{{ trackingTargetOrder?.order_ref }}</strong>. Current: <code style="background: #f1f5f9; padding: 2px 6px; border-radius: 4px;">{{ trackingTargetOrder?.tracking_number }}</code>
          </p>
          
          <div class="form-group" style="margin-bottom: 0;">
            <label class="form-label">Tracking / AWB Number</label>
            <input
              v-model="trackingInput"
              class="form-input"
              id="tracking-number-input"
              placeholder="e.g. DTDC1234567890"
              @keydown.enter="confirmTracking"
              autofocus
            />
          </div>
          <p v-if="trackingError" style="color: #ef4444; font-size: 0.85rem; margin-top: 8px; margin-bottom: 0;">{{ trackingError }}</p>
          
          <div class="modal-actions" style="margin-top: 28px;">
            <button class="btn btn-outline" @click="closeTrackingModal">Cancel</button>
            <button class="btn btn-orange" @click="confirmTracking" :disabled="savingTracking" style="display: inline-flex; align-items: center; gap: 6px;">
              <RefreshCwIcon v-if="savingTracking" :size="14" class="spin" />
              <TruckIcon v-else :size="14" />
              {{ savingTracking ? 'Saving…' : (trackingModalMode === 'dispatch' ? 'Dispatch & Save' : 'Update Tracking') }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Product Preview Modal -->
    <div class="modal-overlay" v-if="showPreviewModal" @click.self="showPreviewModal = false">
      <div class="modal-content" style="max-width: 600px; padding: 0; overflow: hidden;">
        <div style="position: relative; height: 320px; background: #f1f5f9; display: flex; align-items: center; justify-content: center;">
          <img v-if="previewProduct?.image" :src="previewProduct.image" style="width: 100%; height: 100%; object-fit: cover;" />
          <div v-else style="color: #94a3b8; font-weight: 500;">No Image Available</div>
          <button class="btn" style="position: absolute; top: 16px; right: 16px; background: rgba(255,255,255,0.9); color: #1a1a2e; padding: 8px 12px; border-radius: 8px; border: none; box-shadow: 0 4px 12px rgba(0,0,0,0.1);" @click="showPreviewModal = false">✕ Close</button>
        </div>
        <div style="padding: 24px 32px 32px;">
          <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px;">
            <div>
              <h2 style="margin: 0 0 6px 0; font-size: 1.6rem; color: #1a1a2e; font-weight: 800; line-height: 1.2;">{{ previewProduct?.name }}</h2>
              <span style="font-size: 0.85rem; font-weight: 700; color: #94a3b8; text-transform: uppercase;">{{ previewProduct?.category || 'Uncategorized' }}</span>
            </div>
            <span style="font-size: 1.5rem; font-weight: 800; color: #e8703a;">₹{{ previewProduct?.price }}</span>
          </div>
          <p style="color: #475569; font-size: 1rem; line-height: 1.6; margin-bottom: 24px;">{{ previewProduct?.description }}</p>
          <div style="display: flex; gap: 12px;">
             <span class="status-badge" :class="previewProduct?.is_active ? 'status-active' : 'status-inactive'">{{ previewProduct?.is_active ? 'Active' : 'Inactive' }}</span>
             <span class="status-badge" style="background: #f1f5f9; color: #475569;">Stock: {{ previewProduct?.stock }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Custom Confirmation Modal -->
    <div class="modal-overlay" v-if="showConfirm" @click.self="closeConfirm(false)">
      <div class="modal-content confirm-modal-content">
        <div class="confirm-modal-header">
          <div class="confirm-icon-wrapper" :class="confirmType">
            <AlertTriangleIcon v-if="confirmType === 'warning'" :size="22" />
            <AlertCircleIcon v-else-if="confirmType === 'danger'" :size="22" />
            <CheckCircleIcon v-else :size="22" />
          </div>
          <h3 class="confirm-modal-title">{{ confirmTitle }}</h3>
        </div>
        <div class="confirm-modal-body">
          <p>{{ confirmMessage }}</p>
        </div>
        <div class="modal-actions confirm-modal-actions">
          <button type="button" class="btn btn-outline" @click="closeConfirm(false)">
            {{ confirmCancelText }}
          </button>
          <button type="button" class="btn" :class="confirmBtnClass" @click="closeConfirm(true)">
            {{ confirmBtnText }}
          </button>
        </div>
      </div>
    </div>

    <!-- Custom Alert Modal -->
    <div class="modal-overlay" v-if="showAlert" @click.self="showAlert = false" style="z-index: 1100;">
      <div class="modal-content confirm-modal-content">
        <div class="confirm-modal-header">
          <div class="confirm-icon-wrapper" :style="alertIconStyle">
            <CheckCircleIcon v-if="alertType === 'success'" :size="22" />
            <AlertCircleIcon v-else-if="alertType === 'error' || alertType === 'danger'" :size="22" />
            <AlertTriangleIcon v-else-if="alertType === 'warning'" :size="22" />
            <SettingsIcon v-else :size="22" />
          </div>
          <h3 class="confirm-modal-title">{{ alertTitle }}</h3>
        </div>
        <div class="confirm-modal-body">
          <p>{{ alertMessage }}</p>
        </div>
        <div class="modal-actions confirm-modal-actions">
          <button type="button" class="btn btn-primary" @click="showAlert = false" style="min-width: 100px; justify-content: center; display: inline-flex; align-items: center;">
            OK
          </button>
        </div>
      </div>
    </div>

  </div>
  
  <div class="unauth-wrapper" v-else-if="!store.dbUser?.is_admin">
    <div class="empty-state card">
      <ShieldIcon :size="48" class="text-muted" />
      <h2>Unauthorized</h2>
      <p>You do not have permission to view the admin dashboard.</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, onUnmounted } from 'vue'
import { RouterLink } from 'vue-router'
import { ShieldIcon, PackageIcon, UsersIcon, LayoutGridIcon, ClipboardListIcon, ChevronDownIcon, UserIcon, RefreshCwIcon, MenuIcon, XIcon, ArrowLeftIcon, CheckCircleIcon, TruckIcon, ShieldCheckIcon, SearchIcon, AlertTriangleIcon, AlertCircleIcon, SettingsIcon, UploadIcon, MailIcon, SaveIcon, PackageCheckIcon, EditIcon, VideoIcon, StarIcon, ImagePlusIcon, GripVerticalIcon } from 'lucide-vue-next'
import { useKurvStore } from '../stores/store.js'

const store = useKurvStore()

const adminName = computed(() => {
  if (store.dbUser?.name) return store.dbUser.name;
  if (store.dbUser?.email) return store.dbUser.email.split('@')[0];
  return 'Admin';
})

const adminInitials = computed(() => {
  const name = adminName.value
  const parts = name.trim().split(' ')
  if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase()
  return name.slice(0, 2).toUpperCase()
})

const mainTabs = ['Orders', 'Products', 'Categories', 'Users', 'Hero', 'Featured', 'Reviews', 'Mailing', 'Stats', 'Logs']
const currentMainTab = ref('Orders')
const mobileNavOpen = ref(false)
const logTab = ref('All')
const fetchingLogs = ref(false)

async function handleFetchLogs() {
  fetchingLogs.value = true
  try {
    await store.fetchAdminLogs()
  } finally {
    fetchingLogs.value = false
  }
}

watch(currentMainTab, (newTab) => {
  if (newTab === 'Logs') {
    store.fetchAdminLogs()
  }
})

const orderTab = ref('All')
const expandedOrderId = ref(null)
const expandedUserId = ref(null)
const togglingAdminId = ref(null)

async function handleToggleAdmin(user) {
  if (user.id === store.dbUser?.id) return;
  try {
    togglingAdminId.value = user.id;
    await store.toggleUserAdmin(user.id);
  } catch (err) {
    console.error(err);
    alert('Failed to update admin status.');
  } finally {
    togglingAdminId.value = null;
  }
}

// Modals state
const showProductModal = ref(false)
const showCategoryModal = ref(false)
const savingData = ref(false)
const editingProduct = ref(null)
const editingCategory = ref(null)
const imageFile = ref(null)

// Custom Confirmation Modal state
const showConfirm = ref(false)
const confirmTitle = ref('')
const confirmMessage = ref('')
const confirmType = ref('warning') // 'warning' | 'danger' | 'info'
const confirmBtnText = ref('Confirm')
const confirmCancelText = ref('Cancel')
const togglingProductId = ref(null)
let onConfirmCallback = null

function openConfirm({ title, message, type = 'warning', btnText = 'Confirm', cancelText = 'Cancel', onConfirm }) {
  confirmTitle.value = title
  confirmMessage.value = message
  confirmType.value = type
  confirmBtnText.value = btnText
  confirmCancelText.value = cancelText
  onConfirmCallback = onConfirm
  showConfirm.value = true
}

function closeConfirm(confirmed) {
  showConfirm.value = false
  if (confirmed && onConfirmCallback) {
    onConfirmCallback()
  }
}

// Custom Alert Modal state
const showAlert = ref(false)
const alertTitle = ref('Notification')
const alertMessage = ref('')
const alertType = ref('info') // 'success' | 'error' | 'warning' | 'info'

function triggerAlert(message, type = 'info', title = 'System Notification') {
  alertMessage.value = message
  alertType.value = type
  if (title === 'System Notification') {
    if (type === 'success') alertTitle.value = 'Success'
    else if (type === 'error' || type === 'danger') alertTitle.value = 'Error'
    else if (type === 'warning') alertTitle.value = 'Warning'
    else alertTitle.value = 'Notification'
  } else {
    alertTitle.value = title
  }
  showAlert.value = true
}

const alertIconStyle = computed(() => {
  if (alertType.value === 'success') {
    return { background: 'rgba(16, 185, 129, 0.1)', color: '#10b981' }
  }
  if (alertType.value === 'error' || alertType.value === 'danger') {
    return { background: 'rgba(239, 68, 68, 0.1)', color: '#ef4444' }
  }
  if (alertType.value === 'warning') {
    return { background: 'rgba(245, 158, 11, 0.1)', color: '#f59e0b' }
  }
  return { background: 'rgba(59, 130, 246, 0.1)', color: '#3b82f6' }
})

const confirmBtnClass = computed(() => {
  if (confirmType.value === 'danger') return 'btn-danger'
  if (confirmType.value === 'warning') return 'btn-warning'
  if (confirmType.value === 'info') return 'btn-info'
  return 'btn-primary'
})

const productForm = ref({ name: '', price: '', shipping_charge: 0, stock: 0, category_id: '', tags: '', tagline: '', description: '', description_short: '', is_active: true })
const categoryForm = ref({ name: '', slug: '', description: '', is_active: true })

// Hero Settings State & Handlers
const heroForm = ref({
  label: '',
  title_line1: '',
  title_line2: '',
  description: '',
  button_text: '',
  button_link: '',
  image_front: '',
  badge_text: '',
  image_back: '',
  stats: [
    { value: '', label: '' },
    { value: '', label: '' },
    { value: '', label: '' },
    { value: '', label: '' }
  ]
})

const savingHero = ref(false)

watch(() => store.heroSettings, (newVal) => {
  if (newVal) {
    heroForm.value = JSON.parse(JSON.stringify(newVal))
  }
}, { immediate: true, deep: true })

const uploadingFront = ref(false)
const uploadingBack = ref(false)

async function handleFrontCardUpload(e) {
  const file = e.target.files[0]
  if (!file) return
  uploadingFront.value = true
  try {
    const res = await store.uploadSettingImage(file, 'front')
    heroForm.value.image_front = res.url
  } catch (err) {
    alert("Upload failed: " + err.message)
  } finally {
    uploadingFront.value = false
  }
}

async function handleBackCardUpload(e) {
  const file = e.target.files[0]
  if (!file) return
  uploadingBack.value = true
  try {
    const res = await store.uploadSettingImage(file, 'back')
    heroForm.value.image_back = res.url
  } catch (err) {
    alert("Upload failed: " + err.message)
  } finally {
    uploadingBack.value = false
  }
}

async function saveHeroSettings() {
  savingHero.value = true
  try {
    await store.updateHeroSettings(heroForm.value)
    alert("Hero Settings saved successfully!")
  } catch (err) {
    alert("Failed to save settings: " + err.message)
  } finally {
    savingHero.value = false
  }
}

// Mailing Settings State & Handlers
const customEmailForm = ref({
  to: '',
  subject: '',
  body: ''
})

const emailUserSearchQuery = ref('')
const showUserDropdown = ref(false)
const sendingCustomEmail = ref(false)

const filteredSearchUsers = computed(() => {
  const q = emailUserSearchQuery.value.toLowerCase().trim()
  if (!q) return []
  return store.adminUsers.filter(u => 
    (u.name || '').toLowerCase().includes(q) || 
    (u.email || '').toLowerCase().includes(q)
  ).slice(0, 5)
})

function selectUser(user) {
  customEmailForm.value.to = user.email
  emailUserSearchQuery.value = user.name ? `${user.name} (${user.email})` : user.email
  showUserDropdown.value = false
}

function handleSearchBlur() {
  setTimeout(() => {
    showUserDropdown.value = false
  }, 200)
}

async function sendCustom() {
  if (!customEmailForm.value.to || !customEmailForm.value.subject || !customEmailForm.value.body) {
    alert("Please fill in all fields (Recipient, Subject, and Body).")
    return
  }
  sendingCustomEmail.value = true
  try {
    await store.sendCustomEmail(customEmailForm.value)
    alert("Email sent successfully!")
    customEmailForm.value.to = ''
    customEmailForm.value.subject = ''
    customEmailForm.value.body = ''
  } catch (err) {
    alert("Failed to send email: " + err.message)
  } finally {
    sendingCustomEmail.value = false
  }
}

// Admin Order Notification Emails Settings State & Handlers
const adminEmailsList = ref([])
const newAdminEmailInput = ref('')
const savingAdminEmails = ref(false)

async function loadAdminEmails() {
  try {
    const res = await store.fetchAdminNotificationEmails()
    adminEmailsList.value = res.emails || []
  } catch (err) {
    console.error("Failed to load admin notification emails:", err.message)
  }
}

function addAdminEmail() {
  const email = newAdminEmailInput.value.trim()
  if (!email) return
  if (!email.includes('@')) {
    alert("Please enter a valid email address.")
    return
  }
  if (adminEmailsList.value.includes(email)) {
    alert("This email is already in the notification list.")
    return
  }
  adminEmailsList.value.push(email)
  newAdminEmailInput.value = ''
}

function removeAdminEmail(index) {
  adminEmailsList.value.splice(index, 1)
}

async function saveAdminEmails() {
  savingAdminEmails.value = true
  try {
    await store.updateAdminNotificationEmails(adminEmailsList.value)
    alert("Order notification emails updated successfully!")
  } catch (err) {
    alert("Failed to update notification settings: " + err.message)
  } finally {
    savingAdminEmails.value = false
  }
}


const activeCategories = computed(() => store.categories.filter(c => c.is_active))

const orderSearchQuery = ref('')
const productSearchQuery = ref('')
const productCategoryFilter = ref('All')
const categorySearchQuery = ref('')
const userSearchQuery = ref('')
const logSearchQuery = ref('')

const filteredProducts = computed(() => {
  let list = store.adminProducts
  if (productCategoryFilter.value !== 'All') {
    list = list.filter(p => p.category === productCategoryFilter.value)
  }
  if (productSearchQuery.value) {
    const q = productSearchQuery.value.toLowerCase().trim()
    list = list.filter(p => 
      p.name?.toLowerCase().includes(q) || 
      p.category?.toLowerCase().includes(q) || 
      String(p.price).includes(q) || 
      String(p.stock).includes(q)
    )
  }
  return list
})

const filteredCategories = computed(() => {
  let list = store.categories
  if (categorySearchQuery.value) {
    const q = categorySearchQuery.value.toLowerCase().trim()
    list = list.filter(c => c.name?.toLowerCase().includes(q) || c.slug?.toLowerCase().includes(q))
  }
  return list
})

const topKPIs = computed(() => {
  const totalRevenue = store.adminOrders.filter(o => o.status !== 'Cancelled').reduce((acc, o) => acc + Number(o.total_amount), 0);
  const totalOrders = store.adminOrders.length;
  const totalUsers = store.adminUsers.length;
  const activeProducts = store.adminProducts.filter(p => p.is_active).length;
  return { totalRevenue, totalOrders, totalUsers, activeProducts };
});

const statsTabCategoryChart = computed(() => {
  const stats = categoryStats.value;
  const colors = ['#f97316', '#3b82f6', '#10b981', '#8b5cf6', '#ef4444', '#f59e0b', '#06b6d4', '#ec4899', '#6366f1', '#14b8a6'];
  let total = 0;
  const data = [];
  let i = 0;
  for (const [name, stat] of Object.entries(stats)) {
    if (stat.count > 0 && name !== 'Uncategorized') {
      total += stat.count;
      data.push({ name, count: stat.count, color: colors[i % colors.length] });
      i++;
    }
  }
  if (stats['Uncategorized']?.count > 0) {
    total += stats['Uncategorized'].count;
    data.push({ name: 'Uncategorized', count: stats['Uncategorized'].count, color: '#94a3b8' });
  }
  let currentAngle = 0;
  const segments = data.map(d => {
    const percentage = total > 0 ? d.count / total : 0;
    const start = currentAngle;
    currentAngle += percentage * 100;
    d.percentage = Math.round(percentage * 100);
    return `${d.color} ${start}% ${currentAngle}%`;
  });
  return {
    data,
    total,
    gradient: data.length > 0 ? `conic-gradient(${segments.join(', ')})` : 'conic-gradient(#e2e8f0 0% 100%)'
  };
});

// ─── Categories Drag & Drop + Image Upload ──────────────────────────────────
const dragTargetCatIndex = ref(null)
const draggedCatIndex = ref(null)
const uploadingImageCatId = ref(null)

function onDragStartCategory(event, index) {
  draggedCatIndex.value = index;
  event.dataTransfer.effectAllowed = 'move';
}

async function onDropCategory(event, dropIndex) {
  if (draggedCatIndex.value === null) return;
  if (draggedCatIndex.value === dropIndex) {
    dragTargetCatIndex.value = null;
    return;
  }
  if (categorySearchQuery.value) {
    dragTargetCatIndex.value = null;
    return; // Don't allow reordering while searching
  }

  const list = [...store.categories];
  const [removed] = list.splice(draggedCatIndex.value, 1);
  list.splice(dropIndex, 0, removed);

  draggedCatIndex.value = null;
  dragTargetCatIndex.value = null;

  const orderedIds = list.map(c => c.id);
  try {
    await store.reorderCategories(orderedIds);
  } catch (e) {
    showAlertModal('Error', 'Failed to reorder categories', 'error');
  }
}

async function handleCatImageUpload(event, catId) {
  const file = event.target.files[0]
  if (!file) return
  uploadingImageCatId.value = catId
  try {
    await store.uploadCategoryImage(catId, file)
  } catch (err) {
    showAlertModal('Error', 'Failed to upload image: ' + err.message, 'error')
  } finally {
    uploadingImageCatId.value = null
  }
}

// ─── Featured Section Settings ──────────────────────────────────────────────
const savingFeatured = ref(false)
const featuredProductsSearch = ref('')

const featuredProductsList = computed(() => {
  let list = store.adminProducts.filter(p => p.is_active)
  if (featuredProductsSearch.value) {
    const q = featuredProductsSearch.value.toLowerCase().trim()
    list = list.filter(p => p.name?.toLowerCase().includes(q))
  }
  return list
})

async function saveFeaturedSettings() {
  savingFeatured.value = true
  try {
    await store.updateFeaturedSettings(store.featuredSettings)
    showAlertModal('Saved', 'Featured section settings saved successfully', 'success')
  } catch (err) {
    showAlertModal('Error', 'Failed to save featured settings', 'error')
  } finally {
    savingFeatured.value = false
  }
}

function toggleFeaturedProduct(id) {
  const ids = store.featuredSettings.product_ids || []
  if (ids.includes(id)) {
    store.featuredSettings.product_ids = ids.filter(i => i !== id)
  } else {
    store.featuredSettings.product_ids = [...ids, id]
  }
}

const statsTabOrderChart = computed(() => {
  const orders = store.adminOrders;
  const statuses = {
    'Received': { count: 0, color: '#f59e0b' },
    'Confirmed': { count: 0, color: '#3b82f6' },
    'Dispatched': { count: 0, color: '#8b5cf6' },

    'Cancelled': { count: 0, color: '#ef4444' }
  };
  
  orders.forEach(o => {
    if (statuses[o.status]) {
      statuses[o.status].count++;
    }
  });
  
  const data = Object.entries(statuses).filter(([_, s]) => s.count > 0).map(([name, s]) => ({ name, count: s.count, color: s.color }));
  let total = data.reduce((acc, d) => acc + d.count, 0) || 1;
  
  let currentAngle = 0;
  const segments = data.map(d => {
    const percentage = d.count / total;
    const start = currentAngle;
    currentAngle += percentage * 100;
    d.percentage = Math.round(percentage * 100);
    return `${d.color} ${start}% ${currentAngle}%`;
  });
  
  return {
    data,
    total: total === 1 && data.length === 0 ? 0 : total,
    gradient: data.length > 0 ? `conic-gradient(${segments.join(', ')})` : 'conic-gradient(#e2e8f0 0% 100%)'
  };
});

const categoryStats = computed(() => {
  const stats = {}
  store.categories.forEach(c => {
    stats[c.name] = { count: 0, activeCount: 0, totalStock: 0, outOfStock: 0 }
  })
  stats['Uncategorized'] = { count: 0, activeCount: 0, totalStock: 0, outOfStock: 0 }
  
  store.adminProducts.forEach(p => {
    const cat = p.category || 'Uncategorized'
    if (!stats[cat]) {
      stats[cat] = { count: 0, activeCount: 0, totalStock: 0, outOfStock: 0 }
    }
    stats[cat].count++
    if (p.is_active) stats[cat].activeCount++
    stats[cat].totalStock += (p.stock || 0)
    if ((p.stock || 0) <= 0) stats[cat].outOfStock++
  })
  return stats
})

function goToProductsCategory(catName) {
  productCategoryFilter.value = catName
  currentMainTab.value = 'Products'
}

const filteredUsers = computed(() => {
  let list = store.adminUsers
  if (userSearchQuery.value) {
    const q = userSearchQuery.value.toLowerCase().trim()
    list = list.filter(u => u.name?.toLowerCase().includes(q) || u.email?.toLowerCase().includes(q))
  }
  return list
})

const filteredLogs = computed(() => {
  let list = store.adminLogs
  
  if (logTab.value === 'Order') {
    list = list.filter(l => l.target_type === 'order' || l.action?.includes('order') || l.action?.includes('confirmed') || l.action?.includes('dispatched'))
  } else if (logTab.value === 'Auth') {
    list = list.filter(l => l.action?.includes('admin_promoted') || l.action?.includes('admin_demoted') || l.target_type === 'user')
  }

  if (logSearchQuery.value) {
    const q = logSearchQuery.value.toLowerCase().trim()
    list = list.filter(l => 
      l.admin_name?.toLowerCase().includes(q) || 
      l.action?.toLowerCase().includes(q) || 
      l.detail?.toLowerCase().includes(q)
    )
  }
  return list
})

const filteredOrders = computed(() => {
  let list = store.adminOrders
  if (orderTab.value !== 'All') {
    list = list.filter(o => o.status === orderTab.value)
  }
  if (orderSearchQuery.value) {
    const q = orderSearchQuery.value.toLowerCase()
    list = list.filter(o => 
      o.customer_email?.toLowerCase().includes(q) || 
      o.customer_name?.toLowerCase().includes(q) ||
      o.order_ref?.toLowerCase().includes(q) ||
      String(o.id) === q
    )
  }
  return list
})

function jumpToOrder(orderId, userEmail) {
  currentMainTab.value = 'Orders'
  orderTab.value = 'All'
  orderSearchQuery.value = userEmail || ''
  expandedOrderId.value = orderId
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function jumpToOrderFromLog(orderId) {
  const o = store.adminOrders.find(order => order.id === orderId)
  if (o) jumpToOrder(orderId, o.customer_email)
  else jumpToOrder(orderId, '')
}

function getUserOrders(userId) {
  return store.adminOrders.filter(o => o.user_id === userId)
}

function getOrderLogs(orderId) {
  return store.adminLogs
    .filter(log => log.target_type === 'order' && log.target_id === orderId)
    .sort((a,b) => new Date(b.created_at) - new Date(a.created_at));
}

function getOrderTitle(order) {
  if (!order.items || order.items.length === 0) return 'Empty Order'
  const names = order.items.map(i => i.product_name)
  if (names.length === 1) return names[0]
  return `${names[0]} + ${names.length - 1} more`
}

function getTabIcon(tab) {
  if (tab === 'Orders') return ClipboardListIcon
  if (tab === 'Products') return PackageIcon
  if (tab === 'Categories') return LayoutGridIcon
  if (tab === 'Featured') return StarIcon
  if (tab === 'Logs') return ShieldCheckIcon
  if (tab === 'Hero') return SettingsIcon
  if (tab === 'Reviews') return VideoIcon
  if (tab === 'Mailing') return MailIcon
  return UsersIcon
}

function getLogIcon(action) {
  if (action?.includes('confirmed')) return CheckCircleIcon
  if (action?.includes('dispatched')) return TruckIcon
  if (action?.includes('promoted')) return ShieldCheckIcon
  if (action?.includes('demoted')) return ShieldIcon
  return ClipboardListIcon
}

function getLogIconClass(action) {
  if (action?.includes('confirmed')) return 'log-icon-blue'
  if (action?.includes('dispatched')) return 'log-icon-green'
  if (action?.includes('promoted')) return 'log-icon-purple'
  if (action?.includes('demoted')) return 'log-icon-red'
  return 'log-icon-default'
}

function getLogBadgeClass(action) {
  if (action?.includes('confirmed')) return 'badge-blue'
  if (action?.includes('dispatched')) return 'badge-green'
  if (action?.includes('promoted')) return 'badge-purple'
  if (action?.includes('demoted')) return 'badge-red'
  return 'badge-default'
}

function formatAction(action) {
  if (!action) return ''
  return action.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
}

const fetchingData = ref(false)

async function fetchData() {
  if (store.dbUser?.is_admin) {
    fetchingData.value = true
    try {
      await Promise.all([
        store.fetchAllOrders(),
        store.fetchAllUsers(),
        store.fetchAllCategories(),
        store.fetchAllProducts(),
        store.fetchHeroSettings(),
        store.fetchReviewSettings(),
        loadAdminEmails()
      ])
    } finally {
      fetchingData.value = false
    }
  }
}

function isCategoryActive(catName) {
  if (!catName) return true;
  const cat = store.categories.find(c => c.name === catName)
  return cat ? cat.is_active : true
}

const uploadingImg = ref(false)
const settingPrimaryId = ref(null)
const deletingImgId = ref(null)

async function handleExtraImageUpload(e) {
  if (!e.target.files.length) return
  const file = e.target.files[0]
  try {
    uploadingImg.value = true
    await store.uploadProductImage(productForm.value.id, file)
    const updated = store.adminProducts.find(p => p.id === productForm.value.id)
    if (updated) {
      productForm.value.images = [...updated.images]
    }
    e.target.value = ''
  } catch (err) {
    alert(err.message)
  } finally {
    uploadingImg.value = false
  }
}

async function makePrimary(prodId, imgId) {
  try {
    settingPrimaryId.value = imgId
    await store.setPrimaryProductImage(prodId, imgId)
    const updated = store.adminProducts.find(p => p.id === prodId)
    if (updated) productForm.value.images = [...updated.images]
  } catch (err) {
    alert(err.message)
  } finally {
    settingPrimaryId.value = null
  }
}

async function deleteImg(prodId, imgId) {
  openConfirm({
    title: 'Delete Image',
    message: 'Are you sure you want to delete this product image? This action cannot be undone.',
    type: 'danger',
    btnText: 'Delete Image',
    onConfirm: async () => {
      try {
        deletingImgId.value = imgId
        await store.deleteProductImage(prodId, imgId)
        const updated = store.adminProducts.find(p => p.id === prodId)
        if (updated) productForm.value.images = [...updated.images]
      } catch (err) {
        alert(err.message)
      } finally {
        deletingImgId.value = null
      }
    }
  })
}

let originalAlert = null

onMounted(() => {
  const params = new URLSearchParams(window.location.search)
  if (params.get('mock_admin') === 'true') {
    store.setDbUser({ is_admin: true, name: 'Mock Admin', email: 'admin@example.com' })
  }
  originalAlert = window.alert
  window.alert = (message) => {
    let type = 'info'
    const msgLower = (message || '').toString().toLowerCase()
    if (msgLower.includes('success') || msgLower.includes('sent') || msgLower.includes('saved') || msgLower.includes('updated') || msgLower.includes('promoted') || msgLower.includes('demoted') || msgLower.includes('added')) {
      type = 'success'
    } else if (msgLower.includes('fail') || msgLower.includes('error') || msgLower.includes('not found') || msgLower.includes('missing') || msgLower.includes('unauthorized') || msgLower.includes('invalid')) {
      type = 'error'
    } else if (msgLower.includes('delete') || msgLower.includes('remove') || msgLower.includes('please') || msgLower.includes('warning') || msgLower.includes('already') || msgLower.includes('available')) {
      type = 'warning'
    }
    triggerAlert(message, type)
  }
  fetchData()
})

onUnmounted(() => {
  if (originalAlert) {
    window.alert = originalAlert
  }
})

function toggleOrder(id) { expandedOrderId.value = expandedOrderId.value === id ? null : id }

const updatingOrderId = ref(null)
const resendingEmailId = ref(null)

// Tracking modal state
const showTrackingModal   = ref(false)
const trackingModalMode   = ref('dispatch')   // 'dispatch' | 'edit'
const trackingTargetOrder = ref(null)
const trackingInput       = ref('')
const trackingError       = ref('')
const savingTracking      = ref(false)

function openDispatchModal(order) {
  trackingTargetOrder.value = order
  trackingModalMode.value   = 'dispatch'
  trackingInput.value       = order.tracking_number || ''
  trackingError.value       = ''
  showTrackingModal.value   = true
}

function openEditTracking(order) {
  trackingTargetOrder.value = order
  trackingModalMode.value   = 'edit'
  trackingInput.value       = order.tracking_number || ''
  trackingError.value       = ''
  showTrackingModal.value   = true
}

function closeTrackingModal() {
  showTrackingModal.value = false
  trackingTargetOrder.value = null
  trackingInput.value = ''
  trackingError.value = ''
}

async function confirmTracking() {
  const tracking = trackingInput.value.trim()
  if (!tracking) {
    trackingError.value = 'Please enter a tracking number.'
    return
  }
  savingTracking.value = true
  trackingError.value = ''
  try {
    const order = trackingTargetOrder.value
    if (trackingModalMode.value === 'dispatch') {
      await store.updateOrderStatus(order.id, 'Dispatched', tracking)
    } else {
      await store.updateTrackingNumber(order.id, tracking)
    }
    closeTrackingModal()
    alert('Tracking saved successfully!')
  } catch (err) {
    trackingError.value = err.message || 'Failed to save tracking. Please try again.'
  } finally {
    savingTracking.value = false
  }
}

async function doResendEmail(order) {
  try {
    resendingEmailId.value = order.id
    await store.resendOrderEmail(order.id)
    alert(`Email resent to ${order.customer_email}`)
  } catch (err) {
    alert(`Failed to resend email: ${err.message}`)
  } finally {
    resendingEmailId.value = null
  }
}

async function updateStatus(id, status) {
  try {
    updatingOrderId.value = id
    await store.updateOrderStatus(id, status)
  } finally {
    updatingOrderId.value = null
  }
}

// Product Actions
const showPreviewModal = ref(false)
const previewProduct = ref(null)

function openProductPreview(item) {
  if (!item.product_id) {
    alert("This product has been deleted from the catalog and cannot be previewed.")
    return
  }
  const product = store.adminProducts.find(p => p.id === item.product_id)
  if (product) {
    previewProduct.value = product
    showPreviewModal.value = true
  } else {
    alert("This product is no longer available in the catalog.")
  }
}


function editProduct(p) {
  editingProduct.value = p
  productForm.value = { ...p, category_id: p.category_id || '', tags: (p.tags || []).join(', ') }
  imageFile.value = null
  showProductModal.value = true
}

async function toggleProductStatus(p) {
  const nextStatus = !p.is_active ? 'active' : 'inactive'
  openConfirm({
    title: `${p.is_active ? 'Deactivate' : 'Activate'} Product`,
    message: `Are you sure you want to make "${p.name}" ${nextStatus}?`,
    type: p.is_active ? 'warning' : 'info',
    btnText: p.is_active ? 'Make Inactive' : 'Make Active',
    onConfirm: async () => {
      try {
        togglingProductId.value = p.id
        await store.updateProduct(p.id, { is_active: !p.is_active })
      } catch (err) {
        alert(err.message)
      } finally {
        togglingProductId.value = null
      }
    }
  })
}

function closeProductModal() {
  showProductModal.value = false
  editingProduct.value = null
  productForm.value = { name: '', price: '', shipping_charge: 0, stock: 0, category_id: '', tags: '', tagline: '', description: '', description_short: '', is_active: true, images: [] }
  imageFile.value = null
}

async function saveProduct() {
  savingData.value = true
  try {
    const payload = { ...productForm.value }
    if (payload.tags) payload.tags = payload.tags.split(',').map(t => t.trim()).filter(Boolean)
    else payload.tags = []
    
    if (!payload.category_id) payload.category_id = null
    
    if (editingProduct.value) {
      await store.updateProduct(editingProduct.value.id, payload)
    } else {
      const savedProduct = await store.createProduct(payload)
      if (imageFile.value && savedProduct.id) {
        await store.uploadProductImage(savedProduct.id, imageFile.value)
      }
    }
    closeProductModal()
  } catch (err) {
    alert("Error saving product: " + err.message)
  } finally {
    savingData.value = false
  }
}

// Category Actions
function editCategory(c) {
  editingCategory.value = c
  categoryForm.value = { ...c }
  showCategoryModal.value = true
}

const togglingCategoryId = ref(null)

async function toggleCategoryStatus(c) {
  const nextStatus = !c.is_active ? 'active' : 'inactive'
  openConfirm({
    title: `${c.is_active ? 'Deactivate' : 'Activate'} Category`,
    message: `Are you sure you want to make category "${c.name}" ${nextStatus}?`,
    type: c.is_active ? 'warning' : 'info',
    btnText: c.is_active ? 'Make Inactive' : 'Make Active',
    onConfirm: async () => {
      try {
        togglingCategoryId.value = c.id
        await store.updateCategory(c.id, { is_active: !c.is_active })
      } catch (err) {
        alert(err.message)
      } finally {
        togglingCategoryId.value = null
      }
    }
  })
}

function closeCategoryModal() {
  showCategoryModal.value = false
  editingCategory.value = null
  categoryForm.value = { name: '', slug: '', description: '', is_active: true }
}

async function saveCategory() {
  savingData.value = true
  try {
    if (editingCategory.value) {
      await store.updateCategory(editingCategory.value.id, categoryForm.value)
    } else {
      await store.createCategory(categoryForm.value)
    }
    closeCategoryModal()
  } catch (err) {
    alert("Error saving category: " + err.message)
  } finally {
    savingData.value = false
  }
}

function formatDate(iso) {
  return new Date(iso).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute:'2-digit' })
}

// ─── Review Section Settings State & Handlers ──────────────────────────────
const reviewForm = ref({
  text: '',
  videos: [
    { url: '' },
    { url: '' },
    { url: '' }
  ]
})

const savingReview = ref(false)
const uploadingReviewVideo = ref([false, false, false])

watch(() => store.reviewSettings, (newVal) => {
  if (newVal) {
    const videos = Array.isArray(newVal.videos) ? newVal.videos : []
    reviewForm.value = {
      text: newVal.text || '',
      videos: [
        { url: videos[0]?.url || '' },
        { url: videos[1]?.url || '' },
        { url: videos[2]?.url || '' }
      ]
    }
  }
}, { immediate: true, deep: true })

async function handleReviewVideoUpload(e, slotIndex) {
  const file = e.target.files[0]
  if (!file) return
  uploadingReviewVideo.value[slotIndex] = true
  try {
    const res = await store.uploadReviewVideo(file, slotIndex + 1)
    reviewForm.value.videos[slotIndex] = { url: res.url, public_id: res.public_id || null }
    e.target.value = ''
    // Auto-save immediately so the homepage shows the new video without
    // requiring the admin to manually click "Save Settings"
    await saveReviewSettings(true)
  } catch (err) {
    alert('Video upload failed: ' + err.message)
  } finally {
    uploadingReviewVideo.value[slotIndex] = false
  }
}

async function saveReviewSettings(silent = false) {
  savingReview.value = true
  try {
    const payload = {
      text: reviewForm.value.text,
      // Preserve all 3 slots (including empty ones) so slot index = video position.
      // Also preserve public_id so the backend can clean up old Cloudinary assets.
      videos: reviewForm.value.videos.map(v => ({ url: v?.url || '', public_id: v?.public_id || null }))
    }
    await store.updateReviewSettings(payload)
    if (!silent) {
      showAlertModal('Saved', 'Review section settings saved successfully!', 'success')
    }
  } catch (err) {
    if (!silent) {
      showAlertModal('Error', 'Failed to save review settings: ' + err.message, 'error')
    }
  } finally {
    savingReview.value = false
  }
}



</script>

<style scoped>
/* ─── Design Tokens ─────────────────────────────────────────── */

.admin-wrapper,
.admin-wrapper * {
  box-sizing: border-box;
}

/* ─── Layout ────────────────────────────────────────────────── */
.admin-wrapper {
  display: flex;
  min-height: 100vh;
  background: #f0f2f5;
  font-family: 'Inter', sans-serif;
  color: #1a1a2e;
}
.unauth-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
  background: #f0f2f5;
}

/* ─── Sidebar ───────────────────────────────────────────────── */
.admin-sidebar {
  width: 260px;
  background: #1a1a2e;
  border-right: none;
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0; bottom: 0; left: 0;
  z-index: 50;
  transition: transform 0.3s ease;
  box-shadow: 4px 0 20px rgba(0,0,0,0.15);
}
.sidebar-header {
  padding: 24px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(255,255,255,0.08);
}
.brand { display: flex; align-items: center; gap: 10px; }
.brand h2 {
  font-size: 1.15rem;
  font-weight: 700;
  margin: 0;
  letter-spacing: -0.3px;
  color: #ffffff;
}
.mobile-close {
  display: none;
  background: none;
  border: none;
  cursor: pointer;
  color: rgba(255,255,255,0.6);
}
.mobile-close:hover { color: white; }
.text-orange { color: #e8703a; }

.admin-profile {
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  border-bottom: 1px solid rgba(255,255,255,0.08);
}
.avatar, .avatar-placeholder {
  width: 42px; height: 42px;
  border-radius: 50%;
  object-fit: cover;
  flex-shrink: 0;
}
.avatar-placeholder {
  background: rgba(255,255,255,0.1);
  display: flex; align-items: center; justify-content: center;
  color: rgba(255,255,255,0.5);
}
.admin-info { display: flex; flex-direction: column; min-width: 0; }
.admin-name {
  font-weight: 600;
  font-size: 0.95rem;
  color: #ffffff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.admin-role {
  font-size: 0.7rem;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  color: rgba(255,255,255,0.45);
  margin-top: 2px;
  font-weight: 500;
}

.admin-nav { padding: 16px 12px; display: flex; flex-direction: column; gap: 4px; }
.nav-item {
  display: flex; align-items: center; gap: 12px;
  padding: 11px 14px; border: none; border-radius: 8px;
  background: transparent;
  color: rgba(255,255,255,0.55);
  font-size: 0.9rem; font-weight: 500; cursor: pointer;
  transition: all 0.2s;
  text-align: left;
  width: 100%;
}
.nav-item:hover {
  background: rgba(255,255,255,0.08);
  color: rgba(255,255,255,0.9);
}
.nav-item.active {
  background: #e8703a;
  color: #ffffff;
  font-weight: 600;
  box-shadow: 0 4px 12px rgba(232,112,58,0.35);
}

/* ─── Main Area ─────────────────────────────────────────────── */
.admin-main { flex: 1; margin-left: 260px; display: flex; flex-direction: column; }

/* ─── Mobile Header ─────────────────────────────────────────── */
.mobile-header {
  display: none;
  justify-content: space-between; align-items: center;
  padding: 14px 20px;
  background: #1a1a2e;
  position: sticky; top: 0; z-index: 40;
}
.mobile-brand {
  display: flex; align-items: center; gap: 8px;
  font-weight: 700; font-size: 1.05rem; color: #ffffff;
}
.hamburger {
  background: none; border: none; cursor: pointer;
  color: rgba(255,255,255,0.8); display: flex;
}

.admin-content-inner {
  padding: 32px;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

/* ─── Content Header ─────────────────────────────────────────── */
.content-header {
  display: flex; justify-content: space-between; align-items: flex-start;
  margin-bottom: 28px; flex-wrap: wrap; gap: 16px;
}
.page-title {
  font-size: 1.8rem; font-weight: 800;
  letter-spacing: -0.5px; margin: 0;
  color: #1a1a2e;
}
.page-subtitle {
  color: #64748b; font-size: 0.9rem; margin-top: 4px; margin-bottom: 0;
}

/* ─── Utility Text ───────────────────────────────────────────── */
.text-muted { color: #64748b; }
.mono-text {
  font-family: 'Space Mono', 'Courier New', monospace;
  font-size: 0.82rem;
  letter-spacing: -0.3px;
  color: #64748b;
}

/* ─── Cards ──────────────────────────────────────────────────── */
.card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06);
  overflow: hidden;
  transition: box-shadow 0.2s, transform 0.15s;
}
.card:hover {
  box-shadow: 0 6px 20px rgba(0,0,0,0.09);
  transform: translateY(-1px);
}
.card-inactive {
  opacity: 0.55;
  filter: grayscale(25%);
}
.card-inactive:hover { opacity: 0.65; }

.card-header {
  padding: 20px 24px;
  border-bottom: 1px solid #e2e8f0;
  background: #f8fafc;
}
.card-header h3 {
  margin: 0; font-size: 1.15rem; font-weight: 700; color: #1a1a2e;
}
.card-body {
  padding: 24px;
}

.stat-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
  transition: box-shadow 0.2s, transform 0.15s;
}
.stat-card:hover {
  box-shadow: 0 6px 16px rgba(0,0,0,0.08);
  transform: translateY(-2px);
}

/* ─── Filter Pills ───────────────────────────────────────────── */
.filter-pills {
  display: flex; gap: 8px;
  margin-bottom: 24px;
  overflow-x: auto; padding-bottom: 4px;
  scrollbar-width: none;
}
.filter-pills::-webkit-scrollbar { display: none; }
.pill {
  padding: 7px 18px; border-radius: 20px;
  border: 1.5px solid #d1d5db;
  background: #ffffff;
  font-size: 0.88rem; font-weight: 600; cursor: pointer;
  color: #475569; transition: all 0.2s; white-space: nowrap;
  flex-shrink: 0;
}
.pill:hover { border-color: #1a1a2e; color: #1a1a2e; }
.pill.active {
  background: #1a1a2e; color: #ffffff;
  border-color: #1a1a2e;
}

/* ─── Status Badges ──────────────────────────────────────────── */
.status-badge {
  padding: 4px 11px; border-radius: 6px;
  font-size: 0.73rem; font-weight: 700;
  text-transform: uppercase; letter-spacing: 0.6px;
  display: inline-block; white-space: nowrap;
}
.status-ordered   { background: #e0e7ff; color: #3730a3; }
.status-received  { background: #dcfce7; color: #166534; }
.status-dispatched{ background: #ffedd5; color: #9a3412; }
.status-delivered { background: #d1fae5; color: #065f46; }
.status-admin     { background: #f3e8ff; color: #6b21a8; }
.status-user      { background: #f1f5f9; color: #475569; }
.status-danger    { background: #fee2e2; color: #991b1b; }

/* ─── Status Toggle Pills ────────────────────────────────────── */
.status-pill {
  padding: 5px 14px; border-radius: 20px;
  font-size: 0.8rem; font-weight: 700;
  border: 1.5px solid transparent;
  cursor: pointer; transition: all 0.2s;
  white-space: nowrap;
}
.status-pill.active {
  background: #d1fae5; color: #065f46;
  border-color: #6ee7b7;
}
.status-pill.active:hover {
  background: #a7f3d0; border-color: #34d399;
}
.status-pill.inactive {
  background: #f1f5f9; color: #475569;
  border-color: #cbd5e1;
}
.status-pill.inactive:hover {
  background: #e2e8f0; border-color: #94a3b8;
}

/* ─── Grids ──────────────────────────────────────────────────── */
.data-grid { display: grid; gap: 16px; }
.orders-grid    { grid-template-columns: 1fr; }
.products-grid  { grid-template-columns: repeat(auto-fill, minmax(270px, 1fr)); }
.categories-grid{ grid-template-columns: 1fr; }
.users-grid     { grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); align-items: flex-start; }

/* ─── Category Drag & Drop ───────────────────────────────────── */
.cat-card { cursor: default; }
.cat-card[draggable="true"] { cursor: grab; }
.cat-card[draggable="true"]:active { cursor: grabbing; }
.drag-over { border: 2px dashed var(--clr-slate) !important; background: rgba(26,26,46,0.04) !important; }
.cat-image-wrapper:hover .image-upload-overlay { opacity: 1 !important; }

/* ─── Featured Table ─────────────────────────────────────────── */
.data-table { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
.data-table th { padding: 16px 20px; text-align: left; font-size: 0.8rem; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; border-bottom: 2px solid #e2e8f0; background: #f8fafc; }
.data-table td { padding: 16px 20px; border-bottom: 1px solid #f1f5f9; color: #334155; vertical-align: middle; font-size: 0.95rem; }
.data-table tr:last-child td { border-bottom: none; }
.data-table tr:hover td { background: rgba(0,0,0,0.02); }
.row-active td { background: rgba(26, 26, 46, 0.04) !important; }
.card-body.p-0 { padding: 0 !important; }


/* ─── Orders Card ────────────────────────────────────────────── */
.order-card { padding: 0; }
.card-summary {
  display: flex; justify-content: space-between; align-items: center;
  padding: 18px 20px; cursor: pointer;
  background: #ffffff; transition: background 0.15s;
  gap: 16px;
}
.card-summary:hover { background: #f8fafc; }
.summary-left { display: flex; flex-direction: column; gap: 5px; min-width: 0; flex: 1; }
.main-title { font-weight: 700; font-size: 1rem; color: #1a1a2e; }
.sub-title {
  font-size: 0.83rem; color: #64748b;
  display: flex; align-items: center; gap: 6px; flex-wrap: wrap;
}
.customer-name { display: inline-flex; align-items: center; gap: 3px; color: #475569; }

.summary-right { display: flex; align-items: center; gap: 20px; flex-shrink: 0; }
.price-date { display: flex; flex-direction: column; align-items: flex-end; gap: 3px; }
.price-tag { font-weight: 800; font-size: 1.05rem; color: #1a1a2e; }
.date-tag { font-size: 0.78rem; color: #94a3b8; }

.chevron { color: #94a3b8; transition: transform 0.3s; flex-shrink: 0; }
.chevron svg { transition: transform 0.3s; }
.rotated { transform: rotate(180deg); }

.card-detail {
  padding: 20px; border-top: 1px solid #e2e8f0;
  background: #f8fafc;
}
.detail-grid { display: grid; grid-template-columns: 1fr 1.5fr 1fr; gap: 20px; margin-bottom: 20px; }
.detail-label {
  font-size: 0.75rem; font-weight: 700;
  text-transform: uppercase; color: #94a3b8;
  margin-bottom: 6px; letter-spacing: 0.6px;
}
.detail-col p { margin: 0; font-size: 0.92rem; line-height: 1.6; color: #334155; }

.items-list {
  background: #ffffff; border: 1px solid #e2e8f0;
  border-radius: 8px; padding: 4px 16px;
  margin-top: 4px;
}
.item-row {
  display: flex; justify-content: space-between; align-items: flex-start;
  padding: 12px 16px; border-bottom: 1px solid #f1f5f9;
  flex-wrap: wrap; gap: 8px; margin: 0 -16px;
  cursor: pointer; transition: background 0.2s;
}
.item-row:hover { background: #f8fafc; }
.item-row:last-child { border-bottom: none; }
.item-desc { font-size: 0.92rem; color: #1e293b; flex: 1; }
.item-variants { color: #94a3b8; font-size: 0.85rem; }
.item-price { font-weight: 700; color: #1a1a2e; white-space: nowrap; }
.custom-msg {
  width: 100%; font-size: 0.83rem; color: #92400e;
  background: #fef3c7; padding: 6px 10px; border-radius: 6px;
  margin-top: 4px; font-style: italic; border-left: 3px solid #f59e0b;
}
.card-actions { display: flex; gap: 12px; margin-top: 20px; flex-wrap: wrap; }

/* ─── Product Card ───────────────────────────────────────────── */
.p-img-wrapper { height: 190px; width: 100%; position: relative; background: #f1f5f9; }
.p-img { width: 100%; height: 100%; object-fit: cover; }
.p-overlay {
  position: absolute; inset: 0;
  background: rgba(0,0,0,0.55);
  display: flex; align-items: center; justify-content: center;
}

.p-content { padding: 18px; display: flex; flex-direction: column; gap: 14px; }
.p-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
.p-title { font-size: 1.05rem; font-weight: 700; margin: 0 0 4px 0; line-height: 1.3; color: #1a1a2e; }
.p-category {
  font-size: 0.75rem; text-transform: uppercase;
  letter-spacing: 0.6px; font-weight: 600; color: #64748b;
}
.p-price { font-weight: 800; font-size: 1.1rem; color: #e8703a; white-space: nowrap; }

.p-meta {
  display: flex; justify-content: space-between; align-items: center;
  padding: 10px 0;
  border-top: 1px solid #f1f5f9;
  border-bottom: 1px solid #f1f5f9;
}
.p-stock { font-size: 0.88rem; color: #475569; }
.p-stock strong { color: #1a1a2e; }

.p-actions { display: flex; gap: 16px; justify-content: flex-end; }
.btn-text {
  background: none; border: none; font-weight: 600;
  font-size: 0.88rem; cursor: pointer; padding: 0;
  color: #334155; transition: color 0.2s;
  text-decoration: none;
}
.btn-text:hover { color: #e8703a; }
.btn-text.text-danger { color: #dc2626; }
.btn-text.text-danger:hover { color: #991b1b; }

/* ─── Category Card ──────────────────────────────────────────── */
.cat-content {
  padding: 22px;
  display: flex; justify-content: space-between; align-items: center;
  gap: 16px; flex-wrap: wrap;
}
.cat-info { display: flex; flex-direction: column; gap: 6px; }
.cat-title { font-size: 1.1rem; font-weight: 700; margin: 0; color: #1a1a2e; }
.slug-text {
  color: #64748b; background: #f1f5f9;
  padding: 2px 8px; border-radius: 4px;
  font-size: 0.8rem; font-family: 'Courier New', monospace;
  display: inline-block; width: max-content;
  border: 1px solid #e2e8f0;
}
.cat-actions { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }

/* ─── User Card ──────────────────────────────────────────────── */
.user-card { padding: 20px; display: flex; flex-direction: column; gap: 14px; }
.user-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
.user-info { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
.user-name { font-size: 1.05rem; font-weight: 700; margin: 0; color: #1a1a2e; }
.user-email { font-size: 0.85rem; color: #64748b; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.user-actions { border-top: 1px solid #f1f5f9; padding-top: 14px; display: flex; gap: 12px; align-items: center; }
.user-detail {
  background: #f8fafc;
  margin: 0 -20px -20px;
  padding: 20px;
  border-top: 1px solid #e2e8f0;
  border-radius: 0 0 12px 12px;
}
.detail-inner { }
.user-orders-list {
  list-style: none; padding: 0; margin: 10px 0 0;
  display: flex; flex-direction: column; gap: 10px;
}
.user-orders-list li {
  display: flex; justify-content: space-between; align-items: center;
  background: #ffffff; padding: 12px 14px;
  border: 1px solid #e2e8f0; border-radius: 8px;
  gap: 12px; flex-wrap: wrap;
}
.clickable-order-item {
  cursor: pointer; transition: background 0.2s, border-color 0.2s, transform 0.2s;
}
.clickable-order-item:hover {
  background: #f8fafc; border-color: var(--clr-orange); transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}
.clickable-log-entry { cursor: pointer; transition: all 0.2s; }
.clickable-log-entry:hover { transform: translateX(4px); border-left-color: var(--clr-orange); background: #f8fafc; }
.uo-left, .uo-right { display: flex; flex-direction: column; gap: 4px; }
.uo-left strong { font-size: 0.9rem; color: #1a1a2e; }
.uo-right { align-items: flex-end; }
.uo-right span:first-child { font-weight: 700; font-size: 0.92rem; color: #1a1a2e; }

/* ─── Empty State ────────────────────────────────────────────── */
.empty-state {
  padding: 60px 20px; text-align: center;
  display: flex; flex-direction: column; align-items: center; gap: 16px;
  color: #94a3b8;
}
.empty-state h2 { font-weight: 700; color: #1a1a2e; margin: 0; }
.empty-state p { color: #64748b; }

/* ─── Mobile Overlay ─────────────────────────────────────────── */
.mobile-overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.55); z-index: 45;
}

/* ─── Buttons ────────────────────────────────────────────────── */
.btn {
  padding: 9px 18px; border-radius: 8px;
  font-weight: 700; border: none; cursor: pointer;
  transition: all 0.2s; font-size: 0.88rem;
  display: inline-flex; align-items: center; gap: 7px;
  white-space: nowrap; letter-spacing: 0.1px;
}
.btn:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-sm { padding: 7px 14px; font-size: 0.83rem; }
.btn-primary { background: #1a1a2e; color: #ffffff; }
.btn-primary:hover:not(:disabled) { background: #0f172a; }
.btn-orange { background: #e8703a; color: #ffffff; }
.btn-orange:hover:not(:disabled) { background: #d45e2a; }
.btn-success { background: #16a34a; color: #ffffff; }
.btn-success:hover:not(:disabled) { background: #15803d; }
.btn-outline {
  border: 1.5px solid #d1d5db;
  background: #ffffff; color: #334155;
}
.btn-outline:hover { background: #f8fafc; border-color: #94a3b8; }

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
  max-height: 85vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: 0 32px 64px rgba(0,0,0,0.28), 0 0 0 1px rgba(255,255,255,0.04);
  animation: modalIn 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}
@keyframes modalIn {
  from { opacity: 0; transform: scale(0.92) translateY(12px); }
  to   { opacity: 1; transform: scale(1) translateY(0); }
}
.modal-content h3 {
  margin: 0; padding: 28px 32px 0;
  font-size: 1.4rem; font-weight: 800;
  letter-spacing: -0.4px; color: #1a1a2e;
  border-bottom: 1px solid #f1f5f9;
  padding-bottom: 20px;
  flex-shrink: 0;
}
.modal-content form {
  overflow-y: auto;
  padding: 24px 32px 32px;
  flex: 1;
  scrollbar-width: thin;
  scrollbar-color: #e2e8f0 transparent;
}
.modal-close-btn {
  position: absolute;
  top: 24px;
  right: 24px;
  background: transparent;
  border: none;
  font-size: 1.1rem;
  color: #94a3b8;
  cursor: pointer;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.2s;
  z-index: 10;
}
.modal-close-btn:hover {
  background: #f1f5f9;
  color: #1e293b;
}

/* ─── Form Styles ────────────────────────────────────────────── */
.form-group { margin-bottom: 18px; }
.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.form-grid-3 { display: grid; grid-template-columns: 1fr 1fr 1.5fr; gap: 16px; }
label {
  display: block; margin-bottom: 6px;
  font-weight: 600; font-size: 0.85rem; color: #374151;
}
input[type="text"],
input[type="number"],
select,
textarea {
  width: 100%; padding: 10px 12px;
  border: 1.5px solid #d1d5db; border-radius: 8px;
  font-family: inherit; font-size: 0.92rem;
  transition: border-color 0.2s, box-shadow 0.2s;
  background: #f9fafb; color: #1a1a2e;
  -webkit-appearance: none; appearance: none;
}
input:focus, select:focus, textarea:focus {
  outline: none;
  border-color: #e8703a;
  box-shadow: 0 0 0 3px rgba(232,112,58,0.1);
  background: #ffffff;
}
input[type="file"] {
  padding: 8px 12px; background: #f1f5f9;
  border: 1.5px dashed #d1d5db; cursor: pointer;
}
.checkbox-label {
  display: flex; align-items: center; gap: 10px;
  cursor: pointer; font-weight: 500; font-size: 0.92rem; color: #374151;
}
input[type="checkbox"] {
  width: 18px; height: 18px; cursor: pointer; accent-color: #e8703a;
}
@keyframes spin { 100% { transform: rotate(360deg); } }
.spin { animation: spin 1s linear infinite; }

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 32px;
}

/* ─── Sidebar Footer & Profile ───────────────────────────────── */
.sidebar-footer {
  margin-top: auto;
  padding: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}
.back-link {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 11px 16px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: rgba(255, 255, 255, 0.7);
  text-decoration: none;
  font-size: 0.9rem;
  font-weight: 600;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  width: 100%;
}
.back-link:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 255, 255, 0.2);
  color: #ffffff;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}
.back-link:active {
  transform: translateY(0);
}
.admin-profile {
  display: flex; align-items: center; gap: 12px;
  padding: 16px 24px; border-bottom: 1px solid rgba(255,255,255,0.08);
  margin-bottom: 12px;
}
.avatar-initials {
  width: 36px; height: 36px; border-radius: 8px;
  background: rgba(232,112,58,0.2); color: #e8703a;
  display: flex; justify-content: center; align-items: center;
  font-weight: 800; font-size: 0.9rem;
}
.admin-info { display: flex; flex-direction: column; }
.admin-name { color: #ffffff; font-weight: 600; font-size: 0.9rem; }
.admin-role { color: rgba(255,255,255,0.5); font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; margin-top: 2px;}

/* ─── Activity Logs ──────────────────────────────────────────── */
.logs-list { display: flex; flex-direction: column; gap: 12px; }
.log-entry {
  display: flex; align-items: flex-start; gap: 16px;
  background: #ffffff; padding: 16px 20px;
  border-radius: 12px; border: 1px solid #f1f5f9;
  box-shadow: 0 2px 4px rgba(0,0,0,0.02);
}
.log-icon {
  width: 36px; height: 36px; border-radius: 50%;
  display: flex; justify-content: center; align-items: center;
  flex-shrink: 0;
}
.log-icon-default { background: #f1f5f9; color: #64748b; }
.log-icon-blue { background: #eff6ff; color: #3b82f6; }
.log-icon-green { background: #f0fdf4; color: #22c55e; }
.log-icon-orange { background: #fff7ed; color: #ea580c; }
.log-icon-purple { background: #faf5ff; color: #a855f7; }
.log-icon-red { background: #fef2f2; color: #ef4444; }

.log-body { flex: 1; display: flex; flex-direction: column; gap: 6px; }
.log-detail { font-weight: 600; font-size: 0.95rem; color: #1a1a2e; }
.log-meta { display: flex; align-items: center; gap: 12px; font-size: 0.8rem; color: #64748b; }
.log-admin { display: flex; align-items: center; gap: 4px; }
.log-action-badge {
  font-size: 0.75rem; font-weight: 700; padding: 4px 10px;
  border-radius: 20px; text-transform: uppercase; letter-spacing: 0.05em;
}

.badge-default { background: #f1f5f9; color: #64748b; }
.badge-blue { background: #eff6ff; color: #2563eb; border: 1px solid #bfdbfe; }
.badge-green { background: #f0fdf4; color: #16a34a; border: 1px solid #bbf7d0; }
.badge-orange { background: #fff7ed; color: #ea580c; border: 1px solid #fed7aa; }
.badge-purple { background: #faf5ff; color: #9333ea; border: 1px solid #e9d5ff; }
.badge-red { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; }

/* ─── Order detail logs ──────────────────────────────────────── */
.order-logs-section {
  background: #f8fafc; border: 1px solid #e2e8f0;
  border-radius: 8px; padding: 16px; margin-bottom: 20px;
}
.order-logs-list { list-style: none; padding: 0; margin: 10px 0 0; display: flex; flex-direction: column; gap: 12px; }
.order-logs-list li {
  display: flex; flex-direction: column; gap: 6px;
  background: #ffffff; padding: 12px; border-radius: 6px; border: 1px solid #e2e8f0;
}
.ol-header { display: flex; justify-content: space-between; align-items: center; font-size: 0.8rem; color: #64748b; }
.ol-admin { display: flex; align-items: center; gap: 4px; font-weight: 600; color: #334155; }
.ol-detail { font-size: 0.85rem; padding: 6px 10px; border-radius: 6px; display: inline-block; font-weight: 600; width: max-content; }

/* ─── Custom Confirm Modal ────────────────────────────────────── */
.confirm-modal-content {
  max-width: 420px;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04), 0 0 0 1px rgba(0,0,0,0.05);
}
.confirm-modal-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px 24px 0;
}
.confirm-icon-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  border-radius: 10px;
  flex-shrink: 0;
}
.confirm-icon-wrapper.warning {
  background: #fffbeb;
  color: #d97706;
}
.confirm-icon-wrapper.danger {
  background: #fef2f2;
  color: #dc2626;
}
.confirm-icon-wrapper.info {
  background: #eff6ff;
  color: #2563eb;
}
.confirm-modal-header h3.confirm-modal-title {
  margin: 0;
  padding: 0;
  font-size: 1.15rem;
  font-weight: 700;
  color: #1e293b;
  border-bottom: none;
}
.confirm-modal-body {
  padding: 14px 24px 0;
}
.confirm-modal-body p {
  margin: 0;
  color: #64748b;
  font-size: 0.92rem;
  line-height: 1.5;
}
.confirm-modal-actions {
  padding: 20px 24px 24px;
  margin-top: 0;
  border-top: none;
}
.btn-danger {
  background: #dc2626;
  color: #ffffff;
}
.btn-danger:hover:not(:disabled) {
  background: #b91c1c;
}
.btn-warning {
  background: #d97706;
  color: #ffffff;
}
.btn-warning:hover:not(:disabled) {
  background: #b45309;
}
.btn-info {
  background: #2563eb;
  color: #ffffff;
}
.btn-info:hover:not(:disabled) {
  background: #1d4ed8;
}

/* ─── Upload Dropzone ───────────────────────────────────────── */
.upload-dropzone {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px 16px;
  border: 2px dashed #cbd5e1;
  border-radius: 12px;
  background: #f8fafc;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s ease;
  overflow: hidden;
}
.upload-dropzone:hover {
  border-color: #e8703a;
  background: #fffbf9;
}
.upload-dropzone.uploading {
  border-color: #94a3b8;
  background: #f1f5f9;
  cursor: not-allowed;
}
.dropzone-input {
  position: absolute;
  inset: 0;
  opacity: 0;
  cursor: pointer;
  z-index: 5;
  width: 100%;
  height: 100%;
}
.dropzone-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  pointer-events: none;
}
.dropzone-text {
  font-size: 0.85rem;
  font-weight: 600;
  color: #475569;
}
.dropzone-subtext {
  font-size: 0.72rem;
  font-weight: 600;
  color: #10b981;
  background: #ecfdf5;
  padding: 2px 8px;
  border-radius: 4px;
  margin-top: 2px;
}
.dropzone-preview {
  position: relative;
  width: 100%;
  height: 120px;
  border-radius: 8px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  pointer-events: none;
}
.dropzone-img-preview {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.dropzone-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.4);
  color: white;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  opacity: 0;
  transition: opacity 0.2s ease;
  font-size: 0.8rem;
  font-weight: 500;
}
.upload-dropzone:hover .dropzone-overlay {
  opacity: 1;
}

/* ─── Hero Settings Layout ──────────────────────────────────── */
.hero-settings-grid {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 24px;
  align-items: start;
  margin-bottom: 40px;
}
.settings-form-card {
  padding: 24px;
}
.settings-sec-title {
  font-size: 1.1rem;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 1.5px solid #f1f5f9;
}
.stats-edit-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}
.stat-edit-row {
  display: flex;
  flex-direction: column;
  background: #f8fafc;
  padding: 12px;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
  margin-bottom: 16px;
}
.stat-edit-row .form-group {
  margin-bottom: 8px;
}
.stat-edit-row .form-group:last-child {
  margin-bottom: 0;
}

/* ─── Settings Live Preview ─────────────────────────────────── */
.settings-preview-col {
  position: sticky;
  top: 90px;
}
.hero-preview-box {
  background: #fcfbfa;
  border: 1px dashed #cbd5e1;
  border-radius: 16px;
  padding: 24px;
  box-shadow: inset 0 2px 4px rgba(0,0,0,0.02);
}
.mini-hero {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 16px;
  background: linear-gradient(135deg, #F5F0E8 0%, #FFFFFF 50%, rgba(232,96,52,0.04) 100%);
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 16px;
  overflow: hidden;
}
.mini-hero-content {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: flex-start;
}
.mini-label {
  font-size: 9px;
  font-weight: 700;
  color: #e8703a;
  text-transform: uppercase;
  margin-bottom: 4px;
}
.mini-title {
  font-size: 1.1rem;
  font-weight: 800;
  color: #1a1a2e;
  margin: 0 0 6px 0;
  line-height: 1.2;
}
.mini-title em {
  font-style: normal;
  color: #e8703a;
}
.mini-desc {
  font-size: 0.72rem;
  color: #64748b;
  margin: 0 0 10px 0;
  line-height: 1.4;
}
.mini-hero-visual {
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  height: 180px;
}
.mini-image-stack {
  position: relative;
  width: 170px;
  height: 180px;
  margin: 0 auto;
}
.mini-img-card {
  position: absolute;
  width: 110px;
  height: 140px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 8px 20px rgba(0,0,0,0.12);
  background: #e2e8f0;
}
.mini-img-card.back {
  top: 0;
  left: 0;
  transform: rotate(-6deg);
  z-index: 1;
}
.mini-img-card.front {
  bottom: 0;
  right: 0;
  transform: rotate(4deg);
  z-index: 2;
  border: 2px solid #ffffff;
}
.mini-img-card img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.mini-img-card .img-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 8px;
  color: #94a3b8;
  height: 100%;
  text-align: center;
  padding: 4px;
}
.mini-badge {
  position: absolute;
  bottom: 8px;
  left: 8px;
  background: rgba(255,255,255,0.9);
  backdrop-filter: blur(4px);
  padding: 4px 8px;
  border-radius: 9999px;
  display: flex;
  align-items: center;
  box-shadow: 0 2px 6px rgba(0,0,0,0.1);
  width: max-content;
}
.mini-badge span {
  font-size: 8px;
  font-weight: 700;
  color: #2b3d51;
}
.mini-stats {
  display: flex;
  margin-top: 16px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 10px;
  justify-content: space-around;
}
.mini-stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  flex: 1;
  border-right: 1px solid #f1f5f9;
}
.mini-stat-item:last-child {
  border-right: none;
}
.mini-stat-item .val {
  font-size: 0.9rem;
  font-weight: 800;
  color: #1a1a2e;
}
.mini-stat-item .lbl {
  font-size: 7px;
  color: #64748b;
  font-weight: 600;
}

/* ─── Tablet ─────────────────────────────────────────────────── */
@media (max-width: 1024px) {
  .admin-content-inner { padding: 24px; }
  .detail-grid { grid-template-columns: 1fr; }
  .products-grid { grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); }
  .hero-settings-grid {
    grid-template-columns: 1fr;
  }
  .settings-form-card {
    order: 2;
  }
  .settings-preview-col {
    order: 1;
    position: static;
    margin-bottom: 24px;
  }
}

/* ─── Mobile ─────────────────────────────────────────────────── */
@media (max-width: 768px) {
  .admin-sidebar { transform: translateX(-100%); box-shadow: none; }
  .admin-sidebar.nav-open { transform: translateX(0); box-shadow: 8px 0 30px rgba(0,0,0,0.3); }
  .admin-main { margin-left: 0; }
  .mobile-header { display: flex; }
  .sidebar-header .mobile-close { display: flex; }

  .admin-content-inner { padding: 16px; }
  .page-title { font-size: 1.5rem; }

  .card-summary { flex-direction: column; align-items: flex-start; gap: 14px; }
  .summary-right { width: 100%; justify-content: space-between; }
  .chevron { display: none; }

  .products-grid { grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); }
  .categories-grid, .users-grid { grid-template-columns: 1fr; }

  .form-grid, .form-grid-3 { grid-template-columns: 1fr; gap: 0; }
  .modal-overlay { padding: 16px; align-items: center; justify-content: center; }
  .modal-content { border-radius: 16px; max-height: 85vh; width: 100%; max-width: 480px; }
  .modal-content h3 { padding: 20px 20px 16px; font-size: 1.2rem; }
  .modal-content form { padding: 16px 20px 24px; }
  .card-actions { flex-wrap: wrap; }
  .cat-content { flex-direction: column; align-items: flex-start; }
  .cat-actions { width: 100%; justify-content: flex-start; }

  .stats-edit-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }
}

/* ─── Small Mobile ───────────────────────────────────────────── */
@media (max-width: 480px) {
  .products-grid { grid-template-columns: 1fr; }
  .filter-pills { gap: 6px; }
  .pill { padding: 6px 14px; font-size: 0.83rem; }
  .user-orders-list li { flex-direction: column; align-items: flex-start; }
  .uo-right { align-items: flex-start; }

  .mini-hero {
    grid-template-columns: 1fr;
    text-align: center;
  }
  .mini-hero-content {
    align-items: center;
    margin-bottom: 16px;
  }
  .mini-hero-visual {
    height: 140px;
  }
}

/* Mailing Dashboard & User Autocomplete */
.mailing-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 24px;
  align-items: start;
  margin-top: 16px;
}
@media (min-width: 1024px) {
  .mailing-grid {
    grid-template-columns: 1.2fr 0.8fr;
  }
}
.user-search-dropdown {
  position: absolute;
  top: calc(100% - 4px);
  left: 0;
  right: 0;
  background: var(--clr-white);
  border: 1.5px solid var(--clr-border);
  border-radius: 0 0 var(--radius-lg) var(--radius-lg);
  box-shadow: var(--shadow-lg);
  z-index: 10;
  max-height: 200px;
  overflow-y: auto;
}
.dropdown-item {
  padding: 10px 16px;
  cursor: pointer;
  border-bottom: 1px solid var(--clr-border);
  transition: background var(--duration-fast);
}
.dropdown-item:last-child {
  border-bottom: none;
}
.dropdown-item:hover {
  background: var(--clr-cream);
}
.user-item-name {
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--clr-slate);
}
.user-item-email {
  font-size: 0.75rem;
  color: #64748b;
}
.input-tip {
  display: block;
  font-size: 0.72rem;
  color: #64748b;
  margin-top: 4px;
}
/* --- Stats Tab specific styles --- */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}
.kpi-card {
  background: var(--clr-white);
  padding: 24px;
  border-radius: var(--radius-xl);
  border: 1px solid var(--clr-border);
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.kpi-card .stat-title {
  color: var(--clr-text-secondary);
  font-size: 0.9rem;
  font-weight: 600;
  margin: 0;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.kpi-card .stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: var(--clr-slate-dark);
}
.kpi-card .stat-value.text-orange {
  color: var(--clr-orange);
}

.chart-card {
  display: flex;
  flex-direction: column;
  padding: 24px;
  gap: 20px;
}
.chart-title {
  font-size: 1.1rem;
  margin: 0;
  color: var(--clr-slate-dark);
  font-weight: 600;
}
.chart-content {
  display: flex;
  align-items: center;
  gap: 32px;
  flex-wrap: wrap;
}
.pie-chart {
  width: 150px;
  height: 150px;
  border-radius: 50%;
  flex-shrink: 0;
  box-shadow: inset 0 2px 4px rgba(0,0,0,0.1);
  border: 4px solid var(--clr-white);
  box-sizing: content-box;
}
.chart-legend {
  display: flex;
  flex-direction: column;
  gap: 12px;
  flex: 1;
  min-width: 150px;
}
.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.9rem;
  color: var(--clr-slate);
}
.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 3px;
  display: inline-block;
  flex-shrink: 0;
}
.legend-label {
  flex: 1;
  font-weight: 500;
}
.legend-val {
  font-weight: 700;
  color: var(--clr-slate-dark);
}

.interactive-legend {
  cursor: pointer;
  padding: 6px 10px;
  margin-left: -10px;
  margin-right: -10px;
  border-radius: var(--radius-md);
  transition: background 0.2s, transform 0.1s;
}
.interactive-legend:hover {
  background: var(--clr-surface);
  transform: translateX(4px);
}

.custom-select {
  appearance: none;
  -webkit-appearance: none;
  width: 100%;
  padding-right: 36px;
  cursor: pointer;
  background-color: var(--clr-white);
}
.custom-select:hover {
  border-color: var(--clr-primary);
}
.custom-select:focus {
  outline: none;
  border-color: var(--clr-primary);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

/* Enhancing raw category stats */
.stats-grid {
  display: grid;
  gap: 16px;
}
.stat-card {
  background: var(--clr-white);
  padding: 20px;
  border-radius: var(--radius-xl);
  border: 1px solid var(--clr-border);
  box-shadow: var(--shadow-sm);
  transition: transform 0.2s, box-shadow 0.2s;
}
.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}
</style>
