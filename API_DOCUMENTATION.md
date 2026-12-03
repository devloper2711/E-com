# TechBazaar E-Commerce API Documentation

**Base URL**: `http://127.0.0.1:8000/api/` (configure via `VITE_API_BASE_URL` in frontend)  
**Authentication**: JWT Bearer Token (`Authorization: Bearer <access_token>`)  
**Content-Type**: `application/json` (or `multipart/form-data` for file uploads)

---

## 1. Health Check
- **`GET /api/health/`** (AllowAny)  
  Returns database connectivity status.  
  **Response `200 OK`**: `{"status": "ok", "database": "connected"}` (`503` if DB unreachable)

---

## 2. Authentication & User Management (`/api/accounts/`)

| Endpoint | Method | Auth / Permission | Request Body | Response |
| :--- | :--- | :--- | :--- | :--- |
| `/api/accounts/register/` | `POST` | AllowAny (throttled `auth`) | `{username, email, password, first_name, last_name?, phone?}` | `201`: `{user, access, refresh, message}` |
| `/api/accounts/login/` | `POST` | AllowAny (throttled `auth`) | `{username, password}` | `200`: `{access, refresh, user, must_change_password}` |
| `/api/accounts/refresh/` | `POST` | AllowAny | `{refresh}` | `200`: `{access}` |
| `/api/accounts/logout/` | `POST` | AllowAny | `{}` | `200`: `{message}` |
| `/api/accounts/google/config/` | `GET` | AllowAny | — | `200`: `{google_client_id, enabled}` |
| `/api/accounts/google/` | `POST` | AllowAny | `{credential}` | `200`: `{needs_profile_completion, ...}` or `{access, refresh, user}` |
| `/api/accounts/google/complete/` | `POST` | AllowAny | `{onboarding_token, first_name, last_name?, phone, password, username?}` | `200`: `{user, access, refresh, message}` |
| `/api/accounts/change-password/` | `POST` | IsAuthenticated | `{current_password, new_password}` | `200`: `{message, user}` |
| `/api/accounts/password-reset/` | `POST` | AllowAny (throttled `auth`) | `{email}` | `200` (if SMTP configured) or `503` |
| `/api/accounts/password-reset/confirm/` | `POST` | AllowAny (throttled `auth`) | `{uid, token, new_password}` | `200`: `{message}` |
| `/api/accounts/profile/` | `GET`, `PUT` | IsAuthenticated | `PUT`: `{first_name?, last_name?, email?, phone?, avatar?}` | `200`: User profile JSON |
| `/api/accounts/recently-viewed/` | `GET`, `POST` | IsAuthenticated | `POST`: `{product_id}` | `200`: Product list / `{status: "recorded"}` |
| `/api/accounts/addresses/` | `GET`, `POST` | IsAuthenticated | `POST`: `{full_name, phone, street_address, city, state, postal_code, is_default?}` | `200` list / `201` created Address |
| `/api/accounts/addresses/<id>/` | `PUT`, `DELETE` | IsAuthenticated (owner) | `PUT`: partial/full Address fields | `200` updated / `204` deleted |
| `/api/accounts/admin/customers/` | `GET` | IsAdminOrViewer | Query: `?search=&role=&status=` | `200`: User list with `orders_count`, `total_spent` |
| `/api/accounts/admin/customers/<id>/` | `GET`, `PUT` | `GET`: IsAdminOrViewer; `PUT`: SuperAdmin | `PUT`: `{role?, is_active?}` | `200`: Customer profile, addresses & orders |
| `/api/accounts/admin/audit-logs/` | `GET` | IsSuperAdminUser | — | `200`: Paginated audit log entries |

---

## 3. Categories & Brands (`/api/categories/`, `/api/brands/`)

