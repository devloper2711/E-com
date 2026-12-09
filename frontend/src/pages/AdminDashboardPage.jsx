import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  Package,
  ShoppingCart,
  Users,
  Tag,
  Boxes,
  Plus,
  Trash2,
  Edit2,
  Search,
  TrendingUp,
  RefreshCw,
  ShieldAlert,
  FolderTree,
  Award,
  RotateCcw,
  Sparkles,
  Settings,
  FileText,
  Images,
  CreditCard,
  BarChart3,
  Bell,
  UserCog,
  LogOut,
  Copy,
  Power,
  Menu,
  X,
  Lock,
  Check,
  Building2,
  Star,
  Layers
} from 'lucide-react';
import api, { resolveMediaUrl, toArray } from '../api/axios';
import { useAuth } from '../context/AuthContext';
import ImageManagerModal from '../components/ImageManagerModal';
import AdminOrdersSection from '../components/admin/AdminOrdersSection';
import AdminPromotionsSection from '../components/admin/AdminPromotionsSection';
import AdminAnalyticsSection from '../components/admin/AdminAnalyticsSection';
import AdminCustomersSection from '../components/admin/AdminCustomersSection';

const AdminDashboardPage = () => {
  const { user, isAdmin, mustChangePassword, changePassword, updateProfile, logout } = useAuth();
  const navigate = useNavigate();
  const userRole = user?.role || (user?.is_superuser ? 'super_admin' : 'staff');
  const isSuperAdmin = userRole === 'super_admin' || !!user?.is_superuser;

  const [activeTab, setActiveTab] = useState('overview');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  // Forced password change state
  const [forcePwdForm, setForcePwdForm] = useState({ current_password: '', new_password: '', confirm_password: '' });
  const [forcePwdErr, setForcePwdErr] = useState('');
  const [forcePwdBusy, setForcePwdBusy] = useState(false);

  // Overview stats & date filters
  const [overviewRange, setOverviewRange] = useState('30d');
  const [overviewStart, setOverviewStart] = useState('');
  const [overviewEnd, setOverviewEnd] = useState('');
  const [stats, setStats] = useState(null);
  const [loadingStats, setLoadingStats] = useState(true);

  // Catalog: Products, Brands, Categories
  const [products, setProducts] = useState([]);
  const [brands, setBrands] = useState([]);
  const [categories, setCategories] = useState([]);
  const [productSearch, setProductSearch] = useState('');
  const [showProductModal, setShowProductModal] = useState(false);
  const [editingProduct, setEditingProduct] = useState(null);
  const [galleryProduct, setGalleryProduct] = useState(null);
  const [variantProduct, setVariantProduct] = useState(null);
  const [editingVariantId, setEditingVariantId] = useState(null);
  const [variantForm, setVariantForm] = useState({ name: '', sku: '', price_modifier: 0, stock_quantity: 10, is_active: true });

  // Category & Brand modals
  const [showBrandModal, setShowBrandModal] = useState(false);
  const [editingBrand, setEditingBrand] = useState(null);
  const [brandForm, setBrandForm] = useState({ name: '', slug: '', logo: '', logo_file: null, description: '', display_order: 0, is_featured: false, is_active: true });

  const [showCategoryModal, setShowCategoryModal] = useState(false);
  const [editingCategory, setEditingCategory] = useState(null);
  const [categoryForm, setCategoryForm] = useState({ name: '', slug: '', parent: '', image: '', image_file: null, description: '', icon: 'Headphones', display_order: 0, is_active: true });

  // Inventory, Suppliers, POs
  const [inventorySubTab, setInventorySubTab] = useState('stock');
  const [stockMovements, setStockMovements] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [purchaseOrders, setPurchaseOrders] = useState([]);
  const [showSupplierModal, setShowSupplierModal] = useState(false);
  const [supplierForm, setSupplierForm] = useState({ name: '', contact_person: '', email: '', phone: '', address: '', gstin: '' });
  const [showPOModal, setShowPOModal] = useState(false);
  const [poForm, setPoForm] = useState({ supplier: '', notes: '', items: [{ product: '', quantity: 10, unit_price: 1000 }] });

  // Coupons
  const [coupons, setCoupons] = useState([]);
  const [showCouponModal, setShowCouponModal] = useState(false);
  const [editingCoupon, setEditingCoupon] = useState(null);
  const [couponForm, setCouponForm] = useState({
    code: '',
    discount_type: 'percentage',
    discount_value: 10,
    min_purchase: 499,
    max_discount: 500,
    usage_limit: 1000,
    per_customer_limit: 1,
    first_order_only: false,
    start_date: '',
    expiry_date: '',
    is_active: true,
  });

  // Payments & Returns & Refunds
  const [payments, setPayments] = useState([]);
  const [paymentSearch, setPaymentSearch] = useState('');
  const [paymentFilterStatus, setPaymentFilterStatus] = useState('');
  const [returnRequests, setReturnRequests] = useState([]);
  const [refunds, setRefunds] = useState([]);

  // Billing Documents
  const [billingDocuments, setBillingDocuments] = useState([]);
  const [docTypeFilter, setDocTypeFilter] = useState('all');

  // Notifications
  const [notifications, setNotifications] = useState([]);
  const [unreadNotifs, setUnreadNotifs] = useState(0);

  // Settings + Sub-sections (CMS, Reviews, Audit)
  const [settingsSubTab, setSettingsSubTab] = useState('general');
  const [settings, setSettings] = useState(null);
  const [settingsSaved, setSettingsSaved] = useState(false);
  const [banners, setBanners] = useState([]);
  const [showBannerModal, setShowBannerModal] = useState(false);
  const [editingBanner, setEditingBanner] = useState(null);
  const [bannerForm, setBannerForm] = useState({ title: '', subtitle: '', image_url: '', button_text: 'Shop Now', button_link: '/products', display_order: 0, is_active: true });
  const [reviews, setReviews] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [supportTickets, setSupportTickets] = useState([]);

  // Admin Profile form
  const [adminProfileForm, setAdminProfileForm] = useState({
    first_name: user?.first_name || '',
    last_name: user?.last_name || '',
    email: user?.email || '',
    phone: user?.phone || '',
  });
  const [adminPwdForm, setAdminPwdForm] = useState({ current_password: '', new_password: '' });
  const [profileMsg, setProfileMsg] = useState('');

  // Product Form State with Automatic MRP & Selling Price Calculator
  const initialProductForm = {
    name: '',
    brand: '',
    category: '',
    subcategory: '',
    model_number: '',
    sku: '',
    barcode: '',
    hsn_code: '8518',
    short_description: '',
    description: '',
    purchase_price: '1200',
    original_price: '2999',
    discounted_price: '1999',
    gst_rate: '18.00',
    tax_inclusive: true,
    color: 'Midnight Black',
    weight: '',
    dimensions: '',
    stock_quantity: 25,
    min_stock_alert: 5,
    warranty: '1 Year Manufacturer Warranty',
    is_featured: false,
    is_bestseller: false,
    is_trending: false,
    is_new_arrival: true,
    is_special_offer: false,
    status: 'published',
    is_active: true,
    image_url: '',
    spec_bluetooth: 'v5.3',
    spec_playtime: '36 Hours',
    spec_driver: '12mm Dynamic',
    spec_anc: 'Active Noise Cancellation',
  };
  const [productForm, setProductForm] = useState(initialProductForm);

  // Automatic Pricing & Discount Calculator values
  const mrpNum = Math.max(0, Number(productForm.original_price) || 0);
  const sellNum = Math.max(0, Number(productForm.discounted_price) || 0);
  const priceError =
    mrpNum <= 0
      ? 'Original Price (MRP) must be greater than 0.'
      : sellNum > mrpNum
      ? 'Selling Price cannot exceed Original Price (MRP).'
      : '';
  const calcDiscountAmount = Math.max(0, mrpNum - Math.min(sellNum, mrpNum));
  const calcDiscountPct = mrpNum > 0 ? Math.round((calcDiscountAmount / mrpNum) * 100) : 0;

  const fetchStats = useCallback(async () => {
    setLoadingStats(true);
    try {
      const params = new URLSearchParams({ range: overviewRange });
      if (overviewRange === 'custom' && overviewStart && overviewEnd) {
        params.set('start_date', overviewStart);
        params.set('end_date', overviewEnd);
      }
      const res = await api.get(`dashboard/stats/?${params.toString()}`);
      setStats(res.data);
    } catch (err) {
      console.error('Failed to load stats', err);
    } finally {
      setLoadingStats(false);
    }
  }, [overviewRange, overviewStart, overviewEnd]);

  const fetchCatalogMeta = useCallback(async () => {
    try {
      const [pRes, bRes, cRes] = await Promise.all([
        api.get('products/admin/all/'),
        api.get('brands/'),
        api.get('categories/'),
      ]);
      setProducts(toArray(pRes.data));
      setBrands(toArray(bRes.data));
      setCategories(toArray(cRes.data));
    } catch (err) {
      console.error(err);
    }
  }, []);

  const fetchNotifications = useCallback(async () => {
    try {
      const res = await api.get('dashboard/notifications/?scope=admin');
      setNotifications(res.data.notifications || []);
      setUnreadNotifs(res.data.unread_count || 0);
    } catch {
      // ignore
    }
  }, []);

  useEffect(() => {
    if (!isAdmin) return;
    fetchCatalogMeta();
    fetchNotifications();
  }, [isAdmin, fetchCatalogMeta, fetchNotifications]);

  useEffect(() => {
    if (!isAdmin) return;
    if (overviewRange !== 'custom' || (overviewStart && overviewEnd)) {
      fetchStats();
    }
  }, [isAdmin, fetchStats, overviewRange, overviewStart, overviewEnd]);

  useEffect(() => {
    if (!isAdmin) return;
    if (activeTab === 'products') fetchCatalogMeta();
    if (activeTab === 'inventory') {
      fetchCatalogMeta();
      api.get('inventory/admin/movements/').then((r) => setStockMovements(r.data.results || r.data || [])).catch(() => {});
      api.get('inventory/admin/suppliers/').then((r) => setSuppliers(r.data.results || r.data || [])).catch(() => {});
      api.get('inventory/admin/purchases/').then((r) => setPurchaseOrders(r.data.results || r.data || [])).catch(() => {});
    }
    if (activeTab === 'coupons') api.get('coupons/admin/').then((r) => setCoupons(r.data.results || r.data || [])).catch(() => {});
    if (activeTab === 'payments') api.get('payments/admin/all/').then((r) => setPayments(r.data.results || r.data || [])).catch(() => {});
    if (activeTab === 'returns') {
      api.get('orders/admin/returns/').then((r) => setReturnRequests(r.data.results || r.data || [])).catch(() => {});
      api.get('orders/admin/refunds/').then((r) => setRefunds(r.data.results || r.data || [])).catch(() => {});
    }
    if (activeTab === 'reports') api.get('orders/admin/documents/').then((r) => setBillingDocuments(r.data.results || r.data || [])).catch(() => {});
    if (activeTab === 'notifications') fetchNotifications();
    if (activeTab === 'settings') {
      api.get('dashboard/settings/').then((r) => setSettings(r.data)).catch(() => {});
      api.get('dashboard/banners/').then((r) => setBanners(r.data.results || r.data || [])).catch(() => {});
      api.get('reviews/admin/all/').then((r) => setReviews(r.data.results || r.data || [])).catch(() => {});
      api.get('accounts/admin/audit-logs/').then((r) => setAuditLogs(r.data.results || r.data || [])).catch(() => {});
      api.get('dashboard/admin/contact/').then((r) => setSupportTickets(r.data.results || r.data || [])).catch(() => {});
    }
  }, [activeTab, isAdmin, fetchCatalogMeta, fetchNotifications]);

  // Forced password change handler
  const handleForcedPasswordSubmit = async (e) => {
    e.preventDefault();
    setForcePwdErr('');
    if (forcePwdForm.new_password !== forcePwdForm.confirm_password) {
      setForcePwdErr('New passwords do not match.');
      return;
    }
    setForcePwdBusy(true);
    try {
      await changePassword(forcePwdForm.current_password, forcePwdForm.new_password);
    } catch (err) {
      setForcePwdErr(err.response?.data?.error || 'Failed to update temporary password.');
    } finally {
      setForcePwdBusy(false);
    }
  };

  if (!isAdmin) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center space-y-4">
        <ShieldAlert className="w-16 h-16 text-rose-500 mx-auto" />
        <h2 className="text-xl font-bold text-slate-800">Administrator Privileges Required</h2>
        <p className="text-xs text-slate-500">Please sign in with an authorized staff or administrator account.</p>
      </div>
    );
  }

  if (mustChangePassword) {
    return (
      <div className="max-w-md mx-auto px-4 py-16">
        <div className="bg-white rounded-3xl border border-amber-300 p-8 shadow-2xl space-y-5">
          <div className="text-center space-y-2">
            <div className="w-12 h-12 rounded-full bg-amber-100 text-amber-700 flex items-center justify-center mx-auto">
              <Lock className="w-6 h-6" />
            </div>
            <h1 className="text-xl font-black text-slate-900">Change Temporary Admin Password</h1>
            <p className="text-xs text-slate-600">
              For security, you must replace the initial temporary password before accessing the Admin Dashboard.
            </p>
          </div>
          {forcePwdErr && (
            <div role="alert" className="p-3 bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold rounded-xl">
              {forcePwdErr}
            </div>
          )}
          <form onSubmit={handleForcedPasswordSubmit} className="space-y-3 text-xs">
            <div>
              <label className="block font-semibold mb-1">Current Temporary Password</label>
              <input type="password" required value={forcePwdForm.current_password} onChange={(e) => setForcePwdForm({ ...forcePwdForm, current_password: e.target.value })} className="w-full p-2.5 border rounded-xl" />
            </div>
            <div>
              <label className="block font-semibold mb-1">New Strong Password</label>
              <input type="password" minLength={8} required value={forcePwdForm.new_password} onChange={(e) => setForcePwdForm({ ...forcePwdForm, new_password: e.target.value })} className="w-full p-2.5 border rounded-xl" />
            </div>
            <div>
              <label className="block font-semibold mb-1">Confirm New Password</label>
              <input type="password" minLength={8} required value={forcePwdForm.confirm_password} onChange={(e) => setForcePwdForm({ ...forcePwdForm, confirm_password: e.target.value })} className="w-full p-2.5 border rounded-xl" />
            </div>
            <button type="submit" disabled={forcePwdBusy} className="w-full py-3 bg-[#FFBE00] hover:bg-[#E5A800] text-black font-black rounded-xl uppercase">
              {forcePwdBusy ? 'Updating...' : 'Set New Password & Enter Dashboard'}
            </button>
          </form>
        </div>
      </div>
    );
  }

  // Handlers
  const handleProductSubmit = async (e) => {
    e.preventDefault();
    if (priceError) {
      alert(priceError);
      return;
    }
    try {
      const payload = {
        name: productForm.name,
        brand: productForm.brand || brands[0]?.id,
        category: productForm.category || categories[0]?.id,
        subcategory: productForm.subcategory || null,
        model_number: productForm.model_number,
        sku: productForm.sku,
        barcode: productForm.barcode,
        hsn_code: productForm.hsn_code || '8518',
        short_description: productForm.short_description,
        description: productForm.description,
        purchase_price: parseFloat(productForm.purchase_price || 0),
        original_price: mrpNum,
        discounted_price: sellNum,
        use_selling_price: true,
        gst_rate: parseFloat(productForm.gst_rate || 18),
        tax_inclusive: productForm.tax_inclusive,
        color: productForm.color,
        weight: productForm.weight,
        dimensions: productForm.dimensions,
        stock_quantity: parseInt(productForm.stock_quantity, 10) || 0,
        min_stock_alert: parseInt(productForm.min_stock_alert, 10) || 5,
        warranty: productForm.warranty,
        is_featured: productForm.is_featured,
        is_bestseller: productForm.is_bestseller,
        is_trending: productForm.is_trending,
        is_new_arrival: productForm.is_new_arrival,
        is_special_offer: productForm.is_special_offer,
        status: productForm.status,
        is_active: productForm.is_active,
        specifications: {
          Bluetooth: productForm.spec_bluetooth,
          Playtime: productForm.spec_playtime,
          Driver: productForm.spec_driver,
          ANC: productForm.spec_anc,
        },
      };
      if (productForm.image_url?.trim()) {
        payload.images = [productForm.image_url.trim()];
      }

      if (editingProduct) {
        await api.put(`products/admin/${editingProduct.id}/`, payload);
      } else {
        await api.post('products/admin/all/', payload);
      }
      setShowProductModal(false);
      setEditingProduct(null);
      fetchCatalogMeta();
      fetchStats();
    } catch (err) {
      alert('Error saving product: ' + JSON.stringify(err.response?.data || err.message));
    }
  };

  const handleEditProduct = (p) => {
    setEditingProduct(p);
    setProductForm({
      name: p.name,
      brand: p.brand?.id || brands[0]?.id || '',
      category: p.category?.id || categories[0]?.id || '',
      subcategory: p.subcategory?.id || '',
      model_number: p.model_number || '',
      sku: p.sku,
      barcode: p.barcode || '',
      hsn_code: p.hsn_code || '8518',
      short_description: p.short_description || '',
      description: p.description || '',
      purchase_price: String(p.purchase_price ?? 0),
      original_price: String(p.original_price ?? 0),
      discounted_price: String(p.discounted_price ?? p.original_price ?? 0),
      gst_rate: String(p.gst_rate ?? 18),
      tax_inclusive: p.tax_inclusive ?? true,
      color: p.color || '',
      weight: p.weight || '',
      dimensions: p.dimensions || '',
      stock_quantity: p.stock_quantity,
      min_stock_alert: p.min_stock_alert ?? 5,
      warranty: p.warranty || '1 Year Manufacturer Warranty',
      is_featured: p.is_featured,
      is_bestseller: p.is_bestseller,
      is_trending: p.is_trending,
      is_new_arrival: p.is_new_arrival,
      is_special_offer: p.is_special_offer,
      status: p.status || 'published',
      is_active: p.is_active,
      image_url: '',
      spec_bluetooth: p.specifications?.find((s) => s.key === 'Bluetooth')?.value || 'v5.3',
      spec_playtime: p.specifications?.find((s) => s.key === 'Playtime')?.value || '36 Hours',
      spec_driver: p.specifications?.find((s) => s.key === 'Driver')?.value || '12mm Dynamic',
      spec_anc: p.specifications?.find((s) => s.key === 'ANC')?.value || 'ANC',
    });
    setShowProductModal(true);
  };

  const handleDuplicateProduct = async (id) => {
    try {
      await api.post(`products/admin/${id}/duplicate/`);
      fetchCatalogMeta();
    } catch {
      alert('Failed to duplicate product');
    }
  };

  const handleToggleProductActive = async (id) => {
    try {
      await api.post(`products/admin/${id}/toggle-active/`);
      fetchCatalogMeta();
    } catch {
      alert('Failed to toggle product visibility');
    }
  };

  const handleDeleteProduct = async (id) => {
    if (!window.confirm('Delete this product?')) return;
    try {
      await api.delete(`products/admin/${id}/`);
      fetchCatalogMeta();
      fetchStats();
    } catch {
      alert('Failed to delete product');
    }
  };

  const handleAddVariant = async (e) => {
    e.preventDefault();
    if (!variantProduct) return;
    try {
      if (editingVariantId) {
        await api.put(`products/admin/${variantProduct.id}/variants/${editingVariantId}/`, variantForm);
        setEditingVariantId(null);
      } else {
        await api.post(`products/admin/${variantProduct.id}/variants/`, variantForm);
      }
      setVariantForm({ name: '', sku: `${variantProduct.sku}-V`, price_modifier: 0, stock_quantity: 10, is_active: true });
      const res = await api.get(`products/admin/${variantProduct.id}/`);
      setVariantProduct(res.data);
      fetchCatalogMeta();
    } catch (err) {
      alert(JSON.stringify(err.response?.data || 'Failed to save variant'));
    }
  };

  const handleDeleteVariant = async (varId) => {
    if (!variantProduct) return;
    try {
      await api.delete(`products/admin/${variantProduct.id}/variants/${varId}/`);
      const res = await api.get(`products/admin/${variantProduct.id}/`);
      setVariantProduct(res.data);
      fetchCatalogMeta();
    } catch {
      alert('Failed to delete variant');
    }
  };

  const handleBrandSubmit = async (e) => {
    e.preventDefault();
    const fd = new FormData();
    fd.append('name', brandForm.name);
    fd.append('slug', brandForm.slug);
    fd.append('description', brandForm.description || '');
    fd.append('logo', brandForm.logo || '');
    fd.append('display_order', brandForm.display_order || 0);
    fd.append('is_featured', brandForm.is_featured);
    fd.append('is_active', brandForm.is_active);
    if (brandForm.logo_file) fd.append('logo_file', brandForm.logo_file);
    try {
      if (editingBrand) {
        await api.put(`brands/${editingBrand.id}/`, fd, { headers: { 'Content-Type': 'multipart/form-data' } });
      } else {
        await api.post('brands/', fd, { headers: { 'Content-Type': 'multipart/form-data' } });
      }
      setShowBrandModal(false);
      fetchCatalogMeta();
    } catch (err) {
      alert(JSON.stringify(err.response?.data || 'Failed to save brand'));
    }
  };

  const handleDeleteBrand = async (id) => {
    if (!window.confirm('Delete this brand?')) return;
    try {
      await api.delete(`brands/${id}/`);
      fetchCatalogMeta();
    } catch (err) {
      alert(err.response?.data?.error || 'Cannot delete brand with linked products. Deactivate it instead.');
    }
  };

  const handleCategorySubmit = async (e) => {
    e.preventDefault();
    const fd = new FormData();
    fd.append('name', categoryForm.name);
    fd.append('slug', categoryForm.slug);
    if (categoryForm.parent) fd.append('parent', categoryForm.parent);
    fd.append('description', categoryForm.description || '');
    fd.append('image', categoryForm.image || '');
    fd.append('icon', categoryForm.icon || 'Headphones');
    fd.append('display_order', categoryForm.display_order || 0);
    fd.append('is_active', categoryForm.is_active);
    if (categoryForm.image_file) fd.append('image_file', categoryForm.image_file);
    try {
      if (editingCategory) {
        await api.put(`categories/${editingCategory.id}/`, fd, { headers: { 'Content-Type': 'multipart/form-data' } });
      } else {
        await api.post('categories/', fd, { headers: { 'Content-Type': 'multipart/form-data' } });
      }
      setShowCategoryModal(false);
      fetchCatalogMeta();
    } catch (err) {
      alert(JSON.stringify(err.response?.data || 'Failed to save category'));
    }
  };

  const handleDeleteCategory = async (id) => {
    if (!window.confirm('Delete this category?')) return;
    try {
      await api.delete(`categories/${id}/`);
      fetchCatalogMeta();
    } catch (err) {
      alert(err.response?.data?.error || 'Cannot delete category with linked products. Deactivate it instead.');
    }
  };

  const handleStockAdjust = async (prodId, delta, movementType = 'adjustment') => {
    try {
      await api.post(`inventory/admin/${prodId}/adjust/`, {
        quantity: delta,
        movement_type: movementType,
        notes: delta >= 0 ? 'Warehouse Stock In' : 'Manual Stock Out',
      });
      fetchCatalogMeta();
      api.get('inventory/admin/movements/').then((r) => setStockMovements(r.data.results || r.data || []));
    } catch {
      alert('Failed to adjust stock');
    }
  };

  const handleCouponSubmit = async (e) => {
    e.preventDefault();
    const payload = {
      ...couponForm,
      start_date: couponForm.start_date ? new Date(couponForm.start_date).toISOString() : null,
      expiry_date: couponForm.expiry_date ? new Date(couponForm.expiry_date).toISOString() : null,
    };
    try {
      if (editingCoupon) {
        await api.put(`coupons/admin/${editingCoupon.id}/`, payload);
      } else {
        await api.post('coupons/admin/', payload);
      }
      setShowCouponModal(false);
      api.get('coupons/admin/').then((r) => setCoupons(r.data.results || r.data || []));
    } catch (err) {
      alert(JSON.stringify(err.response?.data || 'Failed to save coupon'));
    }
  };

  const handleDeleteCoupon = async (id) => {
    if (!window.confirm('Delete this coupon?')) return;
    await api.delete(`coupons/admin/${id}/`);
    api.get('coupons/admin/').then((r) => setCoupons(r.data.results || r.data || []));
  };

  const handlePaymentStatusChange = async (paymentId, newStatus) => {
    try {
      await api.put(`payments/admin/${paymentId}/status/`, { status: newStatus });
      api.get('payments/admin/all/').then((r) => setPayments(r.data.results || r.data || []));
    } catch {
      alert('Failed to update payment status');
    }
  };

  const handleRefundPayment = async (paymentId) => {
    const reason = window.prompt('Enter refund reason:');
    if (!reason) return;
    try {
      await api.post(`payments/admin/${paymentId}/refund/`, { reason });
      api.get('payments/admin/all/').then((r) => setPayments(r.data.results || r.data || []));
    } catch {
      alert('Failed to process refund');
    }
  };

  const handleReturnDecision = async (retId, newStatus, adminNotes) => {
    try {
      await api.put(`orders/admin/returns/${retId}/`, { status: newStatus, admin_notes: adminNotes });
      api.get('orders/admin/returns/').then((r) => setReturnRequests(r.data.results || r.data || []));
      api.get('orders/admin/refunds/').then((r) => setRefunds(r.data.results || r.data || []));
    } catch {
      alert('Failed to update return request');
    }
  };

  const handleSettingsSave = async (e) => {
    e.preventDefault();
    try {
      const res = await api.put('dashboard/settings/', settings);
      setSettings(res.data);
      setSettingsSaved(true);
      setTimeout(() => setSettingsSaved(false), 3000);
    } catch {
      alert('Failed to save settings (Super Admin required)');
    }
  };

  const handleBannerSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingBanner) {
        await api.put(`dashboard/banners/${editingBanner.id}/`, bannerForm);
      } else {
        await api.post('dashboard/banners/', bannerForm);
      }
      setShowBannerModal(false);
      api.get('dashboard/banners/').then((r) => setBanners(r.data.results || r.data || []));
    } catch {
      alert('Failed to save banner');
    }
  };

  const handleDeleteBanner = async (id) => {
    if (!window.confirm('Delete this homepage banner?')) return;
    try {
      await api.delete(`dashboard/banners/${id}/`);
      setBanners((prev) => prev.filter((b) => b.id !== id));
    } catch {
      alert('Failed to delete banner');
    }
  };

  const handlePrintBillingDoc = async (docNumber) => {
    try {
      const res = await api.get(`orders/documents/${docNumber}/print/`, { responseType: 'text' });
      const win = window.open('', '_blank');
      if (win) {
        win.document.write(res.data);
        win.document.close();
      }
    } catch {
      alert('Failed to load printable document.');
    }
  };

  const handleCancelBillingDoc = async (docNumber) => {
    if (!window.confirm(`Cancel document ${docNumber} and issue a Credit Note?`)) return;
    try {
      await api.post(`orders/admin/documents/${docNumber}/cancel/`, { reason: 'Administrative cancellation' });
      const r = await api.get('orders/admin/documents/');
      setBillingDocuments(r.data.results || r.data || []);
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to cancel billing document');
    }
  };

  const handleUpdateTicketStatus = async (id, newStatus) => {
    try {
      const res = await api.put(`dashboard/admin/contact/${id}/`, { status: newStatus });
      setSupportTickets((prev) => prev.map((t) => (t.id === id ? res.data : t)));
    } catch {
      alert('Failed to update ticket status');
    }
  };

  const sidebarItems = [
    { id: 'overview', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'products', label: 'Products', icon: Package },
    { id: 'categories', label: 'Categories', icon: FolderTree },
    { id: 'brands', label: 'Brands', icon: Award },
    { id: 'inventory', label: 'Inventory', icon: Boxes },
    { id: 'orders', label: 'Orders', icon: ShoppingCart },
    { id: 'customers', label: 'Customers', icon: Users },
    { id: 'promotions', label: 'Sales & Promotions', icon: Sparkles },
    { id: 'coupons', label: 'Coupons', icon: Tag },
    { id: 'payments', label: 'Payments', icon: CreditCard },
    { id: 'returns', label: 'Returns & Refunds', icon: RotateCcw },
    { id: 'analytics', label: 'Analytics', icon: TrendingUp },
    { id: 'reports', label: 'Reports', icon: BarChart3 },
    { id: 'notifications', label: 'Notifications', icon: Bell, badge: unreadNotifs },
    { id: 'settings', label: 'Settings', icon: Settings },
    { id: 'profile', label: 'Admin Profile', icon: UserCog },
  ];

  const overview = stats?.overview || {};
  const chartPts = stats?.sales_chart || [];
  const maxChartVal = Math.max(1, ...chartPts.map((p) => p.sales || 0));

  return (
    <div className="min-h-screen bg-slate-100 flex">
      {/* Sidebar */}
      <aside className={`fixed lg:static inset-y-0 left-0 z-40 w-64 bg-[#0B0B0C] text-slate-200 flex flex-col transition-transform duration-200 ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}>
        <div className="p-5 border-b border-slate-800 flex items-center justify-between">
          <div>
            <p className="text-sm font-black text-[#FFBE00] tracking-wide">TECHBAZAAR ADMIN</p>
            <p className="text-[11px] text-slate-400 uppercase">{userRole}</p>
          </div>
          <button type="button" onClick={() => setSidebarOpen(false)} className="lg:hidden text-slate-400"><X className="w-5 h-5" /></button>
        </div>

        <nav aria-label="Admin Navigation" className="flex-1 overflow-y-auto p-3 space-y-1">
          {sidebarItems.map((item) => {
            const Icon = item.icon;
            const active = activeTab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => { setActiveTab(item.id); setSidebarOpen(false); }}
                className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-bold transition ${
                  active ? 'bg-[#FFBE00] text-[#0B0B0C] font-black' : 'text-slate-300 hover:bg-white/10 hover:text-white'
                }`}
              >
                <span className="flex items-center gap-2.5">
                  <Icon className="w-4 h-4" />
                  <span>{item.label}</span>
                </span>
                {item.badge > 0 && (
                  <span className={`px-1.5 py-0.5 rounded-full text-[10px] font-black ${active ? 'bg-black text-[#FFBE00]' : 'bg-rose-500 text-white'}`}>
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        <div className="p-3 border-t border-slate-800">
          <button
            type="button"
            onClick={() => { logout(); navigate('/login'); }}
            className="w-full flex items-center gap-2.5 px-3.5 py-2.5 rounded-xl text-xs font-bold text-rose-400 hover:bg-rose-500/10"
          >
            <LogOut className="w-4 h-4" />
            <span>Logout</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 min-w-0 p-4 sm:p-6 lg:p-8 space-y-6">
        {/* Top Bar */}
        <div className="bg-white rounded-2xl border border-slate-200 p-4 sm:p-5 shadow-sm flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button type="button" onClick={() => setSidebarOpen(true)} className="lg:hidden p-2 bg-slate-100 rounded-xl"><Menu className="w-5 h-5" /></button>
            <div>
              <h1 className="text-lg sm:text-xl font-black text-slate-900">
                {sidebarItems.find((s) => s.id === activeTab)?.label || 'Dashboard'}
              </h1>
              <p className="text-xs text-slate-500">Logged in as <strong>{user?.username}</strong></p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => { fetchStats(); fetchCatalogMeta(); fetchNotifications(); }}
              className="p-2.5 bg-slate-100 hover:bg-slate-200 rounded-xl text-slate-700"
              title="Refresh Data"
            >
              <RefreshCw className="w-4 h-4" />
            </button>
            <button
              type="button"
              onClick={() => {
                setEditingProduct(null);
                setProductForm({ ...initialProductForm, brand: brands[0]?.id || '', category: categories[0]?.id || '' });
                setShowProductModal(true);
              }}
              className="px-4 py-2.5 bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] rounded-xl text-xs font-black flex items-center gap-1.5 shadow-sm"
            >
              <Plus className="w-4 h-4" /> Add Product
            </button>
          </div>
        </div>

        {/* 1. DASHBOARD OVERVIEW */}
        {activeTab === 'overview' && (
          <div className="space-y-6">
            <div className="bg-white p-4 rounded-2xl border border-slate-200 flex flex-wrap items-center justify-between gap-3">
              <span className="text-xs font-bold text-slate-700">Dashboard Date Range:</span>
              <div className="flex flex-wrap items-center gap-2">
                <select value={overviewRange} onChange={(e) => setOverviewRange(e.target.value)} className="text-xs font-bold p-2 border border-slate-300 rounded-xl bg-white">
                  <option value="today">Today</option>
                  <option value="yesterday">Yesterday</option>
                  <option value="7d">Last 7 Days</option>
                  <option value="30d">Last 30 Days</option>
                  <option value="this_month">This Month</option>
                  <option value="prev_month">Previous Month</option>
                  <option value="this_year">This Year</option>
                  <option value="all">All Time</option>
                  <option value="custom">Custom Range</option>
                </select>
                {overviewRange === 'custom' && (
                  <>
                    <input type="date" value={overviewStart} onChange={(e) => setOverviewStart(e.target.value)} className="text-xs p-2 border rounded-xl" />
                    <input type="date" value={overviewEnd} onChange={(e) => setOverviewEnd(e.target.value)} className="text-xs p-2 border rounded-xl" />
                  </>
                )}
              </div>
            </div>

            {loadingStats ? (
              <div className="p-10 bg-white rounded-2xl border text-center text-xs text-slate-500">Loading live PostgreSQL metrics...</div>
            ) : (
              <>
                <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
                  {[
                    { label: 'Total Revenue', val: `₹${Number(overview.total_revenue || 0).toLocaleString('en-IN')}` },
                    { label: 'Total Sales', val: `₹${Number(overview.total_sales || 0).toLocaleString('en-IN')}` },
                    { label: 'Total Orders', val: overview.total_orders || 0 },
                    { label: 'Total Products', val: overview.total_products || 0 },
                    { label: 'Total Customers', val: overview.total_customers || 0 },
                    { label: 'Pending Orders', val: overview.pending_orders || 0 },
                    { label: 'Processing Orders', val: overview.processing_orders || 0 },
                    { label: 'Shipped Orders', val: overview.shipped_orders || 0 },
                    { label: 'Delivered Orders', val: overview.delivered_orders || 0 },
                    { label: 'Cancelled Orders', val: overview.cancelled_orders || 0 },
                    { label: 'Returned Orders', val: overview.returned_orders || 0 },
                    { label: 'Inventory Value', val: `₹${Number(overview.total_inventory_value || 0).toLocaleString('en-IN')}` },
                    { label: 'Low Stock Products', val: overview.low_stock_count || 0 },
                    { label: 'Out of Stock', val: overview.out_of_stock_count || 0 },
                  ].map((card) => (
                    <div key={card.label} className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
                      <span className="text-[10px] font-bold uppercase text-slate-500">{card.label}</span>
                      <p className="text-xl font-black text-slate-900 mt-1">{card.val}</p>
                    </div>
                  ))}
                </div>

                {/* Real Revenue Chart */}
                <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
                  <div className="flex items-center justify-between">
                    <h2 className="text-sm font-black text-slate-900">Revenue &amp; Order Trends</h2>
                    <span className="text-[11px] font-bold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-full">Real Database Records</span>
                  </div>
                  <div className="flex items-end gap-1.5 h-44 overflow-x-auto pb-2">
                    {chartPts.map((pt, idx) => {
                      const h = pt.sales > 0 ? Math.max(8, Math.round((pt.sales / maxChartVal) * 100)) : 2;
                      return (
                        <div key={idx} className="flex-1 min-w-[20px] flex flex-col items-center h-full justify-end" title={`${pt.date}: ₹${pt.sales} (${pt.orders} orders)`}>
                          <div style={{ height: `${h}%` }} className={`w-full rounded-t-md ${pt.sales > 0 ? 'bg-[#FFBE00]' : 'bg-slate-200'}`} />
                          <span className="text-[9px] text-slate-500 mt-1 truncate max-w-[30px]">{pt.date}</span>
                        </div>
                      );
                    })}
                  </div>
                </div>

                {/* Category Sales & Product Performance */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <div className="bg-white p-5 rounded-2xl border border-slate-200 space-y-3">
                    <h3 className="text-sm font-black text-slate-900">Category-Wise Sales</h3>
                    <div className="space-y-2 text-xs">
                      {(stats?.category_sales || []).length === 0 ? (
                        <p className="text-slate-400">No category sales recorded in this period.</p>
                      ) : (
                        stats.category_sales.map((c, idx) => (
                          <div key={idx} className="flex justify-between p-2.5 bg-slate-50 rounded-xl">
                            <span className="font-bold">{c.product__category__name} ({c.units_sold} units)</span>
                            <span className="font-black">₹{Number(c.revenue).toLocaleString('en-IN')}</span>
                          </div>
                        ))
                      )}
                    </div>
                  </div>
                  <div className="bg-white p-5 rounded-2xl border border-slate-200 space-y-3">
                    <h3 className="text-sm font-black text-slate-900">Top Performing Products</h3>
                    <div className="space-y-2 text-xs">
                      {(stats?.product_performance || []).length === 0 ? (
                        <p className="text-slate-400">No product sales recorded in this period.</p>
                      ) : (
                        stats.product_performance.slice(0, 6).map((pp, idx) => (
                          <div key={idx} className="flex justify-between p-2.5 bg-slate-50 rounded-xl">
                            <span className="font-bold truncate max-w-[240px]">{pp.product_name} ({pp.units_sold} sold)</span>
                            <span className="font-black">₹{Number(pp.revenue).toLocaleString('en-IN')}</span>
                          </div>
                        ))
                      )}
                    </div>
                  </div>
                </div>
              </>
            )}
          </div>
        )}

        {/* 2. PRODUCTS MANAGEMENT */}
        {activeTab === 'products' && (
          <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
            <div className="flex flex-wrap justify-between items-center gap-3">
              <h2 className="text-sm font-black text-slate-900">Product Catalog ({products.length})</h2>
              <div className="relative w-full sm:w-80">
                <input
                  type="text"
                  placeholder="Search name, SKU, brand, barcode..."
                  value={productSearch}
                  onChange={(e) => setProductSearch(e.target.value)}
                  className="w-full text-xs p-2.5 pl-8 border border-slate-200 rounded-xl"
                />
                <Search className="w-4 h-4 text-slate-400 absolute left-2.5 top-3" />
              </div>
            </div>

            <div tabIndex="0" role="region" aria-label="Products catalog table" className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider">
                  <tr>
                    <th className="p-3">Product</th>
                    <th className="p-3">Brand &amp; Category</th>
                    <th className="p-3">MRP / Selling</th>
                    <th className="p-3">Stock</th>
                    <th className="p-3">Visibility</th>
                    <th className="p-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {products
                    .filter((p) => {
                      const q = productSearch.toLowerCase();
                      return (
                        !q ||
                        p.name?.toLowerCase().includes(q) ||
                        p.sku?.toLowerCase().includes(q) ||
                        p.brand?.name?.toLowerCase().includes(q) ||
                        p.barcode?.toLowerCase().includes(q)
                      );
                    })
                    .map((p) => (
                      <tr key={p.id} className="hover:bg-slate-50">
                        <td className="p-3 flex items-center gap-3">
                          <img src={resolveMediaUrl(p.primary_image)} alt="" className="w-10 h-10 object-contain rounded-lg bg-slate-50 border p-1" />
                          <div>
                            <p className="font-bold text-slate-900 line-clamp-1">{p.name}</p>
                            <p className="text-[10px] text-slate-400 font-mono">SKU: {p.sku}</p>
                          </div>
                        </td>
                        <td className="p-3">
                          <span className="font-bold text-[#B48200] block">{p.brand?.name}</span>
                          <span className="text-slate-500 text-[11px]">{p.category?.name}</span>
                        </td>
                        <td className="p-3">
                          <span className="font-black text-slate-900 block">₹{Number(p.discounted_price || p.original_price).toLocaleString('en-IN')}</span>
                          <span className="text-[10px] text-slate-400 line-through">MRP ₹{Number(p.original_price).toLocaleString('en-IN')}</span>
                          <span className="text-[10px] text-emerald-700 font-bold ml-1">({p.discount_percentage}% OFF)</span>
                        </td>
                        <td className="p-3">
                          <span className={`px-2 py-0.5 rounded-full font-bold text-[10px] ${
                            p.stock_quantity === 0 ? 'bg-rose-100 text-rose-800' : p.stock_quantity <= (p.min_stock_alert || 5) ? 'bg-amber-100 text-amber-800' : 'bg-emerald-100 text-emerald-800'
                          }`}>
                            {p.stock_quantity} left
                          </span>
                        </td>
                        <td className="p-3">
                          <button
                            type="button"
                            onClick={() => handleToggleProductActive(p.id)}
                            className={`px-2 py-0.5 rounded-full text-[10px] font-bold flex items-center gap-1 ${
                              p.is_active ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-200 text-slate-600'
                            }`}
                          >
                            <Power className="w-3 h-3" /> {p.is_active ? 'Active' : 'Inactive'}
                          </button>
                        </td>
                        <td className="p-3 text-right whitespace-nowrap space-x-1">
                          <button type="button" onClick={() => setGalleryProduct(p)} className="px-2 py-1 bg-blue-50 text-blue-700 rounded-lg font-bold inline-flex items-center gap-1" title="Images">
                            <Images className="w-3.5 h-3.5" /> {p.images?.length || 0}
                          </button>
                          <button type="button" onClick={() => setVariantProduct(p)} className="px-2 py-1 bg-purple-50 text-purple-700 rounded-lg font-bold inline-flex items-center gap-1" title="Variants">
                            <Layers className="w-3.5 h-3.5" /> {p.variants?.length || 0}
                          </button>
                          <button type="button" onClick={() => handleDuplicateProduct(p.id)} className="p-1.5 hover:bg-slate-100 text-slate-600 rounded-lg" title="Duplicate Product">
                            <Copy className="w-3.5 h-3.5" />
                          </button>
                          <button type="button" onClick={() => handleEditProduct(p)} className="p-1.5 hover:bg-slate-100 text-slate-700 rounded-lg" title="Edit Product">
                            <Edit2 className="w-3.5 h-3.5" />
                          </button>
                          <button type="button" onClick={() => handleDeleteProduct(p.id)} className="p-1.5 hover:bg-rose-50 text-rose-600 rounded-lg" title="Delete Product">
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* 3. CATEGORIES */}
        {activeTab === 'categories' && (
          <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
            <div className="flex justify-between items-center pb-3 border-b">
              <h2 className="text-sm font-black">Categories ({categories.length})</h2>
              <button
                type="button"
                onClick={() => {
                  setEditingCategory(null);
                  setCategoryForm({ name: '', slug: '', parent: '', image: '', image_file: null, description: '', icon: 'Headphones', display_order: 0, is_active: true });
                  setShowCategoryModal(true);
                }}
                className="px-3.5 py-2 bg-[#FFBE00] text-black rounded-xl text-xs font-black flex items-center gap-1"
              >
                <Plus className="w-4 h-4" /> Add Category
              </button>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
              {categories.map((c) => (
                <div key={c.id} className="p-4 rounded-2xl border bg-slate-50 space-y-2 text-xs">
                  <div className="flex justify-between items-start">
                    <div>
                      <p className="font-black text-sm text-slate-900">{c.name}</p>
                      <p className="text-[11px] text-slate-500">{c.product_count} products • {c.is_active ? 'Active' : 'Inactive'}</p>
                    </div>
                    <div className="flex gap-1">
                      <button
                        type="button"
                        onClick={() => {
                          setEditingCategory(c);
                          setCategoryForm({ name: c.name, slug: c.slug, parent: c.parent || '', image: c.image || '', image_file: null, description: c.description || '', icon: c.icon || 'Headphones', display_order: c.display_order || 0, is_active: c.is_active });
                          setShowCategoryModal(true);
                        }}
                        className="p-1 text-blue-600"
                      >
                        <Edit2 className="w-3.5 h-3.5" />
                      </button>
                      <button type="button" onClick={() => handleDeleteCategory(c.id)} className="p-1 text-rose-600">
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 4. BRANDS */}
        {activeTab === 'brands' && (
          <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
            <div className="flex justify-between items-center pb-3 border-b">
              <h2 className="text-sm font-black">Brand Stores ({brands.length})</h2>
              <button
                type="button"
                onClick={() => {
                  setEditingBrand(null);
                  setBrandForm({ name: '', slug: '', logo: '', logo_file: null, description: '', display_order: 0, is_featured: false, is_active: true });
                  setShowBrandModal(true);
                }}
                className="px-3.5 py-2 bg-[#FFBE00] text-black rounded-xl text-xs font-black flex items-center gap-1"
              >
                <Plus className="w-4 h-4" /> Add Brand
              </button>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
              {brands.map((b) => (
                <div key={b.id} className="p-4 rounded-2xl border bg-slate-50 space-y-2 text-xs">
                  <div className="flex justify-between items-start">
                    <div>
                      <p className="font-black text-sm text-slate-900">{b.name}</p>
                      <p className="text-[11px] text-slate-500">{b.product_count} products • {b.is_active ? 'Active' : 'Inactive'}</p>
                    </div>
                    <div className="flex gap-1">
                      <button
                        type="button"
                        onClick={() => {
                          setEditingBrand(b);
                          setBrandForm({ name: b.name, slug: b.slug, logo: b.logo || '', logo_file: null, description: b.description || '', display_order: b.display_order || 0, is_featured: b.is_featured, is_active: b.is_active });
                          setShowBrandModal(true);
                        }}
                        className="p-1 text-blue-600"
                      >
                        <Edit2 className="w-3.5 h-3.5" />
                      </button>
                      <button type="button" onClick={() => handleDeleteBrand(b.id)} className="p-1 text-rose-600">
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 5. INVENTORY */}
        {activeTab === 'inventory' && (
          <div className="space-y-6">
            <div className="flex gap-2">
              {[
                { id: 'stock', label: 'Stock Levels & Adjustments' },
                { id: 'movements', label: 'Movement History' },
                { id: 'procurement', label: 'Suppliers & Purchase Orders' },
              ].map((t) => (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setInventorySubTab(t.id)}
                  className={`px-4 py-2 rounded-xl text-xs font-bold ${inventorySubTab === t.id ? 'bg-slate-900 text-[#FFBE00]' : 'bg-white border text-slate-700'}`}
                >
                  {t.label}
                </button>
              ))}
            </div>

            {inventorySubTab === 'stock' && (
              <div className="bg-white rounded-2xl border p-6 space-y-4">
                <h2 className="text-sm font-black">Product-Wise Stock &amp; Alerts</h2>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-slate-50 text-slate-500 uppercase">
                      <tr><th className="p-3">Product</th><th className="p-3">SKU</th><th className="p-3">Stock</th><th className="p-3">Alert Threshold</th><th className="p-3 text-right">Stock In / Out</th></tr>
                    </thead>
                    <tbody className="divide-y">
                      {products.map((p) => (
                        <tr key={p.id}>
                          <td className="p-3 font-bold">{p.name}</td>
                          <td className="p-3 font-mono text-slate-500">{p.sku}</td>
                          <td className="p-3">
                            <span className={`px-2 py-0.5 rounded-full font-bold ${p.stock_quantity === 0 ? 'bg-rose-100 text-rose-800' : p.stock_quantity <= (p.min_stock_alert || 5) ? 'bg-amber-100 text-amber-800' : 'bg-emerald-100 text-emerald-800'}`}>
                              {p.stock_quantity} units
                            </span>
                          </td>
                          <td className="p-3 text-slate-500">{p.min_stock_alert || 5}</td>
                          <td className="p-3 text-right space-x-1">
                            <button type="button" onClick={() => handleStockAdjust(p.id, -1, 'stock_out')} className="px-2 py-1 bg-slate-100 rounded font-bold">-1</button>
                            <button type="button" onClick={() => handleStockAdjust(p.id, -5, 'stock_out')} className="px-2 py-1 bg-slate-100 rounded font-bold">-5</button>
                            <button type="button" onClick={() => handleStockAdjust(p.id, 10, 'stock_in')} className="px-2.5 py-1 bg-emerald-50 text-emerald-700 rounded font-bold">+10 Stock In</button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {inventorySubTab === 'movements' && (
              <div className="bg-white rounded-2xl border p-6 space-y-4">
                <h2 className="text-sm font-black">Stock Movement History</h2>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-slate-50 text-slate-500 uppercase">
                      <tr><th className="p-3">Date</th><th className="p-3">Product</th><th className="p-3">Type</th><th className="p-3">Delta</th><th className="p-3">Prev → New</th><th className="p-3">Reference</th></tr>
                    </thead>
                    <tbody className="divide-y">
                      {stockMovements.slice(0, 30).map((m) => (
                        <tr key={m.id}>
                          <td className="p-3 text-slate-500">{new Date(m.created_at).toLocaleString()}</td>
                          <td className="p-3 font-bold">{m.product_name}</td>
                          <td className="p-3 font-mono uppercase">{m.movement_type}</td>
                          <td className={`p-3 font-black ${m.quantity >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>{m.quantity >= 0 ? `+${m.quantity}` : m.quantity}</td>
                          <td className="p-3">{m.previous_stock} → <strong>{m.new_stock}</strong></td>
                          <td className="p-3 text-slate-500">{m.reference || m.notes}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {inventorySubTab === 'procurement' && (
              <div className="bg-white rounded-2xl border p-6 space-y-4">
                <div className="flex justify-between items-center">
                  <h2 className="text-sm font-black flex items-center gap-2"><Building2 className="w-4 h-4 text-[#B48200]" /> Suppliers ({suppliers.length}) &amp; Purchase Orders ({purchaseOrders.length})</h2>
                  <div className="flex gap-2">
                    <button type="button" onClick={() => setShowSupplierModal(true)} className="px-3 py-1.5 bg-slate-900 text-white rounded-xl text-xs font-bold">+ Supplier</button>
                    <button type="button" onClick={() => { setPoForm({ supplier: suppliers[0]?.id || '', notes: '', items: [{ product: products[0]?.id || '', quantity: 10, unit_price: 1000 }] }); setShowPOModal(true); }} className="px-3 py-1.5 bg-[#FFBE00] text-black rounded-xl text-xs font-black">+ Purchase Order</button>
                  </div>
                </div>
                <div className="space-y-2 text-xs">
                  {purchaseOrders.map((po) => (
                    <div key={po.id} className="p-3 bg-slate-50 rounded-xl border flex justify-between items-center">
                      <div>
                        <p className="font-mono font-bold text-blue-600">{po.po_number} — {po.supplier_name}</p>
                        <p className="text-slate-500">Grand Total: ₹{Number(po.grand_total).toLocaleString('en-IN')} • Status: {po.status}</p>
                      </div>
                      {po.status !== 'received' && (
                        <button
                          type="button"
                          onClick={async () => {
                            try {
                              await api.post(`inventory/admin/purchases/${po.id}/receive/`);
                              api.get('inventory/admin/purchases/').then((r) => setPurchaseOrders(r.data.results || r.data || []));
                              fetchCatalogMeta();
                            } catch (err) {
                              alert(err.response?.data?.error || 'Failed to receive GRN');
                            }
                          }}
                          className="px-3 py-1.5 bg-emerald-600 text-white rounded-lg font-bold"
                        >
                          Receive GRN
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* 6. ORDERS */}
        {activeTab === 'orders' && (
          <AdminOrdersSection products={products} categories={categories} brands={brands} onOrderUpdated={fetchStats} />
        )}

        {/* 7. CUSTOMERS */}
        {activeTab === 'customers' && <AdminCustomersSection isSuperAdmin={isSuperAdmin} />}

        {/* 8. SALES & PROMOTIONS */}
        {activeTab === 'promotions' && <AdminPromotionsSection products={products} categories={categories} brands={brands} />}

        {/* 9. COUPONS */}
        {activeTab === 'coupons' && (
          <div className="bg-white rounded-2xl border p-6 space-y-4">
            <div className="flex justify-between items-center pb-3 border-b">
              <h2 className="text-sm font-black">Coupons Management ({coupons.length})</h2>
              <button
                type="button"
                onClick={() => {
                  setEditingCoupon(null);
                  setCouponForm({ code: '', discount_type: 'percentage', discount_value: 10, min_purchase: 499, max_discount: 500, usage_limit: 1000, per_customer_limit: 1, first_order_only: false, start_date: '', expiry_date: '', is_active: true });
                  setShowCouponModal(true);
                }}
                className="px-4 py-2 bg-[#FFBE00] text-black font-black rounded-xl text-xs flex items-center gap-1"
              >
                <Plus className="w-4 h-4" /> Create Coupon
              </button>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 text-xs">
              {coupons.map((c) => (
                <div key={c.id} className="p-4 bg-slate-50 rounded-2xl border space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="font-mono font-black text-base text-[#B48200]">{c.code}</span>
                    <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${c.is_active ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-200 text-slate-600'}`}>
                      {c.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                  <p className="font-bold">{c.discount_type === 'percentage' ? `${c.discount_value}% Off` : `₹${c.discount_value} Flat Off`}</p>
                  <p className="text-slate-500">Min: ₹{c.min_purchase} • Max Disc: ₹{c.max_discount} • Used: {c.used_count}/{c.usage_limit}</p>
                  {c.first_order_only && <p className="text-[10px] font-bold text-blue-700">First Order Only</p>}
                  <div className="flex justify-end gap-1 pt-2 border-t">
                    <button
                      type="button"
                      onClick={() => {
                        setEditingCoupon(c);
                        setCouponForm({ ...c, start_date: c.start_date ? c.start_date.slice(0, 16) : '', expiry_date: c.expiry_date ? c.expiry_date.slice(0, 16) : '' });
                        setShowCouponModal(true);
                      }}
                      className="p-1.5 text-blue-600"
                    >
                      <Edit2 className="w-3.5 h-3.5" />
                    </button>
                    <button type="button" onClick={() => handleDeleteCoupon(c.id)} className="p-1.5 text-rose-600">
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 10. PAYMENTS */}
        {activeTab === 'payments' && (
          <div className="bg-white rounded-2xl border p-6 space-y-4">
            <div className="flex flex-wrap justify-between items-center gap-3 pb-3 border-b">
              <h2 className="text-sm font-black">Payment Records &amp; Status Management ({payments.length})</h2>
              <div className="flex gap-2 text-xs">
                <input type="text" placeholder="Search order or txn ID..." value={paymentSearch} onChange={(e) => setPaymentSearch(e.target.value)} className="p-2 border rounded-xl" />
                <select value={paymentFilterStatus} onChange={(e) => setPaymentFilterStatus(e.target.value)} className="p-2 border rounded-xl bg-white">
                  <option value="">All Statuses</option>
                  <option value="pending">Pending</option>
                  <option value="paid">Paid</option>
                  <option value="completed">Completed</option>
                  <option value="failed">Failed</option>
                  <option value="refunded">Refunded</option>
                  <option value="cancelled">Cancelled</option>
                </select>
              </div>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-500 uppercase">
                  <tr><th className="p-3">Order</th><th className="p-3">Customer</th><th className="p-3">Method</th><th className="p-3">Amount</th><th className="p-3">Status</th><th className="p-3 text-right">Actions</th></tr>
                </thead>
                <tbody className="divide-y">
                  {payments
                    .filter((p) => (!paymentFilterStatus || p.status === paymentFilterStatus) && (!paymentSearch || p.order_number?.toLowerCase().includes(paymentSearch.toLowerCase()) || p.transaction_id?.toLowerCase().includes(paymentSearch.toLowerCase())))
                    .map((p) => (
                      <tr key={p.id}>
                        <td className="p-3 font-mono font-bold text-blue-600">{p.order_number}</td>
                        <td className="p-3">{p.customer_name || p.customer_username}</td>
                        <td className="p-3 uppercase font-bold">{p.method}</td>
                        <td className="p-3 font-black">₹{Number(p.amount).toLocaleString('en-IN')}</td>
                        <td className="p-3">
                          <select value={p.status} onChange={(e) => handlePaymentStatusChange(p.id, e.target.value)} className="p-1 border rounded bg-white font-bold">
                            <option value="pending">Pending</option>
                            <option value="paid">Paid</option>
                            <option value="completed">Completed</option>
                            <option value="failed">Failed</option>
                            <option value="refunded">Refunded</option>
                            <option value="cancelled">Cancelled</option>
                          </select>
                        </td>
                        <td className="p-3 text-right">
                          {p.status !== 'refunded' && (
                            <button type="button" onClick={() => handleRefundPayment(p.id)} className="px-2.5 py-1 bg-rose-50 text-rose-700 rounded-lg font-bold">
                              Refund
                            </button>
                          )}
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* 11. RETURNS & REFUNDS */}
        {activeTab === 'returns' && (
          <div className="space-y-6">
            <div className="bg-white rounded-2xl border p-6 space-y-4">
              <h2 className="text-sm font-black">Return Requests ({returnRequests.length})</h2>
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 text-slate-500 uppercase">
                    <tr><th className="p-3">Order</th><th className="p-3">Customer</th><th className="p-3">Reason</th><th className="p-3">Amount</th><th className="p-3">Status</th><th className="p-3 text-right">Actions</th></tr>
                  </thead>
                  <tbody className="divide-y">
                    {returnRequests.map((ret) => (
                      <tr key={ret.id}>
                        <td className="p-3 font-mono font-bold text-blue-600">{ret.order_number}</td>
                        <td className="p-3">{ret.user_name}</td>
                        <td className="p-3"><p className="font-bold">{ret.reason}</p><p className="text-slate-500">{ret.description}</p></td>
                        <td className="p-3 font-black">₹{Number(ret.refund_amount).toLocaleString('en-IN')}</td>
                        <td className="p-3 uppercase font-bold">{ret.status}</td>
                        <td className="p-3 text-right space-x-1">
                          <button type="button" onClick={() => handleReturnDecision(ret.id, 'approved', 'Approved')} className="px-2 py-1 bg-blue-50 text-blue-700 rounded font-bold">Approve</button>
                          <button type="button" onClick={() => handleReturnDecision(ret.id, 'refund_processed', 'Refunded & restocked')} className="px-2 py-1 bg-emerald-50 text-emerald-700 rounded font-bold">Process Refund</button>
                          <button type="button" onClick={() => handleReturnDecision(ret.id, 'rejected', 'Rejected')} className="px-2 py-1 bg-rose-50 text-rose-700 rounded font-bold">Reject</button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="bg-white rounded-2xl border p-6 space-y-3">
              <h3 className="text-sm font-black">Refunds Ledger ({refunds.length})</h3>
              <div className="space-y-2 text-xs">
                {refunds.map((rf) => (
                  <div key={rf.id} className="p-3 bg-slate-50 rounded-xl border flex justify-between">
                    <span><strong>{rf.order_number}</strong> • Ref: {rf.refund_reference || rf.id} • {rf.reason}</span>
                    <span className="font-black">₹{Number(rf.amount).toLocaleString('en-IN')} ({rf.status})</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* 12. ANALYTICS */}
        {activeTab === 'analytics' && <AdminAnalyticsSection mode="analytics" />}

        {/* 13. REPORTS & BILLING DOCUMENTS */}
        {activeTab === 'reports' && (
          <div className="space-y-6">
            <AdminAnalyticsSection mode="reports" />
            <div className="bg-white rounded-2xl border p-6 space-y-4">
              <div className="flex justify-between items-center">
                <h3 className="text-sm font-black flex items-center gap-2"><FileText className="w-4 h-4 text-[#B48200]" /> Invoices &amp; Billing Documents</h3>
                <select value={docTypeFilter} onChange={(e) => setDocTypeFilter(e.target.value)} className="text-xs p-2 border rounded-xl">
                  <option value="all">All Document Types</option>
                  <option value="tax_invoice">Tax Invoices</option>
                  <option value="billing_slip">Billing Slips</option>
                  <option value="packing_slip">Packing Slips</option>
                  <option value="credit_note">Credit Notes</option>
                </select>
              </div>
              <div className="space-y-2 text-xs max-h-80 overflow-y-auto">
                {billingDocuments
                  .filter((d) => docTypeFilter === 'all' || d.document_type === docTypeFilter)
                  .map((d) => (
                    <div key={d.id} className="p-3 bg-slate-50 rounded-xl border flex flex-wrap justify-between items-center gap-2">
                      <div>
                        <span className="font-mono font-bold text-slate-900">{d.document_number}</span>
                        <span className="ml-2 text-slate-500">({d.document_type_display}) • Order {d.order_number}</span>
                        {d.is_cancelled && <span className="ml-2 text-[10px] font-bold bg-rose-100 text-rose-700 px-1.5 py-0.5 rounded">Cancelled</span>}
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="font-black mr-2">₹{Number(d.total_amount).toLocaleString('en-IN')}</span>
                        <button type="button" onClick={() => handlePrintBillingDoc(d.document_number)} className="px-2.5 py-1 bg-white border rounded-lg font-bold text-slate-700 hover:bg-slate-100">
                          Print
                        </button>
                        {!d.is_cancelled && d.document_type !== 'credit_note' && (
                          <button type="button" onClick={() => handleCancelBillingDoc(d.document_number)} className="px-2.5 py-1 bg-rose-50 border border-rose-200 text-rose-700 rounded-lg font-bold">
                            Cancel / CRN
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
              </div>
            </div>
          </div>
        )}

        {/* 14. NOTIFICATIONS */}
        {activeTab === 'notifications' && (
          <div className="bg-white rounded-2xl border p-6 space-y-4">
            <div className="flex justify-between items-center pb-3 border-b">
              <h2 className="text-sm font-black">Admin Notifications ({unreadNotifs} unread)</h2>
              <button
                type="button"
                onClick={async () => {
                  await api.post('dashboard/notifications/read-all/', { scope: 'admin' });
                  fetchNotifications();
                }}
                className="px-3 py-1.5 bg-slate-900 text-white rounded-xl text-xs font-bold"
              >
                Mark All Read
              </button>
            </div>
            <div className="space-y-2 text-xs">
              {notifications.length === 0 ? (
                <p className="text-slate-400 py-8 text-center">No admin notifications yet.</p>
              ) : (
                notifications.map((n) => (
                  <div key={n.id} className={`p-3.5 rounded-xl border flex justify-between items-start gap-3 ${n.is_read ? 'bg-slate-50' : 'bg-amber-50 border-amber-200'}`}>
                    <div>
                      <p className="font-bold text-slate-900">{n.title}</p>
                      <p className="text-slate-600">{n.message}</p>
                      <p className="text-[10px] text-slate-400 mt-1">{new Date(n.created_at).toLocaleString()} • Email: {n.email_status}</p>
                    </div>
                    {!n.is_read && (
                      <button
                        type="button"
                        onClick={async () => {
                          await api.post(`dashboard/notifications/${n.id}/read/`);
                          fetchNotifications();
                        }}
                        className="px-2.5 py-1 bg-white border rounded-lg text-[11px] font-bold"
                      >
                        Mark Read
                      </button>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {/* 15. SETTINGS (+ CMS, Reviews, Audit) */}
        {activeTab === 'settings' && (
          <div className="space-y-6">
            <div className="flex flex-wrap gap-2">
              {[
                { id: 'general', label: 'Store & Payment Settings' },
                { id: 'cms', label: 'CMS Banners' },
                { id: 'reviews', label: 'Reviews Moderation' },
                { id: 'tickets', label: `Support Tickets (${supportTickets.filter((t) => t.status === 'new').length})` },
                { id: 'audit', label: 'Admin Audit Logs' },
              ].map((t) => (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setSettingsSubTab(t.id)}
                  className={`px-4 py-2 rounded-xl text-xs font-bold ${settingsSubTab === t.id ? 'bg-slate-900 text-[#FFBE00]' : 'bg-white border text-slate-700'}`}
                >
                  {t.label}
                </button>
              ))}
            </div>

            {settingsSubTab === 'general' && settings && (
              <div className="bg-white rounded-2xl border p-6 space-y-4">
                <h2 className="text-sm font-black">Website, Payment &amp; OAuth Configuration</h2>
                {settingsSaved && <div className="p-2.5 bg-emerald-100 text-emerald-800 rounded-xl text-xs font-bold flex items-center gap-1"><Check className="w-4 h-4" /> Settings saved!</div>}
                <form onSubmit={handleSettingsSave} className="space-y-4 text-xs">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <label className="block font-semibold mb-1">Store Name</label>
                      <input type="text" value={settings.site_name || ''} onChange={(e) => setSettings({ ...settings, site_name: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                    </div>
                    <div>
                      <label className="block font-semibold mb-1">Contact Email</label>
                      <input type="email" value={settings.contact_email || ''} onChange={(e) => setSettings({ ...settings, contact_email: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                    </div>
                    <div>
                      <label className="block font-semibold mb-1">Contact Phone</label>
                      <input type="text" value={settings.contact_phone || ''} onChange={(e) => setSettings({ ...settings, contact_phone: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                    </div>
                    <div>
                      <label className="block font-semibold mb-1">Free Shipping Threshold (₹)</label>
                      <input type="number" value={settings.free_shipping_threshold || 499} onChange={(e) => setSettings({ ...settings, free_shipping_threshold: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                    </div>
                    <div>
                      <label className="block font-semibold mb-1">Google OAuth Client ID</label>
                      <input type="text" value={settings.google_client_id || ''} onChange={(e) => setSettings({ ...settings, google_client_id: e.target.value })} placeholder="...apps.googleusercontent.com" className="w-full p-2.5 border rounded-xl font-mono" />
                    </div>
                    <div>
                      <label className="block font-semibold mb-1">Razorpay Key ID (optional)</label>
                      <input type="text" value={settings.razorpay_key_id || ''} onChange={(e) => setSettings({ ...settings, razorpay_key_id: e.target.value })} placeholder="rzp_live_..." className="w-full p-2.5 border rounded-xl font-mono" />
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-5 pt-1">
                    <label className="flex items-center gap-2 font-semibold">
                      <input type="checkbox" checked={!!settings.cod_enabled} onChange={(e) => setSettings({ ...settings, cod_enabled: e.target.checked })} />
                      <span>Enable Cash on Delivery (COD)</span>
                    </label>
                    <label className="flex items-center gap-2 font-semibold">
                      <input type="checkbox" checked={!!settings.razorpay_enabled} onChange={(e) => setSettings({ ...settings, razorpay_enabled: e.target.checked })} />
                      <span>Enable Razorpay Gateway</span>
                    </label>
                  </div>
                  <button type="submit" className="px-6 py-2.5 bg-[#FFBE00] text-black font-black rounded-xl">Save Settings</button>
                </form>
              </div>
            )}

            {settingsSubTab === 'cms' && (
              <div className="bg-white rounded-2xl border p-6 space-y-4">
                <div className="flex justify-between items-center">
                  <h2 className="text-sm font-black">Homepage Promotional Banners ({banners.length})</h2>
                  <button type="button" onClick={() => { setEditingBanner(null); setBannerForm({ title: '', subtitle: '', image_url: '', button_text: 'Shop Now', button_link: '/products', display_order: 0, is_active: true }); setShowBannerModal(true); }} className="px-3 py-1.5 bg-[#FFBE00] text-black rounded-xl text-xs font-black">+ Add Banner</button>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                  {banners.map((b) => (
                    <div key={b.id} className="p-3 border rounded-xl bg-slate-50 flex justify-between items-center gap-2">
                      <div>
                        <p className="font-bold">{b.title} {!b.is_active && <span className="text-[10px] text-rose-600">(Inactive)</span>}</p>
                        <p className="text-slate-500">{b.subtitle}</p>
                      </div>
                      <div className="flex items-center gap-1">
                        <button type="button" onClick={() => { setEditingBanner(b); setBannerForm(b); setShowBannerModal(true); }} className="p-1.5 text-blue-600" aria-label="Edit banner"><Edit2 className="w-4 h-4" /></button>
                        <button type="button" onClick={() => handleDeleteBanner(b.id)} className="p-1.5 text-rose-600" aria-label="Delete banner"><Trash2 className="w-4 h-4" /></button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {settingsSubTab === 'reviews' && (
              <div className="bg-white rounded-2xl border p-6 space-y-3">
                <h2 className="text-sm font-black">Customer Reviews Moderation ({reviews.length})</h2>
                <div className="space-y-2 text-xs max-h-96 overflow-y-auto">
                  {reviews.map((r) => (
                    <div key={r.id} className="p-3 bg-slate-50 rounded-xl border flex justify-between items-center gap-3">
                      <div>
                        <p className="font-bold">{r.product_name} — <span className="text-amber-600"><Star className="w-3 h-3 inline fill-current" /> {r.rating}/5</span></p>
                        <p className="text-slate-600">{r.comment} (by {r.user_username})</p>
                      </div>
                      <div className="flex gap-1">
                        <button type="button" onClick={async () => { await api.put(`reviews/admin/${r.id}/status/`, { status: 'approved' }); api.get('reviews/admin/all/').then((res) => setReviews(res.data.results || res.data || [])); }} className="px-2 py-1 bg-emerald-100 text-emerald-800 rounded font-bold">Approve</button>
                        <button type="button" onClick={async () => { await api.put(`reviews/admin/${r.id}/status/`, { status: 'rejected' }); api.get('reviews/admin/all/').then((res) => setReviews(res.data.results || res.data || [])); }} className="px-2 py-1 bg-amber-100 text-amber-800 rounded font-bold">Reject</button>
                        <button type="button" onClick={async () => { if (!window.confirm('Delete this review permanently?')) return; await api.delete(`reviews/admin/${r.id}/status/`); api.get('reviews/admin/all/').then((res) => setReviews(res.data.results || res.data || [])); }} className="px-2 py-1 bg-rose-100 text-rose-800 rounded font-bold">Delete</button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {settingsSubTab === 'tickets' && (
              <div className="bg-white rounded-2xl border p-6 space-y-3">
                <h2 className="text-sm font-black">Customer Support Tickets ({supportTickets.length})</h2>
                <div className="space-y-2 text-xs max-h-96 overflow-y-auto">
                  {supportTickets.length === 0 ? (
                    <p className="text-slate-400 py-6 text-center">No customer inquiries submitted yet.</p>
                  ) : (
                    supportTickets.map((t) => (
                      <div key={t.id} className="p-3.5 bg-slate-50 rounded-xl border flex flex-wrap justify-between items-start gap-3">
                        <div className="space-y-1 flex-1 min-w-[220px]">
                          <p className="font-bold text-slate-900">
                            <span className="font-mono text-[#B48200] mr-2">{t.ticket_number}</span>
                            {t.subject}
                          </p>
                          <p className="text-slate-600">{t.message}</p>
                          <p className="text-[11px] text-slate-500">From: {t.name} ({t.email}{t.phone ? ` • ${t.phone}` : ''})</p>
                        </div>
                        <select
                          value={t.status}
                          onChange={(e) => handleUpdateTicketStatus(t.id, e.target.value)}
                          className="p-2 border rounded-xl bg-white font-bold"
                        >
                          <option value="new">New</option>
                          <option value="in_progress">In Progress</option>
                          <option value="resolved">Resolved</option>
                        </select>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )}

            {settingsSubTab === 'audit' && (
              <div className="bg-white rounded-2xl border p-6 space-y-3">
                <h2 className="text-sm font-black">Immutable Admin Audit Logs</h2>
                <div className="space-y-1.5 text-xs max-h-96 overflow-y-auto">
                  {auditLogs.map((log) => (
                    <div key={log.id} className="p-2.5 bg-slate-50 rounded-xl border flex justify-between">
                      <span><strong>{log.username}</strong> • {log.action} ({log.module}): {log.object_repr} — {log.details}</span>
                      <span className="text-slate-400">{new Date(log.timestamp).toLocaleString()}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* 16. ADMIN PROFILE */}
        {activeTab === 'profile' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-white rounded-2xl border p-6 space-y-4">
              <h2 className="text-sm font-black">Admin Profile</h2>
              {profileMsg && <div className="p-2.5 bg-emerald-100 text-emerald-800 rounded-xl text-xs font-bold">{profileMsg}</div>}
              <form
                onSubmit={async (e) => {
                  e.preventDefault();
                  await updateProfile(adminProfileForm);
                  setProfileMsg('Profile saved successfully.');
                }}
                className="space-y-3 text-xs"
              >
                <input type="text" placeholder="First Name" value={adminProfileForm.first_name} onChange={(e) => setAdminProfileForm({ ...adminProfileForm, first_name: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                <input type="text" placeholder="Last Name" value={adminProfileForm.last_name} onChange={(e) => setAdminProfileForm({ ...adminProfileForm, last_name: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                <input type="email" placeholder="Email" value={adminProfileForm.email} onChange={(e) => setAdminProfileForm({ ...adminProfileForm, email: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                <input type="tel" placeholder="Phone" value={adminProfileForm.phone} onChange={(e) => setAdminProfileForm({ ...adminProfileForm, phone: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                <button type="submit" className="px-5 py-2.5 bg-[#FFBE00] text-black font-black rounded-xl">Update Profile</button>
              </form>
            </div>

            <div className="bg-white rounded-2xl border p-6 space-y-4">
              <h2 className="text-sm font-black">Change Admin Password</h2>
              <form
                onSubmit={async (e) => {
                  e.preventDefault();
                  try {
                    await changePassword(adminPwdForm.current_password, adminPwdForm.new_password);
                    setProfileMsg('Password changed successfully.');
                    setAdminPwdForm({ current_password: '', new_password: '' });
                  } catch (err) {
                    alert(err.response?.data?.error || 'Failed to change password');
                  }
                }}
                className="space-y-3 text-xs"
              >
                <input type="password" required placeholder="Current Password" value={adminPwdForm.current_password} onChange={(e) => setAdminPwdForm({ ...adminPwdForm, current_password: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                <input type="password" required minLength={8} placeholder="New Password" value={adminPwdForm.new_password} onChange={(e) => setAdminPwdForm({ ...adminPwdForm, new_password: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                <button type="submit" className="px-5 py-2.5 bg-slate-900 text-white font-bold rounded-xl">Change Password</button>
              </form>
            </div>
          </div>
        )}
      </div>

      {/* Modals */}
      <ImageManagerModal product={galleryProduct} isOpen={!!galleryProduct} onClose={() => setGalleryProduct(null)} onImagesUpdated={fetchCatalogMeta} />

      {/* Product Add/Edit Modal with Automatic MRP & Selling Price Calculator */}
      {showProductModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-3xl w-full p-6 space-y-4 max-h-[92vh] overflow-y-auto shadow-2xl">
            <div className="flex justify-between items-center pb-3 border-b">
              <h2 className="text-base font-black">{editingProduct ? 'Edit Product' : 'Add New Product'}</h2>
              <button type="button" onClick={() => setShowProductModal(false)}><X className="w-5 h-5 text-slate-400" /></button>
            </div>
            <form onSubmit={handleProductSubmit} className="space-y-3 text-xs">
              <div>
                <label className="block font-semibold mb-1">Product Name</label>
                <input type="text" required value={productForm.name} onChange={(e) => setProductForm({ ...productForm, name: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div>
                  <label className="block font-semibold mb-1">Brand</label>
                  <select value={productForm.brand} onChange={(e) => setProductForm({ ...productForm, brand: e.target.value })} className="w-full p-2.5 border rounded-xl bg-white">
                    {brands.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block font-semibold mb-1">Category</label>
                  <select value={productForm.category} onChange={(e) => setProductForm({ ...productForm, category: e.target.value })} className="w-full p-2.5 border rounded-xl bg-white">
                    {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block font-semibold mb-1">SKU / Product Code</label>
                  <input type="text" required value={productForm.sku} onChange={(e) => setProductForm({ ...productForm, sku: e.target.value })} className="w-full p-2.5 border rounded-xl font-mono" />
                </div>
              </div>

              {/* Automatic Pricing & Discount Calculator */}
              <div className="p-4 bg-[#FFFBEB] border border-[#FFBE00]/50 rounded-2xl space-y-3">
                <p className="text-xs font-black text-slate-900">Automatic Pricing &amp; Discount Calculator</p>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                  <div>
                    <label className="block text-[11px] font-bold mb-1">Original Price / MRP (₹)</label>
                    <input type="number" min="1" step="0.01" required value={productForm.original_price} onChange={(e) => setProductForm({ ...productForm, original_price: e.target.value })} className="w-full p-2 border rounded-lg bg-white" />
                  </div>
                  <div>
                    <label className="block text-[11px] font-bold mb-1">Selling Price (₹)</label>
                    <input type="number" min="0" step="0.01" required value={productForm.discounted_price} onChange={(e) => setProductForm({ ...productForm, discounted_price: e.target.value })} className="w-full p-2 border rounded-lg bg-white" />
                  </div>
                  <div>
                    <label className="block text-[11px] font-bold mb-1">Discount Amount (Auto)</label>
                    <div className="p-2 border rounded-lg bg-white font-black text-emerald-700">₹{calcDiscountAmount.toLocaleString('en-IN')}</div>
                  </div>
                  <div>
                    <label className="block text-[11px] font-bold mb-1">Discount % (Auto)</label>
                    <div className="p-2 border rounded-lg bg-white font-black text-[#B48200]">{calcDiscountPct}% OFF</div>
                  </div>
                </div>
                {priceError && <p className="text-[11px] font-bold text-rose-600">{priceError}</p>}
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div>
                  <label className="block font-semibold mb-1">Internal Cost (₹)</label>
                  <input type="number" min="0" step="0.01" value={productForm.purchase_price} onChange={(e) => setProductForm({ ...productForm, purchase_price: e.target.value })} className="w-full p-2 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">Stock Quantity</label>
                  <input type="number" min="0" required value={productForm.stock_quantity} onChange={(e) => setProductForm({ ...productForm, stock_quantity: e.target.value })} className="w-full p-2 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">Min Stock Alert</label>
                  <input type="number" min="0" value={productForm.min_stock_alert} onChange={(e) => setProductForm({ ...productForm, min_stock_alert: e.target.value })} className="w-full p-2 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">Status</label>
                  <select value={productForm.status} onChange={(e) => setProductForm({ ...productForm, status: e.target.value })} className="w-full p-2 border rounded-xl bg-white">
                    <option value="published">Published</option>
                    <option value="draft">Draft</option>
                    <option value="archived">Archived</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block font-semibold mb-1">Short Description</label>
                <input type="text" value={productForm.short_description} onChange={(e) => setProductForm({ ...productForm, short_description: e.target.value })} className="w-full p-2 border rounded-xl" />
              </div>
              <div>
                <label className="block font-semibold mb-1">Full Description</label>
                <textarea rows="3" required value={productForm.description} onChange={(e) => setProductForm({ ...productForm, description: e.target.value })} className="w-full p-2 border rounded-xl" />
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold mb-1">Warranty</label>
                  <input type="text" value={productForm.warranty} onChange={(e) => setProductForm({ ...productForm, warranty: e.target.value })} className="w-full p-2 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">Image URL (optional — or use Images button)</label>
                  <input type="url" value={productForm.image_url} onChange={(e) => setProductForm({ ...productForm, image_url: e.target.value })} placeholder="https://..." className="w-full p-2 border rounded-xl" />
                </div>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div>
                  <label className="block font-semibold mb-1">Model Number</label>
                  <input type="text" value={productForm.model_number} onChange={(e) => setProductForm({ ...productForm, model_number: e.target.value })} className="w-full p-2 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">Color</label>
                  <input type="text" value={productForm.color} onChange={(e) => setProductForm({ ...productForm, color: e.target.value })} className="w-full p-2 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">HSN Code</label>
                  <input type="text" value={productForm.hsn_code} onChange={(e) => setProductForm({ ...productForm, hsn_code: e.target.value })} className="w-full p-2 border rounded-xl font-mono" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">GST %</label>
                  <input type="number" step="0.01" value={productForm.gst_rate} onChange={(e) => setProductForm({ ...productForm, gst_rate: e.target.value })} className="w-full p-2 border rounded-xl" />
                </div>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div>
                  <label className="block font-semibold mb-1">Bluetooth</label>
                  <input type="text" value={productForm.spec_bluetooth} onChange={(e) => setProductForm({ ...productForm, spec_bluetooth: e.target.value })} className="w-full p-2 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">Playtime</label>
                  <input type="text" value={productForm.spec_playtime} onChange={(e) => setProductForm({ ...productForm, spec_playtime: e.target.value })} className="w-full p-2 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">Driver Size</label>
                  <input type="text" value={productForm.spec_driver} onChange={(e) => setProductForm({ ...productForm, spec_driver: e.target.value })} className="w-full p-2 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">Noise Cancellation</label>
                  <input type="text" value={productForm.spec_anc} onChange={(e) => setProductForm({ ...productForm, spec_anc: e.target.value })} className="w-full p-2 border rounded-xl" />
                </div>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 pt-1">
                {[
                  ['is_featured', 'Featured'],
                  ['is_bestseller', 'Best Seller'],
                  ['is_trending', 'Trending'],
                  ['is_new_arrival', 'New Arrival'],
                  ['is_special_offer', 'Special Offer'],
                ].map(([key, label]) => (
                  <label key={key} className="flex items-center gap-1.5 font-semibold">
                    <input type="checkbox" checked={!!productForm[key]} onChange={(e) => setProductForm({ ...productForm, [key]: e.target.checked })} />
                    <span>{label}</span>
                  </label>
                ))}
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t">
                <button type="button" onClick={() => setShowProductModal(false)} className="px-4 py-2 bg-slate-100 rounded-xl font-bold">Cancel</button>
                <button type="submit" disabled={!!priceError} className="px-5 py-2 bg-[#FFBE00] text-black font-black rounded-xl disabled:opacity-50">
                  {editingProduct ? 'Save Product Changes' : 'Create Product'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Variants Modal */}
      {variantProduct && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-lg w-full p-6 space-y-4 shadow-2xl text-xs">
            <div className="flex justify-between items-center pb-2 border-b">
              <h3 className="text-sm font-black">Variants for {variantProduct.name}</h3>
              <button type="button" onClick={() => { setVariantProduct(null); setEditingVariantId(null); }}><X className="w-4 h-4" /></button>
            </div>
            <div className="space-y-2 max-h-48 overflow-y-auto">
              {(variantProduct.variants || []).map((v) => (
                <div key={v.id} className="p-2.5 bg-slate-50 rounded-xl border flex justify-between items-center gap-2">
                  <span><strong>{v.name}</strong> ({v.sku}) • +₹{v.price_modifier} • Stock: {v.stock_quantity}</span>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => {
                        setEditingVariantId(v.id);
                        setVariantForm({ name: v.name, sku: v.sku, price_modifier: v.price_modifier, stock_quantity: v.stock_quantity, is_active: v.is_active });
                      }}
                      className="text-blue-600 font-bold"
                    >
                      Edit
                    </button>
                    <button type="button" onClick={() => handleDeleteVariant(v.id)} className="text-rose-600 font-bold">Delete</button>
                  </div>
                </div>
              ))}
            </div>
            <form onSubmit={handleAddVariant} className="space-y-2 pt-2 border-t">
              <div className="grid grid-cols-2 gap-2">
                <input type="text" required placeholder="Variant Name (e.g. Midnight Blue)" value={variantForm.name} onChange={(e) => setVariantForm({ ...variantForm, name: e.target.value })} className="p-2 border rounded-xl" />
                <input type="text" required placeholder="Variant SKU" value={variantForm.sku} onChange={(e) => setVariantForm({ ...variantForm, sku: e.target.value })} className="p-2 border rounded-xl font-mono" />
                <input type="number" step="0.01" placeholder="Price Modifier (₹)" value={variantForm.price_modifier} onChange={(e) => setVariantForm({ ...variantForm, price_modifier: e.target.value })} className="p-2 border rounded-xl" />
                <input type="number" min="0" placeholder="Stock" value={variantForm.stock_quantity} onChange={(e) => setVariantForm({ ...variantForm, stock_quantity: e.target.value })} className="p-2 border rounded-xl" />
              </div>
              <div className="flex gap-2">
                <button type="submit" className="flex-1 py-2 bg-[#FFBE00] text-black font-black rounded-xl">
                  {editingVariantId ? 'Update Variant' : 'Add Variant'}
                </button>
                {editingVariantId && (
                  <button
                    type="button"
                    onClick={() => {
                      setEditingVariantId(null);
                      setVariantForm({ name: '', sku: `${variantProduct.sku}-V`, price_modifier: 0, stock_quantity: 10, is_active: true });
                    }}
                    className="px-4 py-2 bg-slate-100 text-slate-700 font-bold rounded-xl"
                  >
                    Cancel
                  </button>
                )}
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Brand Modal */}
      {showBrandModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 space-y-4 shadow-2xl text-xs">
            <h3 className="text-sm font-black">{editingBrand ? 'Edit Brand' : 'Add Brand'}</h3>
            <form onSubmit={handleBrandSubmit} className="space-y-3">
              <input type="text" required placeholder="Brand Name" value={brandForm.name} onChange={(e) => setBrandForm({ ...brandForm, name: e.target.value, slug: e.target.value.toLowerCase().trim().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '') })} className="w-full p-2.5 border rounded-xl" />
              <input type="text" required placeholder="Slug" value={brandForm.slug} onChange={(e) => setBrandForm({ ...brandForm, slug: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <input type="url" placeholder="Logo URL (optional)" value={brandForm.logo} onChange={(e) => setBrandForm({ ...brandForm, logo: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <input type="file" accept="image/*" onChange={(e) => setBrandForm({ ...brandForm, logo_file: e.target.files[0] })} className="w-full p-2 border rounded-xl" />
              <textarea rows="2" placeholder="Description" value={brandForm.description} onChange={(e) => setBrandForm({ ...brandForm, description: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <label className="flex items-center gap-2 font-semibold"><input type="checkbox" checked={brandForm.is_active} onChange={(e) => setBrandForm({ ...brandForm, is_active: e.target.checked })} /> Active</label>
              <div className="flex justify-end gap-2">
                <button type="button" onClick={() => setShowBrandModal(false)} className="px-4 py-2 bg-slate-100 rounded-xl font-bold">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-[#FFBE00] text-black font-black rounded-xl">Save</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Category Modal */}
      {showCategoryModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 space-y-4 shadow-2xl text-xs">
            <h3 className="text-sm font-black">{editingCategory ? 'Edit Category' : 'Add Category'}</h3>
            <form onSubmit={handleCategorySubmit} className="space-y-3">
              <input type="text" required placeholder="Category Name" value={categoryForm.name} onChange={(e) => setCategoryForm({ ...categoryForm, name: e.target.value, slug: e.target.value.toLowerCase().trim().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '') })} className="w-full p-2.5 border rounded-xl" />
              <input type="text" required placeholder="Slug" value={categoryForm.slug} onChange={(e) => setCategoryForm({ ...categoryForm, slug: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <select value={categoryForm.parent || ''} onChange={(e) => setCategoryForm({ ...categoryForm, parent: e.target.value })} className="w-full p-2.5 border rounded-xl bg-white">
                <option value="">Top-Level Category (No Parent)</option>
                {categories
                  .filter((c) => !c.parent && (!editingCategory || c.id !== editingCategory.id))
                  .map((c) => (
                    <option key={c.id} value={c.id}>Parent: {c.name}</option>
                  ))}
              </select>
              <input type="url" placeholder="Category Image URL (optional)" value={categoryForm.image} onChange={(e) => setCategoryForm({ ...categoryForm, image: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <input type="file" accept="image/*" onChange={(e) => setCategoryForm({ ...categoryForm, image_file: e.target.files[0] })} className="w-full p-2 border rounded-xl" />
              <textarea rows="2" placeholder="Description" value={categoryForm.description} onChange={(e) => setCategoryForm({ ...categoryForm, description: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <label className="flex items-center gap-2 font-semibold"><input type="checkbox" checked={categoryForm.is_active} onChange={(e) => setCategoryForm({ ...categoryForm, is_active: e.target.checked })} /> Active</label>
              <div className="flex justify-end gap-2">
                <button type="button" onClick={() => setShowCategoryModal(false)} className="px-4 py-2 bg-slate-100 rounded-xl font-bold">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-[#FFBE00] text-black font-black rounded-xl">Save</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Coupon Modal */}
      {showCouponModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 space-y-4 shadow-2xl text-xs">
            <h3 className="text-sm font-black">{editingCoupon ? 'Edit Coupon' : 'Create Coupon'}</h3>
            <form onSubmit={handleCouponSubmit} className="space-y-3">
              <input type="text" required placeholder="CODE" value={couponForm.code} onChange={(e) => setCouponForm({ ...couponForm, code: e.target.value.toUpperCase() })} className="w-full p-2.5 border rounded-xl font-mono font-bold" />
              <div className="grid grid-cols-2 gap-2">
                <select value={couponForm.discount_type} onChange={(e) => setCouponForm({ ...couponForm, discount_type: e.target.value })} className="p-2 border rounded-xl bg-white">
                  <option value="percentage">Percentage (%)</option>
                  <option value="fixed">Fixed (₹)</option>
                </select>
                <input type="number" required value={couponForm.discount_value} onChange={(e) => setCouponForm({ ...couponForm, discount_value: e.target.value })} className="p-2 border rounded-xl" />
                <input type="number" placeholder="Min Purchase" value={couponForm.min_purchase} onChange={(e) => setCouponForm({ ...couponForm, min_purchase: e.target.value })} className="p-2 border rounded-xl" />
                <input type="number" placeholder="Max Discount" value={couponForm.max_discount} onChange={(e) => setCouponForm({ ...couponForm, max_discount: e.target.value })} className="p-2 border rounded-xl" />
                <input type="number" placeholder="Usage Limit" value={couponForm.usage_limit} onChange={(e) => setCouponForm({ ...couponForm, usage_limit: e.target.value })} className="p-2 border rounded-xl" />
                <input type="number" placeholder="Per Customer Limit" value={couponForm.per_customer_limit} onChange={(e) => setCouponForm({ ...couponForm, per_customer_limit: e.target.value })} className="p-2 border rounded-xl" />
              </div>
              <div className="grid grid-cols-2 gap-2">
                <input type="datetime-local" value={couponForm.start_date} onChange={(e) => setCouponForm({ ...couponForm, start_date: e.target.value })} className="p-2 border rounded-xl" />
                <input type="datetime-local" value={couponForm.expiry_date} onChange={(e) => setCouponForm({ ...couponForm, expiry_date: e.target.value })} className="p-2 border rounded-xl" />
              </div>
              <div className="flex gap-4">
                <label className="flex items-center gap-1.5 font-semibold"><input type="checkbox" checked={couponForm.first_order_only} onChange={(e) => setCouponForm({ ...couponForm, first_order_only: e.target.checked })} /> First Order Only</label>
                <label className="flex items-center gap-1.5 font-semibold"><input type="checkbox" checked={couponForm.is_active} onChange={(e) => setCouponForm({ ...couponForm, is_active: e.target.checked })} /> Active</label>
              </div>
              <div className="flex justify-end gap-2">
                <button type="button" onClick={() => setShowCouponModal(false)} className="px-4 py-2 bg-slate-100 rounded-xl font-bold">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-[#FFBE00] text-black font-black rounded-xl">Save Coupon</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Banner Modal */}
      {showBannerModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 space-y-4 shadow-2xl text-xs">
            <h3 className="text-sm font-black">{editingBanner ? 'Edit Banner' : 'Create Banner'}</h3>
            <form onSubmit={handleBannerSubmit} className="space-y-3">
              <input type="text" required placeholder="Headline" value={bannerForm.title} onChange={(e) => setBannerForm({ ...bannerForm, title: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <input type="text" placeholder="Subtitle" value={bannerForm.subtitle} onChange={(e) => setBannerForm({ ...bannerForm, subtitle: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <input type="url" required placeholder="Image URL" value={bannerForm.image_url} onChange={(e) => setBannerForm({ ...bannerForm, image_url: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <div className="grid grid-cols-2 gap-2">
                <input type="text" placeholder="Button Text" value={bannerForm.button_text || 'Shop Now'} onChange={(e) => setBannerForm({ ...bannerForm, button_text: e.target.value })} className="p-2.5 border rounded-xl" />
                <input type="text" placeholder="Button Link (/products)" value={bannerForm.button_link || '/products'} onChange={(e) => setBannerForm({ ...bannerForm, button_link: e.target.value })} className="p-2.5 border rounded-xl" />
              </div>
              <div className="flex items-center justify-between">
                <label className="flex items-center gap-2 font-semibold">
                  <input type="checkbox" checked={bannerForm.is_active !== false} onChange={(e) => setBannerForm({ ...bannerForm, is_active: e.target.checked })} />
                  <span>Banner Active</span>
                </label>
                <input type="number" min="0" placeholder="Order" value={bannerForm.display_order ?? 0} onChange={(e) => setBannerForm({ ...bannerForm, display_order: Number(e.target.value) })} className="w-24 p-2 border rounded-xl" />
              </div>
              <div className="flex justify-end gap-2">
                <button type="button" onClick={() => setShowBannerModal(false)} className="px-4 py-2 bg-slate-100 rounded-xl font-bold">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-[#FFBE00] text-black font-black rounded-xl">Save Banner</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Supplier & PO Modals */}
      {showSupplierModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 space-y-4 shadow-2xl text-xs">
            <h3 className="text-sm font-black">Add Supplier</h3>
            <form
              onSubmit={async (e) => {
                e.preventDefault();
                try {
                  await api.post('inventory/admin/suppliers/', supplierForm);
                  setShowSupplierModal(false);
                  api.get('inventory/admin/suppliers/').then((r) => setSuppliers(r.data.results || r.data || []));
                } catch (err) {
                  alert(JSON.stringify(err.response?.data || 'Failed to save supplier'));
                }
              }}
              className="space-y-3"
            >
              <input type="text" required placeholder="Company Name" value={supplierForm.name} onChange={(e) => setSupplierForm({ ...supplierForm, name: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <input type="text" placeholder="Contact Person" value={supplierForm.contact_person} onChange={(e) => setSupplierForm({ ...supplierForm, contact_person: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <input type="tel" required placeholder="Phone" value={supplierForm.phone} onChange={(e) => setSupplierForm({ ...supplierForm, phone: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <input type="email" required placeholder="Email" value={supplierForm.email} onChange={(e) => setSupplierForm({ ...supplierForm, email: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              <div className="flex justify-end gap-2">
                <button type="button" onClick={() => setShowSupplierModal(false)} className="px-4 py-2 bg-slate-100 rounded-xl font-bold">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-[#FFBE00] text-black font-black rounded-xl">Save Supplier</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {showPOModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 space-y-4 shadow-2xl text-xs">
            <h3 className="text-sm font-black">Issue Purchase Order</h3>
            <form
              onSubmit={async (e) => {
                e.preventDefault();
                try {
                  await api.post('inventory/admin/purchases/', poForm);
                  setShowPOModal(false);
                  api.get('inventory/admin/purchases/').then((r) => setPurchaseOrders(r.data.results || r.data || []));
                } catch (err) {
                  alert(JSON.stringify(err.response?.data || 'Failed to create Purchase Order'));
                }
              }}
              className="space-y-3"
            >
              <select required value={poForm.supplier} onChange={(e) => setPoForm({ ...poForm, supplier: e.target.value })} className="w-full p-2.5 border rounded-xl bg-white">
                <option value="">Select Supplier...</option>
                {suppliers.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
              </select>
              <select required value={poForm.items[0]?.product || ''} onChange={(e) => setPoForm({ ...poForm, items: [{ ...poForm.items[0], product: e.target.value }] })} className="w-full p-2.5 border rounded-xl bg-white">
                <option value="">Select Product...</option>
                {products.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
              </select>
              <div className="grid grid-cols-2 gap-2">
                <input type="number" min="1" required value={poForm.items[0]?.quantity || 10} onChange={(e) => setPoForm({ ...poForm, items: [{ ...poForm.items[0], quantity: Number(e.target.value) }] })} className="p-2.5 border rounded-xl" />
                <input type="number" min="1" step="0.01" required value={poForm.items[0]?.unit_price || 1000} onChange={(e) => setPoForm({ ...poForm, items: [{ ...poForm.items[0], unit_price: Number(e.target.value) }] })} className="p-2.5 border rounded-xl" />
              </div>
              <div className="flex justify-end gap-2">
                <button type="button" onClick={() => setShowPOModal(false)} className="px-4 py-2 bg-slate-100 rounded-xl font-bold">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-[#FFBE00] text-black font-black rounded-xl">Create PO</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminDashboardPage;
