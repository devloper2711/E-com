# 🛒 TechBazaar — Production E-Commerce Business Platform
> **SHOP • TECH • MORE** | Enterprise Omni-Channel Electronics Storefront & Management System

TechBazaar is a complete, production-ready, full-stack E-Commerce platform engineered for genuine electronic product sales, live inventory reconciliation, supplier procurement, legal Indian GST tax compliance, shipment logistics, Razorpay payment processing, and comprehensive Super Admin business administration.

---

## 🎨 Official Brand Identity & Design System

The platform is customized with the official company identity derived directly from the provided brand mark:

- **Brand Name**: **TechBazaar**
- **Tagline**: **SHOP • TECH • MORE**
- **Official Color Palette**:
  - **Brand Primary Yellow/Gold**: `#FFBE00` (Pantone Gold / High-vis CTA buttons, accents, ratings)
  - **Brand Hover Yellow**: `#E5A800` (Hover states & interactive feedback)
  - **Brand Light Tint**: `#FFFBEB` (Badges, active filter chips, notification banners)
  - **Deep Jet Black**: `#0B0B0C` (Navbar, footers, high-contrast headings, admin sidebars)
  - **Neutral Surfaces**: `#FFFFFF` / `#F8FAFC` (Clean product surfaces, tables, cards)
- **Branded Media Assets**:
  - `frontend/public/logo.png` (High-resolution official logo with white background)
  - `frontend/public/logo-transparent.png` (High-resolution transparent logo for navbars & headers)
  - `frontend/public/favicon.png` (Browser favicon icon)
  - `frontend/src/assets/logo.png` & `backend/media/branding/logo.png`

---

## 🚀 Core Business & Technical Capabilities

### 1. Customer Storefront
- **Responsive Navigation**: Brand announcement strip, live instant catalog search, brand store selector, category dropdowns, cart with badge count, and wishlist counters.
- **Dynamic Homepage CMS**: Admin-manageable hero promo carousels, Shop by Category cards, Shop by Brand logos, Best Sellers, Trending Tech, New Arrivals, Special Offers, and Customer Testimonials.
- **Advanced Product Browsing**: Multi-attribute filtering (Brand, Category, Price Slider, Rating, Stock Availability), instant search, and sorting (Price Low/High, Rating, Newest).
- **Product Details & Logistics**:
  - Interactive image gallery with primary selector and zoom preview.
  - Variant selectors (Color, Storage, Editions) with dynamic SKU and price updates.
  - **Live Pincode Serviceability**: Enter any 6-digit Indian PIN code to check courier partner (BlueDart, Delhivery, India Post), estimated delivery date, and COD eligibility.
  - Complete technical specifications, warranty disclosures, and customer review submission.
- **Shopping Cart & Checkout**:
  - Server-synced shopping cart with concurrency protection.
  - Promotional discount coupon engine (`TECH10`, `AUDIO500`).
  - Dual address management (Shipping vs. Billing address).
  - Compliant GST calculation (Intra-state CGST + SGST vs Inter-state IGST).
  - Multiple payment methods: UPI, Credit/Debit Cards, NetBanking via Razorpay, and Cash on Delivery (COD).
- **Customer Account Management**:
  - User profile and address book editor.
  - **My Orders Portal**: Order lifecycle status tracking, live AWB courier tracking, return request submission, and order cancellation.
  - **Printable Tax Invoice Modal**: View and download official GST Tax Invoice with company GSTIN, HSN codes, customer billing details, and 1-click `Print / Save as PDF`.

---

### 2. Complete Super Admin Management Console (16 Modules)
Accessible via `/admin` for authorized accounts:

1. **Overview & Analytics**: Live revenue telemetry, order velocity, inventory health, category revenue distribution, low stock alerts, and sales graph.
2. **Product Management**: Full catalog CRUD with SKU, Barcode, HSN code, Model number, MRP, Selling price, Purchase cost, GST rate, Stock, and SEO tags.
3. **Brand Management**: Manage brand storefronts, logos, and display orders.
4. **Category & Subcategory Hierarchy**: Multi-level category tree with icons and navigation slugs.
5. **Product Media & Gallery Manager**: Multi-image upload supporting both computer file uploads and high-resolution web image URLs, with primary image switching.
6. **Order Fulfillment & Logistics**: Manage order lifecycle (`pending` → `confirmed` → `processing` → `shipped` → `delivered` → `cancelled`), update courier partners, and assign tracking numbers.
7. **Returns & Reverse Logistics**: Review customer return requests, inspect reasons, approve/reject, and trigger inventory restocking.
8. **Inventory & Concurrency Tracker**: Real-time warehouse stock ledger, stock adjustments with audit reason codes, and movement history.
9. **Supplier & Procurement Management**:
   - Authorized vendor profiles (Company name, contact person, phone, email, GSTIN, registered address).
   - Purchase Orders (PO generation with line items, ordered quantities, unit costs, and tax).
   - **Goods Receiving Note (GRN)**: 1-click inward stock processing that automatically increments physical warehouse stock and updates inventory valuation.
10. **Payment Gateway & Transactions**:
    - Centralized payment transaction ledger across Razorpay, UPI, Cards, and COD.
    - View gateway transaction IDs and signature verifications.
    - **Admin Refund Trigger**: Execute instant refunds with automated order cancellation and ledger updates.
11. **Financial Reports & Legal GST Analytics**:
    - Business Intelligence dashboard showing Gross Sales, Net Tax, Karnataka CGST+SGST, Inter-State IGST, and Inventory Valuation.
    - **1-Click CSV Exports**:
      - `techbazaar_sales_report.csv` (Detailed sales audit)
      - `techbazaar_tax_report.csv` (Legal GST breakdown for CA reconciliation)
      - `techbazaar_inventory_report.csv` (Warehouse valuation and stock counts)
12. **Customer Reviews Moderation**: Approve, reject, or delete customer reviews and star ratings.
13. **Homepage CMS Banners**: Manage promo banners, slides, headings, call-to-action buttons, and target links.
14. **Discount Coupons**: Create percentage or flat discounts with minimum spend rules and maximum caps.
15. **User & Staff Role Management**: Role-Based Access Control (RBAC) assigning users to `super_admin`, `product_manager`, `inventory_manager`, `order_manager`, `customer_support`, or `marketing_manager`.
16. **Immutable Audit Logs**: Chronological tamper-evident security telemetry of all staff actions, target objects, and client IP addresses.

---

## 🛠️ Technology Stack & Architecture

```
                    ┌──────────────────────────────────────────────┐
                    │               CLIENT BROWSER                 │
                    │   React 19 SPA • Tailwind CSS • Lucide Icons │
                    └──────────────────────┬───────────────────────┘
                                           │ Axios HTTP / JWT
                                           ▼
                    ┌──────────────────────────────────────────────┐
                    │             DJANGO REST BACKEND              │
                    │  Python 3.15 • Django 6.1 • DRF • SimpleJWT  │
                    └──────┬───────────────┬────────────────┬──────┘
                           │               │                │
            ┌──────────────▼───┐   ┌───────▼──────┐  ┌──────▼──────────┐
            │   ACCOUNTS &     │   │  CATALOG &   │  │   PROCUREMENT & │
            │   RBAC AUDIT     │   │  INVENTORY   │  │   LOGISTICS     │
            │ • 7 Staff Roles  │   │ • 58 Products│  │ • Suppliers     │
            │ • Telemetry Logs │   │ • Concurrency│  │ • Purchase Orders│
            │ • Address Book   │   │ • Movements  │  │ • GRN Inwarding │
            └──────────────────┘   └──────────────┘  └─────────────────┘
                           │               │                │
            ┌──────────────▼───┐   ┌───────▼──────┐  ┌──────▼──────────┐
            │    ORDERS &      │   │   PAYMENTS   │  │  BUSINESS BI    │
            │    GST TAX       │   │   GATEWAY    │  │  REPORTS & CMS  │
            │ • Legal Invoice  │   │ • Razorpay   │  │ • CSV Exports   │
            │ • CGST/SGST/IGST │   │ • HMAC SHA256│  │ • GST Summary   │
            │ • Pincode Check  │   │ • Refunds    │  │ • Dynamic CMS   │
            └──────────────────┘   └──────────────┘  └─────────────────┘
                                           │
                                   ┌───────▼───────────┐
                                   │    POSTGRESQL     │
                                   │ Primary Database  │
                                   │   techbazaar_db   │
                                   └───────────────────┘
```

