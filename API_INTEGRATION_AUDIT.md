# TechBazaar E-Commerce — Complete API Integration Audit

**Audit Date:** 2026-12-07  
**Frontend Deployment Mode:** Frontend-only on Vercel (`VITE_API_BASE_URL` configurable; placeholder `https://techbazaar-backend.onrender.com/api/` until Render backend is deployed)  
**Backend Stack:** Django 6.1 + Django REST Framework + SimpleJWT + PostgreSQL (tested locally on in-memory SQLite and seeded SQLite DB; local PostgreSQL binaries were blocked by host App Control policy, and Render/PostgreSQL deployment is deferred to the next phase)  
**Payment Gateway Status:** Intentionally unconnected (no live Razorpay/Stripe credentials or real transactions enabled)

---

## 1. Executive Summary & Counts

> **Counting methodology:** Counts are based on the **105 URL route patterns** defined across `backend/config/urls.py` and all 12 Django apps (`accounts`, `brands`, `cart`, `categories`, `coupons`, `dashboard`, `inventory`, `orders`, `payments`, `products`, `reviews`, `wishlist`), excluding Django's built-in `/admin/` site.

| Metric | Count | Notes |
| :--- | ---: | :--- |
| **Total API Routes Identified** | **105** | Across `config` (2) + 12 domain apps (103) |
| **APIs Connected in Frontend** | **95** | Wired in React components/contexts via `frontend/src/api/axios.js` |
| **APIs Tested (Unit + E2E + Live HTTP)** | **100** | Verified via Django `APITestCase` (23 suites), `test_e2e_upgrade.py` (7 suites), and live HTTP audit (78 requests) |
| **APIs Partially Connected / Conditional** | **7** | Wired in frontend & backend, but gated by external credentials (Google OAuth, SMTP) or persistent cloud media storage |
| **APIs Not Connected in Frontend** | **10** | 2 health probes, 5 unused admin/document routes, 3 Razorpay payment routes (intentionally excluded) |
| **APIs Requiring External Credentials** | **8** | Google OAuth (3), SMTP password reset (2), Razorpay gateway/webhook (3) |
| **APIs Requiring Backend Deployment (Render)** | **105** | All backend endpoints require Render deployment before Vercel frontend can reach live data |
| **APIs Requiring Database Configuration (PostgreSQL)** | **103** | All data-backed endpoints (all except `/api/accounts/google/config/` static fallback and `/` probe, though `/api/health/` runs `SELECT 1`) |
| **APIs Requiring Third-Party Services** | **11** | Google Identity (3), SMTP Email Provider (2 + notification emails), Razorpay/Stripe (3), Cloud Media Storage S3/Cloudinary (3 upload endpoints) |
| **Broken or Failing API Endpoints** | **0** | 0 unexpected failures in local SQLite/HTTP testing; note that `/api/accounts/google/`, `/api/accounts/password-reset/`, and `/api/payments/razorpay/*` intentionally return `503 Service Unavailable` until external credentials are configured |

---

## 2. Deployment & Environment Dependencies