| Endpoint | Method | Auth / Permission | Request Body / Query | Response |
| :--- | :--- | :--- | :--- | :--- |
| `/api/categories/` | `GET` | AllowAny | Query: `?parents_only=true` | `200`: Paginated/list categories |
| `/api/categories/` | `POST` | CanManageProducts | `{name, slug, parent?, description?, image?, image_file?, icon?, display_order?, is_active?}` | `201`: Created Category |
| `/api/categories/<id_or_slug>/` | `GET` | AllowAny | — | `200`: Category details + `subcategories` |
| `/api/categories/<id_or_slug>/` | `PUT`, `PATCH`, `DELETE` | CanManageProducts | Partial/full category fields | `200` / `204` (`400` if products linked) |
| `/api/brands/` | `GET` | AllowAny | — | `200`: Paginated/list brands |
| `/api/brands/` | `POST` | CanManageProducts | `{name, slug, logo?, logo_file?, description?, display_order?, is_featured?, is_active?}` | `201`: Created Brand |
| `/api/brands/<id_or_slug>/` | `GET` | AllowAny | — | `200`: Brand details |
| `/api/brands/<id_or_slug>/` | `PUT`, `PATCH`, `DELETE` | CanManageProducts | Partial/full brand fields | `200` / `204` (`400` if products linked) |

---

## 4. Products, Images & Variants (`/api/products/`)

| Endpoint | Method | Auth / Permission | Request Body / Query | Response |
| :--- | :--- | :--- | :--- | :--- |
| `/api/products/` | `GET` | AllowAny | Query: `?q=&search=&brand=&category=&min_price=&max_price=&discount=&discounted_only=&rating=&in_stock=&featured=&bestseller=&trending=&new_arrival=&special_offer=&sort=(newest|price_low|price_high|rating|popularity|discount|best_selling)&page=` | `200`: Paginated `{count, next, previous, results}` |
| `/api/products/suggestions/` | `GET` | AllowAny | Query: `?q=<min 2 chars>` | `200`: `{products, categories, brands}` |
| `/api/products/detail/<id_or_slug>/` | `GET` | AllowAny | — | `200`: Full product, images, specs, variants, `related_products`, `frequently_bought_together` |
| `/api/products/admin/all/` | `GET`, `POST` | CanManageProducts | `GET`: `?search=&category=&brand=`; `POST`: product payload (`use_selling_price`, `original_price`, `discounted_price`, `specifications`, `images`) | `200` list / `201` created |
| `/api/products/admin/<id>/` | `GET`, `PUT`, `DELETE` | CanManageProducts | `PUT`: partial/full product fields | `200` / `204` |
| `/api/products/admin/<id>/duplicate/` | `POST` | CanManageProducts | `{}` | `201`: Cloned draft product |
| `/api/products/admin/<id>/toggle-active/` | `POST` | CanManageProducts | `{}` | `200`: Updated product |
| `/api/products/admin/<id>/upload-image/` | `POST` | CanManageProducts | Multipart `{image_file?, image_url?, alt_text?, display_order?, is_primary?}` | `201`: `ProductImage` |
| `/api/products/admin/<id>/images/<img_id>/` | `PUT`, `DELETE` | CanManageProducts | `PUT`: `{is_primary?, display_order?, alt_text?}` | `200` / `204` |
| `/api/products/admin/<id>/variants/` | `GET`, `POST` | CanManageProducts | `POST`: `{name, sku, price_modifier?, stock_quantity?, is_active?}` | `200` / `201` |
| `/api/products/admin/<id>/variants/<var_id>/` | `PUT`, `DELETE` | CanManageProducts | `PUT`: partial/full variant fields | `200` / `204` |

---

## 5. Shopping Cart (`/api/cart/`)

| Endpoint | Method | Auth / Permission | Request Body | Response |
| :--- | :--- | :--- | :--- | :--- |
| `/api/cart/` | `GET` | IsAuthenticated | — | `200`: `{cart_id, items, total_items, original_subtotal, subtotal, discount_savings, delivery_charge, free_shipping_threshold, tax_included, grand_total}` |
| `/api/cart/add/` | `POST` | IsAuthenticated | `{product_id, quantity?, variant_id?}` | `200`: `{message}` (`400` on insufficient stock) |
| `/api/cart/item/<item_id>/` | `PUT` | IsAuthenticated | `{quantity}` | `200`: `{message}` |
| `/api/cart/item/<item_id>/delete/` | `DELETE` | IsAuthenticated | — | `200`: `{message}` |
| `/api/cart/clear/` | `POST` | IsAuthenticated | `{}` | `200`: `{message}` |