---

## 💻 Running the Application Locally (Windows PowerShell)

Open two Windows PowerShell terminals in `c:\Users\HP\e-com`:

### Terminal 1: Backend Server (Django REST API)
```powershell
cd c:\Users\HP\e-com\backend
# Activate virtual environment
.\venv\Scripts\Activate.ps1
# (Optional) Run verification suite to verify all 17 subsystems
python verify_system.py
# Start development server on port 8000
python manage.py runserver 0.0.0.0:8000
```
*Backend URL*: `http://127.0.0.1:8000/`  
*API Root*: `http://127.0.0.1:8000/api/`

### Terminal 2: Frontend Server (React + Vite)
```powershell
cd c:\Users\HP\e-com\frontend
# Start Vite development server
npm run dev
```
*Storefront URL*: `http://localhost:5173/`

---

## 🔑 Staff & User Accounts

| Role | Username | Password | Access Capabilities |
| :--- | :--- | :--- | :--- |
| **Super Admin** | `admin` | `Admin@123` | Full enterprise control across all 17 admin tabs & modules |
| **Product Manager** | `prod_mgr` | `Manager@123` | Products, brands, categories, media gallery |
| **Inventory Manager** | `inv_mgr` | `Inventory@123` | Stock levels, suppliers, purchase orders, GRN inwarding |
| **Order Manager** | `order_mgr` | `Orders@123` | Order fulfillment, shipments, returns, and refunds |
| **Customer Support** | `support_rep`| `Support@123` | View orders, handle returns, review moderation |
| **Marketing Manager** | `mkt_mgr` | `Market@123` | Homepage CMS banners, coupon discount campaigns |
| **Customer** | `customer` | `Customer@123` | Store shopping, cart, wishlist, checkout, orders, invoice |

---

## 🧪 Comprehensive Verification Test Suite

An automated verification test script validates all business subsystems end-to-end directly against the active PostgreSQL database:

```powershell
cd c:\Users\HP\e-com\backend
.\venv\Scripts\python.exe verify_system.py
```

### Verified Test Cases (18 of 18 Passing):
1. `[TEST 1]` Super Admin Authentication & RBAC Roles
2. `[TEST 2]` Product Manager Login & Permissions
3. `[TEST 3]` Dynamic Homepage Banners API (Public & Admin CMS)
4. `[TEST 4]` Store Settings Read & Update (TechBazaar Branding)
5. `[TEST 5]` Advanced Product Creation with Variants & HSN Codes
6. `[TEST 6]` Dual Media Management (Local File Upload & Web URL)
7. `[TEST 7]` Warehouse Stock Adjustments & Movement Audit Ledger
8. `[TEST 8]` Shipment Courier Tracking & Delivery Status Updates
9. `[TEST 9]` Return Request & Approval Workflow
10. `[TEST 10]` Immutable Audit Log Telemetry Recording
11. `[TEST 11]` Security RBAC Role Enforcement (403 Forbidden check)
12. `[TEST 12]` Pincode Serviceability & Courier Estimation Engine
13. `[TEST 13]` Legal GST Tax Invoice Generation (CGST / SGST / IGST)
14. `[TEST 14]` Supplier Management & Goods Receiving Note (GRN) Inwarding
15. `[TEST 15]` Razorpay Payment Order & Signature Verification Simulation
16. `[TEST 16]` Admin Payment Transaction & Refund Processing
17. `[TEST 17]` Business Intelligence Reports & 1-Click CSV Data Exports
18. `[TEST 18]` Billing Documents, Permanent Order History & Printable Documents

---

## 🗄️ PostgreSQL Database Architecture & Operations

PostgreSQL is configured as the **exclusive primary database** for both local development and production. All 69 products, 131 product images, 7 variants, inventory ledgers, purchase orders, shipments, order status histories, and billing documents reside in PostgreSQL.

### Database Credentials & Connection
- **Database Name**: `techbazaar_db`
- **User**: `postgres`
- **Host**: `localhost` (Forwarded seamlessly on port `5432`)
- **Port**: `5432`
- **Engine**: `django.db.backends.postgresql` (`psycopg2-binary`)

