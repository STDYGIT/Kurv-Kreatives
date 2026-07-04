# <img src="logo.png" alt="Kurv Kreatives" width="40" valign="middle"> Kurv Kreatives — Custom E-Commerce Platform

**Live Website:** [kurvkreatives.in](https://kurvkreatives.in)

Welcome to **Kurv Kreatives** — a premium, full-stack e-commerce platform and administrative portal designed for hand-painted custom sneakers, bespoke canvas art, and custom streetwear.

This repository contains both the frontend single-page application (Vue 3, Vite, Pinia) and the backend REST API (Flask, PostgreSQL, SQLAlchemy).

---

## 🚀 Tech Stack

### Frontend
*   **Framework:** Vue 3 (Composition API, `<script setup>`)
*   **Build Tool:** Vite
*   **State Management:** Pinia
*   **Router:** Vue Router
*   **Authentication:** Clerk (Vue SDK)
*   **Icon Library:** Lucide Vue Next
*   **Styling:** Vanilla CSS (premium, responsive layouts with custom transitions & CSS variables)

### Backend
*   **Framework:** Flask (Python)
*   **Database:** PostgreSQL (Hosted on Neon DB)
*   **ORM:** Flask-SQLAlchemy (with Flask-Migrate)
*   **Auth Verification:** Clerk JWT token validation
*   **Image Storage:** Cloudinary (SDK integration)
*   **Email Notifications:** Resend API

---

## ✨ Features

### Storefront & Customer Experience
*   **Bespoke Catalog:** Interactive collection layout showcasing categories like Footwear, Apparel, Fine Art, Accessories, and custom commissions.
*   **Bespoke Order Customization:** Shoppers can specify custom size, color attributes, and add a personalized commission message directly to any item in their cart.
*   **Secure Clerk Auth:** Seamless authentication for profiles, address book management, and order history.
*   **Order Confirmation & Tracking:** Interactive tracking notifications sent via styled HTML email templates.
    *   *COD Orders:* Instructs customers about the exact amount to be paid to the delivery partner on arrival.
    *   *Prepaid Orders:* Displays itemized product invoice summaries.
*   **Product Reviews:** Verified customer reviews with optional image uploads to Cloudinary.

### Administrative Control Panel (`/admin`)
*   **Order Management:** Real-time stream of incoming orders. Support for confirming orders, changing status (Received, Confirmed, Dispatched, Delivered), and adding shipping carrier tracking numbers.
*   **Inventory Manager:** Add/edit products, stock, category tags, manage galleries, and instantly select which photo is the primary storefront thumbnail.
*   **Category Editor:** Edit and structure classifications dynamically.
*   **User Management:** Audit registered customer accounts and promote or demote users to/from admin roles.
*   **Hero Section Settings:** Adjust the landing banner subtitle, two-line title highlight, description, action buttons, badge, stats counters, and drag-and-drop front/back artwork cards with live visual mockup synchronization.
*   **Mailing Settings:** Manage multiple admin emails configured to receive order notifications, and send rich HTML announcements or updates directly to customers.
*   **Audit Logging:** Internal audit trail tracking admin modifications (promotions, status updates, settings overrides).

---

## 📁 Repository Structure

```
kush/
├── frontend/                  # Vue 3 SPA
│   ├── src/
│   │   ├── assets/            # Design tokens & global stylesheet (style.css)
│   │   ├── components/        # Reusable UI elements (Header, Footer, etc.)
│   │   ├── stores/            # Pinia state stores (store.js)
│   │   ├── views/             # View pages (Home, Catalog, AdminDashboard, etc.)
│   │   ├── App.vue            # App shell & sync logic
│   │   └── main.js            # Initializer & Clerk plugin configuration
│   ├── package.json
│   └── vite.config.js
├── backend/                   # Python Flask API
│   ├── routes/                # Blueprint routes (products, categories, orders, users, reviews, settings)
│   ├── services/              # Cloudinary & Resend email helpers
│   ├── models.py              # SQLAlchemy DB models & dict schemas
│   ├── auth.py                # Clerk JWT decode & permission decorators
│   ├── app.py                 # Flask entrypoint, CORS setup & error handlers
│   ├── config.py              # Environment configuration loader
│   ├── init_db.py             # Database table initialization script
│   └── requirements.txt
└── README.md
```

---

## 🛠️ Local Installation & Development

### 1. Prerequisites
*   Node.js (v18+)
*   Python (v3.9+)
*   PostgreSQL database (local or Neon DB)

### 2. Backend Setup
1.  Navigate to the backend directory:
    ```bash
    cd backend
    ```
2.  Create a virtual environment and activate it:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
3.  Install the dependencies:
    ```bash
    pip install -r requirements.txt
    ```
4.  Configure your environment. Copy `.env.example` to `.env` and fill in your keys:
    ```bash
    cp .env.example .env
    ```
    Required keys:
    *   `DATABASE_URL` (Neon PostgreSQL)
    *   `CLERK_SECRET_KEY` & `CLERK_PUBLISHABLE_KEY` (Clerk Auth dashboard)
    *   `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`
    *   `RESEND_API_KEY` (Resend Email API)
5.  Initialize the database tables:
    ```bash
    python init_db.py
    ```
6.  Start the Flask API server:
    ```bash
    python app.py
    ```
    The server will run on `http://localhost:5001`.

### 3. Frontend Setup
1.  Navigate to the frontend directory:
    ```bash
    cd ../frontend
    ```
2.  Install packages:
    ```bash
    npm install
    ```
3.  Configure your environment. Create a `.env` file at the root of the `frontend` folder:
    ```env
    VITE_API_BASE_URL=http://localhost:5001
    VITE_CLERK_PUBLISHABLE_KEY=your_clerk_publishable_key
    ```
4.  Launch the development server:
    ```bash
    npm run dev
    ```
    The frontend will run on `http://localhost:5173`.

---

## 🔒 Authentication & Permissions

The API uses Clerk for security.
*   **Public:** Storefront catalog browsing, product details, reviews, and placing orders.
*   **User (🔒 Auth):** Profile updates, address book management, order history, and submitting product reviews. Requires Clerk JWT in the `Authorization` header.
*   **Admin (🔒 Admin):** Complete control panel capabilities. Requires `is_admin = True` flag on the synchronized DB user model.

> 💡 **Dev Tip:** For previewing/testing the admin UI locally without Clerk authentication, append `?mock_admin=true` to the admin route (e.g., `http://localhost:5173/admin?mock_admin=true`). The client-side dashboard will bypass the authorization check for UI inspection.

---

## 📚 API Reference

A complete REST API documentation detailing endpoints, request payloads, response codes, and curl commands is available in the local `api_docs.md` file (which is ignored by Git to keep configuration private).

---

## 🌐 Git Deployment & Production Hosting

This project is fully prepared for continuous integration and automated deployment:

### 1. Backend on AWS (EC2 & Docker via GitHub Actions)
The backend is dockerized and deployed automatically to an AWS EC2 instance using GitHub Actions.

1.  **Local Changes**: Push changes in the `backend/` directory to the `main` branch.
2.  **CI/CD Pipeline**: GitHub Actions catches the push, builds a production Docker image, pushes it to Docker Hub, and SSHs into your AWS EC2 instance.
3.  **Docker Run**: On the EC2 instance, the script pulls the latest image and starts the container on port `5001`.
4.  **Reverse Proxy**: Nginx listens on port `80` (HTTP) / `443` (HTTPS with SSL via Certbot) for the subdomain `api.kurvkreatives.in` and proxies requests internally to port `5001`.
5.  **Environment Variables**: All production environment variables are stored securely in your GitHub repository's **Secrets (Environment: production)** and are injected into the Docker container dynamically at runtime.

### 2. Frontend on Netlify
The frontend is configured with `netlify.toml` for automatic building and SPA routing redirects:
1.  Go to the **Netlify Dashboard**, click **Add new site > Import from Git**.
2.  Select your GitHub repository.
3.  Configure the build settings:
    *   **Base directory:** `frontend`
    *   **Build command:** `npm run build`
    *   **Publish directory:** `dist`
4.  Under **Site Configuration > Environment Variables**, add your production variables:
    *   `VITE_API_BASE_URL` (Set to your subdomain URL: `https://api.kurvkreatives.in`)
    *   `VITE_CLERK_PUBLISHABLE_KEY` (Your Production Clerk Publishable Key)
5.  Click **Deploy site**. Netlify will build the SPA and route all links to `index.html` automatically.