---

## 6. Wishlist (`/api/wishlist/`)

| Endpoint | Method | Auth / Permission | Request Body | Response |
| :--- | :--- | :--- | :--- | :--- |
| `/api/wishlist/` | `GET` | IsAuthenticated | — | `200`: `{count, items}` |
| `/api/wishlist/toggle/` | `POST` | IsAuthenticated | `{product_id}` | `200`: `{status: "added"|"removed", message}` |
| `/api/wishlist/item/<item_id>/` | `DELETE` | IsAuthenticated | — | `200`: `{message}` |
| `/api/wishlist/item/<item_id>/move-to-cart/` | `POST` | IsAuthenticated | `{}` | `200`: `{message}` (transactional add-to-cart + remove from wishlist) |

---

## 7. Coupons & Promotions (`/api/coupons/`)

| Endpoint | Method | Auth / Permission | Request Body | Response |
| :--- | :--- | :--- | :--- | :--- |
| `/api/coupons/available/` | `GET` | AllowAny | — | `200`: List of active, non-expired coupons |
| `/api/coupons/apply/` & `/api/coupons/validate/` | `POST` | IsAuthenticated | `{code, subtotal?}` | `200`: `{code, discount, discount_type, discount_value, message}` |
| `/api/coupons/remove/` | `POST` | IsAuthenticated | `{}` | `200`: `{code: "", discount: 0.0, message}` |
| `/api/coupons/admin/` | `GET`, `POST` | CanManageMarketing | `{code, discount_type, discount_value, min_purchase, max_discount, start_date?, expiry_date?, usage_limit?, per_customer_limit?, first_order_only?, is_active?}` | `200` / `201` |
| `/api/coupons/admin/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | CanManageMarketing | Partial/full coupon fields | `200` / `204` |
| `/api/coupons/promotions/active/` | `GET` | AllowAny | — | `200`: Currently live promotions |
| `/api/coupons/promotions/admin/` | `GET`, `POST` | CanManageMarketing | Promotion payload | `200` / `201` |
| `/api/coupons/promotions/admin/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | CanManageMarketing | Partial/full promotion fields | `200` / `204` |

---

## 8. Checkout, Orders, Returns, Invoices & Pincode (`/api/orders/`)