1. **Pending Backend Deployment (Render):** All 95 frontend-connected APIs currently target `VITE_API_BASE_URL` (defaulting in production to the documented placeholder `https://techbazaar-backend.onrender.com/api/`). Until the Django backend is deployed on Render, the Vercel frontend loads cleanly without crashing and displays a live-backend-pending notice where catalog data is required.
2. **Pending Production Database (PostgreSQL):** `backend/config/settings.py` is configured for PostgreSQL via `DATABASE_URL` (or `DB_NAME`/`DB_USER`/`DB_PASSWORD`/`DB_HOST`/`DB_PORT`). Production migrations and `seed_ecommerce_data` must run on Render PostgreSQL.
3. **External Credentials & Third-Party Services:**
   - **Google Identity OAuth 2.0:** `GOOGLE_OAUTH_CLIENT_ID` (backend env or Store Settings).
   - **Outbound SMTP Email:** `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `DEFAULT_FROM_EMAIL`.
   - **Cloud Media Storage (Recommended for Render ephemeral disk):** AWS S3 or Cloudinary for `ProductImage.image_file`, `Category.image_file`, `Brand.logo_file`, and `HomepageBanner.image_file`.
   - **Payment Gateways (Future Phase — Intentionally Excluded):** `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`, `STRIPE_SECRET_KEY`.

---

## 3. Complete Endpoint-by-Endpoint Audit

### 3.1 System & Health (`config/urls.py` — 2 routes)

| API Name | Endpoint | Method | Frontend Integration | Backend Implementation | Testing Status | Pending Work | Required Config / Credentials | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Root Health Check | `/` | `GET` | Not Connected (Infra only) | Implemented | Tested (`200` via Django test) | Deploy on Render | PostgreSQL `DATABASE_URL` | Low |
| API Health Check | `/api/health/` | `GET` | Not Connected (Render `healthCheckPath`) | Implemented | Tested (`200 OK` live HTTP) | Deploy on Render | PostgreSQL `DATABASE_URL` | High |

### 3.2 Authentication, Profile, Addresses & RBAC (`/api/accounts/` — 17 routes)

| API Name | Endpoint | Method | Frontend Integration | Backend Implementation | Testing Status | Pending Work | Required Config / Credentials | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| User Registration | `/api/accounts/register/` | `POST` | Connected (`RegisterPage.jsx`) | Implemented | Tested (`201` HTTP & unit) | Deploy Render + PostgreSQL | `DJANGO_SECRET_KEY`, DB | High |
| JWT Login | `/api/accounts/login/` | `POST` | Connected (`LoginPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | `DJANGO_SECRET_KEY`, DB | High |
| JWT Token Refresh | `/api/accounts/refresh/` | `POST` | Connected (`axios.js` interceptor) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | `DJANGO_SECRET_KEY`, DB | High |
| Logout | `/api/accounts/logout/` | `POST` | Connected (`AuthContext.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | Medium |
| Google OAuth Config | `/api/accounts/google/config/` | `GET` | Connected (`LoginPage.jsx`) | Implemented | Tested (`200` `enabled: false`) | Configure Google Client ID | `GOOGLE_OAUTH_CLIENT_ID` | Medium |
| Google OAuth Login | `/api/accounts/google/` | `POST` | Partially Connected (`LoginPage.jsx`) | Implemented (returns `503` unconfigured) | Tested (`503` HTTP unconfigured) | Set Client ID & test real Google token | `GOOGLE_OAUTH_CLIENT_ID` (Google Cloud) | Medium |
| Google Onboarding Complete | `/api/accounts/google/complete/` | `POST` | Partially Connected (`LoginPage.jsx`) | Implemented | Not live-tested (requires Google token) | Test after Google OAuth setup | `GOOGLE_OAUTH_CLIENT_ID` | Medium |
| Change Password | `/api/accounts/change-password/` | `POST` | Connected (`ProfilePage.jsx`, `AdminDashboardPage.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Password Reset Request | `/api/accounts/password-reset/` | `POST` | Partially Connected (`ForgotPasswordPage.jsx`) | Implemented (returns `503` unconfigured) | Tested (`503` HTTP unconfigured) | Configure SMTP credentials & `FRONTEND_URL` | `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `FRONTEND_URL` | Medium |
| Password Reset Confirm | `/api/accounts/password-reset/confirm/` | `POST` | Partially Connected (`ForgotPasswordPage.jsx`) | Implemented | Not live-tested (depends on reset email) | Test end-to-end after SMTP setup | `EMAIL_*` | Medium |
| User Profile | `/api/accounts/profile/` | `GET`, `PUT` | Connected (`AuthContext.jsx`, `ProfilePage.jsx`, `AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Recently Viewed Products | `/api/accounts/recently-viewed/` | `GET`, `POST` | Connected (`HomePage.jsx`, `ProductDetailPage.jsx`, `ProfilePage.jsx`) | Implemented | Tested (`200` HTTP & E2E) | Deploy Render + PostgreSQL | JWT Bearer | Low |
| Saved Addresses List/Create | `/api/accounts/addresses/` | `GET`, `POST` | Connected (`ProfilePage.jsx`, `CheckoutPage.jsx`) | Implemented | Tested (`200`/`201` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Address Update/Delete | `/api/accounts/addresses/<id>/` | `PUT`, `DELETE` | Connected (`ProfilePage.jsx`) | Implemented | Tested (`200`/`204` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Admin Customers List | `/api/accounts/admin/customers/` | `GET` | Connected (`AdminCustomersSection.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | Admin JWT | High |
| Admin Customer Detail/Role | `/api/accounts/admin/customers/<id>/` | `GET`, `PUT` | Connected (`AdminCustomersSection.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | Admin / SuperAdmin JWT | Medium |
| Admin Audit Logs | `/api/accounts/admin/audit-logs/` | `GET` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | SuperAdmin JWT | Medium |

### 3.3 Categories & Brands (`/api/categories/`, `/api/brands/` — 4 routes)

| API Name | Endpoint | Method | Frontend Integration | Backend Implementation | Testing Status | Pending Work | Required Config / Credentials | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Categories List & Create | `/api/categories/` | `GET`, `POST` | Connected (`Navbar.jsx`, `HomePage.jsx`, `ProductListingPage.jsx`, `CategoriesPage.jsx`, `AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP; `201` unit tests) | Deploy Render; configure media storage for `image_file` | DB; S3/Cloudinary optional for uploads | High |
| Category Detail/Update/Delete | `/api/categories/<id_or_slug>/` | `GET`, `PUT`, `PATCH`, `DELETE` | Connected (`AdminDashboardPage.jsx` uses `PUT`/`DELETE`) | Implemented | Tested (`200`/`204`/`400` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageProducts`) | High |
| Brands List & Create | `/api/brands/` | `GET`, `POST` | Connected (`HomePage.jsx`, `ProductListingPage.jsx`, `BrandsPage.jsx`, `AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP; `201` unit tests) | Deploy Render; configure media storage for `logo_file` | DB; S3/Cloudinary optional for uploads | High |
| Brand Detail/Update/Delete | `/api/brands/<id_or_slug>/` | `GET`, `PUT`, `PATCH`, `DELETE` | Connected (`AdminDashboardPage.jsx` uses `PUT`/`DELETE`) | Implemented | Tested (`200`/`204`/`400` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageProducts`) | High |

### 3.4 Products, Images & Variants (`/api/products/` — 11 routes)

| API Name | Endpoint | Method | Frontend Integration | Backend Implementation | Testing Status | Pending Work | Required Config / Credentials | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Public Product Catalog | `/api/products/` | `GET` | Connected (`HomePage.jsx`, `ProductListingPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + seed DB | PostgreSQL DB | High |
| Search Autocomplete | `/api/products/suggestions/` | `GET` | Connected (`Navbar.jsx`) | Implemented | Tested (`200` HTTP & E2E) | Deploy Render + PostgreSQL | PostgreSQL DB | High |
| Product Detail | `/api/products/detail/<id_or_slug>/` | `GET` | Connected (`ProductDetailPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | PostgreSQL DB | High |
| Admin Products List/Create | `/api/products/admin/all/` | `GET`, `POST` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP; `201` E2E/unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageProducts`) | High |
| Admin Product Detail/Edit/Delete | `/api/products/admin/<id>/` | `GET`, `PUT`, `DELETE` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200`/`204` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageProducts`) | High |
| Duplicate Product | `/api/products/admin/<id>/duplicate/` | `POST` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`201` E2E/unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageProducts`) | Low |
| Toggle Product Active | `/api/products/admin/<id>/toggle-active/` | `POST` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` E2E/unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageProducts`) | Medium |
| Upload Product Image | `/api/products/admin/<id>/upload-image/` | `POST` | Partially Connected (`ImageManagerModal.jsx`) | Implemented | Tested (`201` unit tests) | Configure persistent cloud media storage (S3/Cloudinary) for uploaded files on Render | Cloud Storage (for file uploads); URL mode needs none | High |
| Product Image Update/Delete | `/api/products/admin/<id>/images/<img_id>/` | `PUT`, `DELETE` | Connected (`ImageManagerModal.jsx`) | Implemented | Tested (`200`/`204` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageProducts`) | Medium |
| Product Variants List/Create | `/api/products/admin/<id>/variants/` | `GET`, `POST` | Connected (`AdminDashboardPage.jsx` uses `POST`) | Implemented | Tested (`201` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageProducts`) | Medium |
| Product Variant Update/Delete | `/api/products/admin/<id>/variants/<var_id>/` | `PUT`, `DELETE` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200`/`204` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageProducts`) | Medium |

### 3.5 Inventory & Procurement (`/api/inventory/` — 8 routes)

| API Name | Endpoint | Method | Frontend Integration | Backend Implementation | Testing Status | Pending Work | Required Config / Credentials | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Admin Inventory List | `/api/inventory/admin/` | `GET` | Not Connected (UI uses `/api/products/admin/all/`) | Implemented | Tested (`200` HTTP & unit) | Optional: switch inventory tab to this endpoint | Admin JWT (`CanManageInventory`) | Low |
| Adjust Product Stock | `/api/inventory/admin/<id>/adjust/` | `POST` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`201` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageInventory`) | High |
| Stock Movement Ledger | `/api/inventory/admin/movements/` | `GET` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageInventory`) | Medium |
| Suppliers List/Create | `/api/inventory/admin/suppliers/` | `GET`, `POST` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP; `201` unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageInventory`) | Medium |
| Supplier Detail/Edit/Delete | `/api/inventory/admin/suppliers/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | Not Connected | Implemented | Not called in UI; tested in Django setup | Add Edit/Delete supplier UI if needed | Admin JWT (`CanManageInventory`) | Low |
| Purchase Orders List/Create | `/api/inventory/admin/purchases/` | `GET`, `POST` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP; `201` unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageInventory`) | Medium |
| Purchase Order Detail/Edit/Delete | `/api/inventory/admin/purchases/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | Not Connected | Implemented | Not called in UI | Add PO detail/edit/cancel UI if needed | Admin JWT (`CanManageInventory`) | Low |
| Receive Purchase Order (GRN) | `/api/inventory/admin/purchases/<id>/receive/` | `POST` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageInventory`) | Medium |

### 3.6 Shopping Cart & Wishlist (`/api/cart/`, `/api/wishlist/` — 9 routes)

| API Name | Endpoint | Method | Frontend Integration | Backend Implementation | Testing Status | Pending Work | Required Config / Credentials | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Get User Cart | `/api/cart/` | `GET` | Connected (`CartContext.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Add Item to Cart | `/api/cart/add/` | `POST` | Connected (`CartContext.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Update Cart Item Quantity | `/api/cart/item/<item_id>/` | `PUT` | Connected (`CartContext.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Remove Cart Item | `/api/cart/item/<item_id>/delete/` | `DELETE` | Connected (`CartContext.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Clear Cart | `/api/cart/clear/` | `POST` | Connected (`CartContext.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | JWT Bearer | Medium |
| Get Wishlist | `/api/wishlist/` | `GET` | Connected (`WishlistContext.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Toggle Wishlist Item | `/api/wishlist/toggle/` | `POST` | Connected (`WishlistContext.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Remove Wishlist Item | `/api/wishlist/item/<item_id>/` | `DELETE` | Connected (`WishlistContext.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | JWT Bearer | Medium |
| Move Wishlist Item to Cart | `/api/wishlist/item/<item_id>/move-to-cart/` | `POST` | Connected (`WishlistPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | Medium |

### 3.7 Coupons & Promotions (`/api/coupons/` — 9 routes)

| API Name | Endpoint | Method | Frontend Integration | Backend Implementation | Testing Status | Pending Work | Required Config / Credentials | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Available Coupons | `/api/coupons/available/` | `GET` | Connected (`CartPage.jsx`, `CheckoutPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | PostgreSQL DB | Medium |
| Apply Coupon | `/api/coupons/apply/` | `POST` | Connected (`CartPage.jsx`, `CheckoutPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Validate Coupon | `/api/coupons/validate/` | `POST` | Connected (`CartPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | Medium |
| Remove Coupon | `/api/coupons/remove/` | `POST` | Connected (`CartPage.jsx`, `CheckoutPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | Medium |
| Admin Coupons List/Create | `/api/coupons/admin/` | `GET`, `POST` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP; `201` unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageMarketing`) | Medium |
| Admin Coupon Detail/Edit/Delete | `/api/coupons/admin/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | Connected (`AdminDashboardPage.jsx` uses `PUT`/`DELETE`) | Implemented | Tested (`200`/`204` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageMarketing`) | Medium |
| Public Active Promotions | `/api/coupons/promotions/active/` | `GET` | Connected (`HomePage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | PostgreSQL DB | Medium |
| Admin Promotions List/Create | `/api/coupons/promotions/admin/` | `GET`, `POST` | Connected (`AdminPromotionsSection.jsx`) | Implemented | Tested (`200` HTTP; `201` E2E) | Deploy Render + PostgreSQL | Admin JWT (`CanManageMarketing`) | Medium |
| Admin Promotion Detail/Edit/Delete | `/api/coupons/promotions/admin/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | Connected (`AdminPromotionsSection.jsx` uses `PUT`/`PATCH`/`DELETE`) | Implemented | Tested (`200`/`204` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageMarketing`) | Medium |

### 3.8 Checkout, Orders, Returns, Invoices & Pincode (`/api/orders/` — 19 routes)

| API Name | Endpoint | Method | Frontend Integration | Backend Implementation | Testing Status | Pending Work | Required Config / Credentials | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Server Checkout Summary | `/api/orders/checkout/summary/` | `POST` | Connected (`CheckoutPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Place Order (Checkout) | `/api/orders/checkout/` | `POST` | Connected (`CheckoutPage.jsx`) | Implemented | Tested (`201` HTTP & unit) | Deploy Render + PostgreSQL (online methods stay `pending` without payment gateway) | JWT Bearer | High |
| Pincode Serviceability Check | `/api/orders/pincode-check/` | `GET` | Connected (`ProductDetailPage.jsx`) | Implemented | Tested (`200`/`400` HTTP & unit) | Deploy Render (optional: integrate live Shiprocket/courier API later) | None (DB/rules) | Medium |
| Customer Orders List | `/api/orders/my-orders/` | `GET` | Connected (`MyOrdersPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | High |
| Order Detail | `/api/orders/detail/<order_number>/` | `GET` | Connected (`MyOrdersPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer (owner/staff) | High |
| Order GST Tax Invoice JSON | `/api/orders/detail/<order_number>/invoice/` | `GET` | Connected (`MyOrdersPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer (owner/staff) | High |
| Cancel Order | `/api/orders/detail/<order_number>/cancel/` | `POST` | Connected (`MyOrdersPage.jsx`) | Implemented | Tested (`200` HTTP & E2E) | Deploy Render + PostgreSQL | JWT Bearer (owner) | High |
| Create Return Request | `/api/orders/detail/<order_number>/return/` | `POST` | Connected (`MyOrdersPage.jsx`) | Implemented | Tested (`201` unit tests) | Deploy Render + PostgreSQL | JWT Bearer (owner) | Medium |
| Billing Document JSON | `/api/orders/documents/<document_number>/` | `GET` | Not Connected (UI uses `/invoice/` & `/print/`) | Implemented | Tested (`200` HTTP) | Optional UI integration | JWT Bearer (owner/staff) | Low |
| Billing Document Print HTML | `/api/orders/documents/<document_number>/print/` | `GET` | Connected (`MyOrdersPage.jsx`, `AdminOrdersSection.jsx`, `AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer (owner/staff) | High |
| Admin Orders List / CSV / Summary | `/api/orders/admin/all/` | `GET` | Connected (`AdminOrdersSection.jsx`) | Implemented | Tested (`200` HTTP & E2E) | Deploy Render + PostgreSQL | Admin JWT (`CanManageOrders`) | High |
| Admin Order Status Update | `/api/orders/admin/<id>/status/` | `PUT` | Connected (`AdminOrdersSection.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageOrders`) | High |
| Admin Shipment Update | `/api/orders/admin/<id>/shipment/` | `PUT` | Connected (`AdminOrdersSection.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageOrders`) | Medium |
| Admin Return Requests List | `/api/orders/admin/returns/` | `GET` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageSupport`) | Medium |
| Admin Return Decision | `/api/orders/admin/returns/<id>/` | `PUT` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageSupport`) | Medium |
| Admin Refunds List | `/api/orders/admin/refunds/` | `GET` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP) | Deploy Render + PostgreSQL | Admin JWT (`CanManageOrders`) | Medium |
| Admin Refund Update | `/api/orders/admin/refunds/<id>/` | `PUT` | Not Connected (UI shows Refunds Ledger read-only) | Implemented | Not live-tested | Add refund status edit UI if needed | Admin JWT (`CanManageOrders`) | Low |
| Admin Billing Documents List | `/api/orders/admin/documents/` | `GET` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageOrders`) | Medium |
| Admin Cancel Billing Document | `/api/orders/admin/documents/<document_number>/cancel/` | `POST` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageOrders`) | Medium |

### 3.9 Payments (`/api/payments/` — 7 routes; Live Gateway Intentionally Excluded)

| API Name | Endpoint | Method | Frontend Integration | Backend Implementation | Testing Status | Pending Work | Required Config / Credentials | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Payment Gateway Status | `/api/payments/gateway-status/` | `GET` | Connected (`CheckoutPage.jsx`) | Implemented | Tested (`200` HTTP & unit: `online_payments_active: false`) | Deploy Render + PostgreSQL | None (reads `WebsiteSetting` + env) | High |
| Admin Payments List | `/api/payments/admin/all/` | `GET` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageOrders`) | Medium |
| Admin Payment Status Update | `/api/payments/admin/<id>/status/` | `PUT` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageOrders`) | Medium |
| Admin Payment Refund | `/api/payments/admin/<id>/refund/` | `POST` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageOrders`) | Medium |
| Razorpay Create Order | `/api/payments/razorpay/create-order/` | `POST` | Not Connected (Intentionally Excluded) | Implemented (returns `503` unconfigured) | Tested (`503` HTTP, E2E & unit) | Future Phase: integrate Razorpay SDK + Checkout UI | `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET` | Low (Future Phase) |
| Razorpay Verify Signature | `/api/payments/razorpay/verify/` | `POST` | Not Connected (Intentionally Excluded) | Implemented (returns `503` unconfigured) | Tested (`503` unit tests) | Future Phase: wire after Razorpay modal completion | `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET` | Low (Future Phase) |
| Razorpay Webhook | `/api/payments/razorpay/webhook/` | `POST` | Not Connected (Server-to-Server Webhook) | Implemented (returns `503` unconfigured) | Tested (`503` unit tests) | Future Phase: register webhook URL in Razorpay dashboard | `RAZORPAY_WEBHOOK_SECRET` | Low (Future Phase) |

### 3.10 Reviews & Ratings (`/api/reviews/` — 5 routes)

| API Name | Endpoint | Method | Frontend Integration | Backend Implementation | Testing Status | Pending Work | Required Config / Credentials | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Product Reviews List | `/api/reviews/product/<product_id>/` | `GET` | Connected (`ProductDetailPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | PostgreSQL DB | High |
| Create / Update Review | `/api/reviews/product/<product_id>/create/` | `POST` | Connected (`ProductDetailPage.jsx`) | Implemented | Tested (`201` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer | Medium |
| Edit / Delete Own Review | `/api/reviews/<id>/` | `PUT`, `PATCH`, `DELETE` | Connected (`ProductDetailPage.jsx` uses `PUT`/`DELETE`) | Implemented | Tested (`200`/`204` HTTP & unit) | Deploy Render + PostgreSQL | JWT Bearer (author) | Medium |
| Admin All Reviews | `/api/reviews/admin/all/` | `GET` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageSupport`) | Medium |
| Admin Moderate / Delete Review | `/api/reviews/admin/<id>/status/` | `PUT`, `DELETE` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200`/`204` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageSupport`) | Medium |

### 3.11 Dashboard, CMS, Analytics, Notifications & Support (`/api/dashboard/` — 14 routes)

| API Name | Endpoint | Method | Frontend Integration | Backend Implementation | Testing Status | Pending Work | Required Config / Credentials | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Admin Dashboard Stats | `/api/dashboard/stats/` | `GET` | Connected (`AdminDashboardPage.jsx`, `AdminAnalyticsSection.jsx`) | Implemented | Tested (`200` HTTP & E2E) | Deploy Render + PostgreSQL | Admin JWT (`IsAdminOrViewer`) | High |
| Admin Financial Reports | `/api/dashboard/reports/` | `GET` | Connected (`AdminAnalyticsSection.jsx`) | Implemented | Tested (`200` HTTP & E2E) | Deploy Render + PostgreSQL | Admin JWT (`IsAdminOrViewer`) | Medium |
| Admin CSV Report Export | `/api/dashboard/reports/export/` | `GET` | Connected (`AdminAnalyticsSection.jsx`) | Implemented | Tested (`200` HTTP & E2E) | Deploy Render + PostgreSQL | Admin JWT (`IsAdminOrViewer`) | Medium |
| Homepage Banners List/Create | `/api/dashboard/banners/` | `GET`, `POST` | Connected (`HomePage.jsx`, `AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | DB; Admin JWT for `POST` | High |
| Homepage Banner Detail/Edit/Delete | `/api/dashboard/banners/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | Connected (`AdminDashboardPage.jsx` uses `PUT`/`DELETE`) | Implemented | Tested (`200`/`204` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageMarketing`) | Medium |
| Website Settings | `/api/dashboard/settings/` | `GET`, `PUT` | Connected (`Footer.jsx`, `AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | SuperAdmin JWT for `PUT` | High |
| User / Admin Notifications | `/api/dashboard/notifications/` | `GET` | Connected (`Navbar.jsx`, `AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP) | Deploy Render; optional SMTP for email copy | JWT Bearer; `EMAIL_*` optional | Medium |
| Mark All Notifications Read | `/api/dashboard/notifications/read-all/` | `POST` | Connected (`Navbar.jsx`, `AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP) | Deploy Render + PostgreSQL | JWT Bearer | Low |
| Mark Notification Read | `/api/dashboard/notifications/<id>/read/` | `POST` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | JWT Bearer | Low |
| Newsletter Subscribe | `/api/dashboard/newsletter/` | `POST` | Connected (`Footer.jsx`) | Implemented | Tested (`201` HTTP & E2E) | Deploy Render + PostgreSQL | None | Medium |
| Public Top Reviews | `/api/dashboard/reviews/public/` | `GET` | Connected (`HomePage.jsx`) | Implemented | Tested (`200` HTTP) | Deploy Render + PostgreSQL | None | Low |
| Submit Contact Ticket | `/api/dashboard/contact/` | `POST` | Connected (`ContactPage.jsx`) | Implemented | Tested (`201` HTTP & unit) | Deploy Render + PostgreSQL | None | Medium |
| Admin Support Tickets List | `/api/dashboard/admin/contact/` | `GET` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` HTTP & unit) | Deploy Render + PostgreSQL | Admin JWT (`CanManageSupport`) | Medium |
| Admin Update Ticket Status | `/api/dashboard/admin/contact/<id>/` | `PUT` | Connected (`AdminDashboardPage.jsx`) | Implemented | Tested (`200` unit tests) | Deploy Render + PostgreSQL | Admin JWT (`CanManageSupport`) | Medium |