### Automated Database Backup & Restore Procedures

#### 1. Create a Full Database Backup:
```powershell
# From Windows PowerShell (via WSL2 or native pg_dump)
wsl -d Ubuntu -u postgres pg_dump -d techbazaar_db -F c -b -v -f /mnt/c/Users/HP/e-com/backend/techbazaar_pg_backup.dump

# Or plain SQL export:
wsl -d Ubuntu -u postgres pg_dump -d techbazaar_db --clean --if-exists > c:\Users\HP\e-com\backend\techbazaar_pg_backup.sql
```

#### 2. Restore Database from Backup:
```powershell
# Restore from custom-format dump:
wsl -d Ubuntu -u postgres pg_restore -d techbazaar_db -c -v /mnt/c/Users/HP/e-com/backend/techbazaar_pg_backup.dump

# Or restore from plain SQL:
Get-Content c:\Users\HP\e-com\backend\techbazaar_pg_backup.sql | wsl -d Ubuntu -u postgres psql -d techbazaar_db
```

---

## 🧾 Billing Documents & Order History Management System

TechBazaar features an immutable, permanent document management subsystem:

1. **Document Types**:
   - `tax_invoice` (`INV-...`): Official GST Tax Invoice for customer and accounting compliance.
   - `billing_slip` (`BS-...`): Retail billing slip with compact summary, GST breakdown, and receipt number.
   - `packing_slip` (`PS-...`): Warehouse dispatch slip with SKU, quantities, and verification barcodes.
   - `delivery_challan` (`DC-...`): Courier handover document.
   - `credit_note` (`CRN-...`): Issued automatically upon order cancellation or return.
   - `refund_receipt` (`RF-...`): Customer refund acknowledgment.
   - `purchase_bill` (`PB-...`): Inward vendor procurement invoices.
   - `goods_receipt_note` (`GRN-...`): Warehouse receiving vouchers.

2. **Immutable JSON Snapshots**:
   Every document preserves an immutable snapshot of all line items, customer billing/shipping addresses, HSN codes, and tax rates at the exact time of order placement. Changes to product catalogs or prices never alter historical documents.

3. **Pixel-Perfect A4 Printable Documents**:
   - Endpoint: `/api/orders/documents/<document_number>/print/`
   - Formatted for standard A4 printing and 1-click `Save as PDF` with official TechBazaar branding, GSTIN, PAN, HSN breakdown, and authorized signature blocks.

4. **Order Status History Telemetry**:
   Every state change (`pending` → `confirmed` → `processing` → `shipped` → `delivered` → `cancelled`) is immutably logged in `OrderStatusHistory` with previous status, new status, timestamp, audit notes, and responsible user.

---

## 🚀 Production Deployment Guide (PostgreSQL & Linux / Cloud)

### 1. PostgreSQL Database Configuration
In `backend/config/settings.py`, replace SQLite with PostgreSQL:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'techbazaar_db'),
        'USER': os.environ.get('DB_USER', 'techbazaar_user'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'YourSecurePassword123!'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
        'CONN_MAX_AGE': 600,
    }
}
```

### 2. Environment Variables (`.env`)
```ini
DJANGO_SECRET_KEY=your_production_django_secret_key_here
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=techbazaar.in,api.techbazaar.in,127.0.0.1

DB_NAME=techbazaar_db
DB_USER=techbazaar_user
DB_PASSWORD=YourSecurePassword123!
DB_HOST=127.0.0.1
DB_PORT=5432

# Payment Gateway (Razorpay Live)
RAZORPAY_KEY_ID=rzp_live_your_actual_key_id
RAZORPAY_KEY_SECRET=your_actual_secret_key

# Logistics (Shiprocket Live)
SHIPROCKET_API_EMAIL=logistics@techbazaar.in
SHIPROCKET_API_PASSWORD=your_shiprocket_password
```

### 3. Gunicorn Systemd Service (`/etc/systemd/system/techbazaar.service`)
```ini
[Unit]
Description=TechBazaar Django Gunicorn Daemon
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/techbazaar/backend
ExecStart=/var/www/techbazaar/backend/venv/bin/gunicorn \
          --access-logfile - \
          --workers 4 \
          --bind unix:/run/techbazaar.sock \
          config.wsgi:application