| Endpoint | Method | Auth / Permission | Request Body / Query | Response |
| :--- | :--- | :--- | :--- | :--- |
| `/api/orders/pincode-check/` | `GET` | AllowAny | Query: `?pincode=560001` | `200`: `{serviceable, pincode, estimated_days, estimated_delivery_date, courier_partner, cod_available, message}` |
| `/api/orders/checkout/summary/` | `POST` | IsAuthenticated | `{state?, shipping_method?, coupon_code?, items?}` | `200`: `{stock_valid, stock_issues, total_items, original_subtotal, subtotal, discount_amount, coupon_valid, coupon_error, delivery_charge, is_interstate, taxable_amount, gst_amount, cgst_amount, sgst_amount, igst_amount, grand_total}` |
| `/api/orders/checkout/` | `POST` | IsAuthenticated | `{full_name, phone, street_address, city, state, postal_code, billing_full_name?, billing_street_address?, billing_city?, billing_state?, billing_postal_code?, shipping_method?, payment_method, coupon_code?, items?}` | `201`: `{message, gateway_configured, order}` |
| `/api/orders/my-orders/` | `GET` | IsAuthenticated | — | `200`: Customer's orders list |
| `/api/orders/detail/<order_number>/` | `GET` | IsAuthenticated (owner or staff) | — | `200`: Full order details + `status_history` + `shipment` |
| `/api/orders/detail/<order_number>/invoice/` | `GET` | IsAuthenticated (owner or staff) | — | `200`: Structured GST Tax Invoice JSON |
| `/api/orders/detail/<order_number>/cancel/` | `POST` | IsAuthenticated (owner) | `{}` | `200`: Restores stock & issues Credit Note |
| `/api/orders/detail/<order_number>/return/` | `POST` | IsAuthenticated (owner) | `{reason, description}` | `201`: Created `ReturnRequest` |
| `/api/orders/documents/<document_number>/` | `GET` | IsAuthenticated (owner or staff) | — | `200`: `BillingDocument` JSON |
| `/api/orders/documents/<document_number>/print/` | `GET` | IsAuthenticated (owner or staff) | — | `200`: Printable A4 `text/html` document |
| `/api/orders/admin/all/` | `GET` | CanManageOrders | Query: `?with_summary=1&export=csv&order_id=&product=&sku=&category=&brand=&customer=&status=&payment_status=&payment_method=&delivery_status=&start_date=&end_date=` | `200`: Orders list / `{orders, summary}` / CSV |
| `/api/orders/admin/<id>/status/` | `PUT` | CanManageOrders | `{status?, payment_status?, internal_notes?}` | `200`: Updated Order |
| `/api/orders/admin/<id>/shipment/` | `PUT` | CanManageOrders | `{courier_name?, tracking_number?, tracking_url?, status?, notes?}` | `200`: Updated Shipment |
| `/api/orders/admin/returns/` | `GET` | CanManageSupport | — | `200`: Return requests list |
| `/api/orders/admin/returns/<id>/` | `PUT` | CanManageSupport | `{status, admin_notes?}` | `200`: Updated ReturnRequest |
| `/api/orders/admin/refunds/` | `GET` | CanManageOrders | — | `200`: Refunds list |
| `/api/orders/admin/refunds/<id>/` | `PUT` | CanManageOrders | `{status}` | `200`: Updated Refund |
| `/api/orders/admin/documents/` | `GET` | CanManageOrders | Query: `?type=&order_number=&document_number=&customer=` | `200`: Billing documents list |
| `/api/orders/admin/documents/<document_number>/cancel/` | `POST` | CanManageOrders | `{reason?}` | `200`: `{message, credit_note}` |

---

## 9. Payments (`/api/payments/`) — Gateway Ready (No Live Gateway Connected)

| Endpoint | Method | Auth / Permission | Request Body | Response |
| :--- | :--- | :--- | :--- | :--- |
| `/api/payments/gateway-status/` | `GET` | AllowAny | — | `200`: `{online_payments_active, razorpay_configured, stripe_configured, cod_enabled, message}` |
| `/api/payments/admin/all/` | `GET` | Admin / CanManageOrders | Query: `?status=&method=&search=` | `200`: Payment records list |
| `/api/payments/admin/<id>/status/` | `PUT` | Admin / CanManageOrders | `{status, notes?}` | `200`: Updated Payment |
| `/api/payments/admin/<id>/refund/` | `POST` | Admin / CanManageOrders | `{reason?}` | `200`: `{message, refund_id, payment}` |
| `/api/payments/razorpay/create-order/` | `POST` | IsAuthenticated | `{order_number}` | `503` when gateway not configured |
| `/api/payments/razorpay/verify/` | `POST` | IsAuthenticated | `{order_number, razorpay_order_id, razorpay_payment_id, razorpay_signature}` | `503` when gateway not configured |
| `/api/payments/razorpay/webhook/` | `POST` | AllowAny | Webhook payload + `X-Razorpay-Signature` | `503` when gateway not configured |

---

## 10. Reviews & Ratings (`/api/reviews/`)

| Endpoint | Method | Auth / Permission | Request Body | Response |
| :--- | :--- | :--- | :--- | :--- |
| `/api/reviews/product/<product_id>/` | `GET` | AllowAny | — | `200`: Approved product reviews |
| `/api/reviews/product/<product_id>/create/` | `POST` | IsAuthenticated | `{rating (1-5), title?, comment}` | `201`: Created/updated review (`is_verified_purchase` computed from orders) |
| `/api/reviews/<id>/` | `PUT`, `PATCH`, `DELETE` | IsAuthenticated (author) | `PUT`: `{rating?, title?, comment?}` | `200` updated / `204` deleted |
| `/api/reviews/admin/all/` | `GET` | CanManageSupport | — | `200`: All reviews |
| `/api/reviews/admin/<id>/status/` | `PUT`, `DELETE` | CanManageSupport | `PUT`: `{status: "pending"|"approved"|"rejected"}` | `200` / `204` |

---

## 11. Inventory & Procurement (`/api/inventory/`)

| Endpoint | Method | Auth / Permission | Request Body | Response |
| :--- | :--- | :--- | :--- | :--- |
| `/api/inventory/admin/` | `GET` | CanManageInventory | — | `200`: Inventory stock list |
| `/api/inventory/admin/<product_id>/adjust/` | `POST` | CanManageInventory | `{quantity?, new_stock?, movement_type?, notes?, reference?}` | `201`: `StockMovement` |
| `/api/inventory/admin/movements/` | `GET` | CanManageInventory | — | `200`: Stock movement ledger |
| `/api/inventory/admin/suppliers/` | `GET`, `POST` | CanManageInventory | `{name, contact_person?, phone, email, address?, gstin?}` | `200` / `201` |
| `/api/inventory/admin/suppliers/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | CanManageInventory | Supplier fields | `200` / `204` |
| `/api/inventory/admin/purchases/` | `GET`, `POST` | CanManageInventory | `POST`: `{supplier, notes?, expected_delivery?, items: [{product, quantity, unit_price, tax_rate?}]}` | `200` / `201` |
| `/api/inventory/admin/purchases/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | CanManageInventory | PO fields | `200` / `204` |
| `/api/inventory/admin/purchases/<id>/receive/` | `POST` | CanManageInventory | `{items?: [{item_id, received_qty}], notes?}` | `200`: Updated PO + stock incremented |

---

## 12. Dashboard, CMS, Reports, Notifications & Support (`/api/dashboard/`)

| Endpoint | Method | Auth / Permission | Request Body / Query | Response |
| :--- | :--- | :--- | :--- | :--- |
| `/api/dashboard/stats/` | `GET` | IsAdminOrViewer | Query: `?range=(today|yesterday|7d|30d|this_month|prev_month|this_year|all|custom)&start_date=&end_date=` | `200`: Live overview metrics, `sales_chart`, `category_sales`, `product_performance` |
| `/api/dashboard/reports/` | `GET` | IsAdminOrViewer | Query: same date range params | `200`: Financial summary, GST totals, KPIs, product/category/brand/customer/payment breakdowns |
| `/api/dashboard/reports/export/` | `GET` | IsAdminOrViewer | Query: `?type=(sales|products|categories|customers|inventory|tax)` | `200`: `text/csv` download |
| `/api/dashboard/banners/` | `GET`, `POST` | `GET`: AllowAny; `POST`: CanManageMarketing | Banner payload | `200` / `201` |
| `/api/dashboard/banners/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | `GET`: AllowAny; write: CanManageMarketing | Banner payload | `200` / `204` |
| `/api/dashboard/settings/` | `GET`, `PUT` | `GET`: AllowAny; `PUT`: IsSuperAdminUser | `WebsiteSetting` fields | `200` (`razorpay_key_secret` stripped unless superuser/super_admin) |
| `/api/dashboard/notifications/` | `GET` | IsAuthenticated | Query: `?scope=customer|admin` | `200`: `{unread_count, notifications}` |
| `/api/dashboard/notifications/read-all/` | `POST` | IsAuthenticated | `{scope?}` | `200`: `{status: "ok"}` |
| `/api/dashboard/notifications/<id>/read/` | `POST` | IsAuthenticated | `{}` | `200`: `{status: "ok"}` |
| `/api/dashboard/newsletter/` | `POST` | AllowAny | `{email}` | `201` / `200` |
| `/api/dashboard/reviews/public/` | `GET` | AllowAny | — | `200`: Top approved reviews |
| `/api/dashboard/contact/` | `POST` | AllowAny | `{name, email, phone?, subject?, message}` | `201`: `{ticket_number, message, ticket}` |
| `/api/dashboard/admin/contact/` | `GET` | CanManageSupport | — | `200`: Support tickets list |
| `/api/dashboard/admin/contact/<id>/` | `PUT` | CanManageSupport | `{status: "new"|"in_progress"|"resolved", admin_notes?}` | `200`: Updated ticket |