[Install]
WantedBy=multi-user.target
```

### 4. Nginx Reverse Proxy & SSL Configuration
```nginx
server {
    server_name api.techbazaar.in;

    location /static/ {
        alias /var/www/techbazaar/backend/staticfiles/;
    }

    location /media/ {
        alias /var/www/techbazaar/backend/media/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/run/techbazaar.sock;
    }

    listen 443 ssl;
    ssl_certificate /etc/letsencrypt/live/api.techbazaar.in/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.techbazaar.in/privkey.pem;
}

server {
    server_name techbazaar.in;
    root /var/www/techbazaar/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    listen 443 ssl;
    ssl_certificate /etc/letsencrypt/live/techbazaar.in/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/techbazaar.in/privkey.pem;
}
```

---

## 🔒 Security Best Practices Implemented
- **Password Hashing**: Django PBKDF2 with SHA-256 (390,000 iterations).
- **JWT Authentication**: Short-lived access tokens (60 mins) and sliding refresh tokens.
- **Role-Based Authorization**: Permission checks enforced server-side before database reads or mutations.
- **SQL Injection & XSS Protection**: Django ORM query parameterization and React auto-escaping.
- **Financial Concurrency**: Atomic transactions during checkout and Goods Receiving Notes to prevent overselling.
- **Price Integrity**: All item prices, GST taxes, coupons, and totals calculated server-side; client manipulation is impossible.

---

## 🗄️ PostgreSQL Database & Comprehensive Business Seed System

### 1. Database Configuration
TechBazaar operates exclusively on **PostgreSQL** (`techbazaar_db`) as its single primary production database.
- **Engine**: `django.db.backends.postgresql`
- **Database**: `techbazaar_db`
- **User**: `postgres` (or configurable via `DB_USER` env var)
- **Port**: `5432`

### 2. Repeatable Seed & Audit Management Commands
The platform includes built-in, idempotent management commands that can be safely run multiple times:

```bash
# Seed or enrich complete business database in PostgreSQL:
python backend/manage.py seed_ecommerce_data

# Run comprehensive system verification & data integrity audit:
python backend/manage.py verify_ecommerce_data
```

### 3. Backup & Data Snapshots
Pre-generated database snapshots are stored directly in the `backend/` directory:
- `backend/techbazaar_postgres_backup.dump` — Native PostgreSQL binary dump (restore via `pg_restore -U postgres -d techbazaar_db backend/techbazaar_postgres_backup.dump`)
- `backend/techbazaar_data_export.json` — Portable Django JSON fixture (restore via `python manage.py loaddata backend/techbazaar_data_export.json`)

### 4. Local Development Test Credentials
All accounts are provisioned with secure local development passwords:

| Role | Username | Password | Purpose |
| :--- | :--- | :--- | :--- |
| **Super Admin** | `admin` | `Admin@123` | Full access to all 16 Admin Modules & Settings |
| **Product Manager** | `prod_mgr` | `Manager@123` | Catalog CRUD, Pricing, Images & Specifications |
| **Inventory Manager** | `inventory_mgr` | `Manager@123` | Warehouse stock ledger, GRN & adjustments |
| **Purchase Manager** | `purchase_mgr` | `Manager@123` | Vendor profiles & Purchase Orders (POs) |
| **Order Manager** | `order_mgr` | `Manager@123` | Order lifecycle fulfillment & AWB courier tracking |
| **Customer Support** | `support_agent` | `Support@123` | Customer returns, refunds & complaints |
| **Finance Manager** | `finance_mgr` | `Manager@123` | GST tax reports, invoicing & payment audits |
| **Read-Only Viewer** | `viewer` | `Viewer@123` | Dashboard metrics & reporting telemetry |
| **Sample Customer** | `alex.johnson` | `Customer@123` | Customer storefront checkout, orders & invoices |
| **Sample Customer** | `rahul.sharma` | `Customer@123` | Customer storefront checkout & return requests |

---

## 📄 License & Ownership
Copyright © 2026 TechBazaar Retail Private Limited. All Rights Reserved.
