import React, { useState, useEffect, useRef } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import {
  Search,
  ShoppingCart,
  Heart,
  User,
  LogOut,
  ShieldCheck,
  Package,
  Menu,
  X,
  ChevronDown,
  Bell,
  Clock
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';
import { useWishlist } from '../context/WishlistContext';
import api, { resolveMediaUrl, toArray } from '../api/axios';

const Navbar = () => {
  const { user, isAuthenticated, isAdmin, logout } = useAuth();
  const { totalItems } = useCart();
  const { wishlistCount } = useWishlist();
  const navigate = useNavigate();
  const location = useLocation();

  const userRole = user?.role || (user?.is_superuser ? 'super_admin' : (user?.is_staff ? 'staff' : ''));

  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [suggestions, setSuggestions] = useState({ products: [], categories: [], brands: [] });
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [navCategories, setNavCategories] = useState([]);
  const [userDropdownOpen, setUserDropdownOpen] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);

  const searchContainerRef = useRef(null);

  useEffect(() => {
    const loadCategories = async () => {
      try {
        const res = await api.get('categories/');
        setNavCategories(toArray(res.data).filter((c) => !c.parent));
      } catch {
        setNavCategories([]);
      }
    };
    loadCategories();
  }, []);

  useEffect(() => {
    if (!isAuthenticated) return;
    const fetchNotifs = async () => {
      try {
        const res = await api.get('dashboard/notifications/');
        setNotifications(toArray(res.data?.notifications));
        setUnreadCount(Number(res.data?.unread_count || 0));
      } catch {
        // silent fail
      }
    };
    fetchNotifs();
  }, [isAuthenticated, location.pathname]);

  useEffect(() => {
    const trimmed = searchQuery.trim();
    if (trimmed.length < 2) return;
    const timer = setTimeout(async () => {
      try {
        const res = await api.get(`products/suggestions/?q=${encodeURIComponent(trimmed)}`);
        setSuggestions({
          products: toArray(res.data?.products),
          categories: toArray(res.data?.categories),
          brands: toArray(res.data?.brands),
        });
        setShowSuggestions(true);
      } catch {
        setSuggestions({ products: [], categories: [], brands: [] });
      }
    }, 250);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  const activeNotifications = isAuthenticated ? notifications : [];
  const activeUnreadCount = isAuthenticated ? unreadCount : 0;
  const activeSuggestions = searchQuery.trim().length >= 2
    ? suggestions
    : { products: [], categories: [], brands: [] };

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (searchContainerRef.current && !searchContainerRef.current.contains(e.target)) {
        setShowSuggestions(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleMarkAllRead = async () => {
    try {
      await api.post('dashboard/notifications/read-all/', { scope: 'customer' });
      setUnreadCount(0);
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
    } catch {
      // ignore
    }
  };

  const handleSearch = (e) => {
    e.preventDefault();
    const query = searchQuery.trim();
    const params = new URLSearchParams();
    if (query) params.append('q', query);
    if (selectedCategory && selectedCategory !== 'all') params.append('category', selectedCategory);
    setShowSuggestions(false);
    navigate(params.toString() ? `/products?${params.toString()}` : '/products');
  };

  const displayCategories = navCategories.length > 0
    ? navCategories.slice(0, 7)
    : [
        { name: 'TWS Earbuds', slug: 'tws-earbuds' },
        { name: 'Bluetooth Neckbands', slug: 'bluetooth-neckbands' },
        { name: 'Wireless Headphones', slug: 'wireless-headphones' },
        { name: 'Bluetooth Speakers', slug: 'bluetooth-speakers' },
        { name: 'Charging & Power', slug: 'charging-accessories' },
        { name: 'Audio Accessories', slug: 'audio-accessories' },
      ];

  const hasAnySuggestion =
    activeSuggestions.products.length > 0 ||
    activeSuggestions.categories.length > 0 ||
    activeSuggestions.brands.length > 0;

  return (
    <header className="sticky top-0 z-40 bg-white shadow-sm">
      {/* Top announcement strip */}
      <div className="bg-[#0B0B0C] text-slate-300 text-xs py-1.5 px-4 sm:px-8 flex justify-between items-center border-b border-slate-800">
        <div className="flex items-center space-x-4">
          <span className="text-[#FFBE00] font-bold flex items-center gap-1.5">
            TECHBAZAAR OFFICIAL STORE: <span className="text-white font-medium">Genuine Electronics &amp; Smart Audio</span>
          </span>
          <span className="hidden md:inline text-slate-600">|</span>
          <span className="hidden md:inline text-slate-300">Free Express Delivery over ₹499</span>
        </div>
        <div className="flex items-center space-x-4 text-slate-300">
          <span className="hidden sm:inline">support@techbazaar.in</span>
          {isAdmin && (
            <Link to="/admin" className="text-[#FFBE00] hover:text-amber-300 font-bold flex items-center gap-1 bg-white/10 px-2 py-0.5 rounded">
              <ShieldCheck className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Admin Panel {userRole && <span className="uppercase text-[10px] text-amber-200">({userRole})</span>}</span>
            </Link>
          )}
        </div>
      </div>

      {/* Main navigation bar */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-2.5">
        <div className="flex items-center justify-between gap-4">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-2 flex-shrink-0" aria-current={location.pathname === '/' ? 'page' : undefined}>
            <img
              src="/logo-transparent.png"
              alt="TechBazaar - SHOP • TECH • MORE"
              className="h-10 sm:h-12 w-auto object-contain hover:opacity-95 transition-opacity"
              onError={(e) => {
                e.target.onerror = null;
                e.target.src = '/logo.png';
              }}
            />
          </Link>

          {/* Search Bar with Live Autocomplete Suggestions */}
          <div ref={searchContainerRef} className="hidden md:block flex-1 max-w-2xl mx-4 relative">
            <search>
              <form onSubmit={handleSearch} className="flex w-full rounded-lg border-2 border-[#FFBE00] overflow-hidden shadow-sm focus-within:ring-2 focus-within:ring-[#FFBE00]/40 bg-white">
                <label htmlFor="nav-category-select" className="sr-only">Filter by category</label>
                <select
                  id="nav-category-select"
                  name="category"
                  value={selectedCategory}
                  onChange={(e) => setSelectedCategory(e.target.value)}
                  className="bg-slate-100 text-xs font-semibold text-slate-700 px-3 border-r border-slate-300 outline-none hover:bg-slate-200 cursor-pointer"
                >
                  <option value="all">All Categories</option>
                  {displayCategories.map((c) => (
                    <option key={c.slug} value={c.slug}>{c.name}</option>
                  ))}
                </select>
                <label htmlFor="nav-search-input" className="sr-only">Search electronics products</label>
                <input
                  id="nav-search-input"
                  type="search"
                  name="q"
                  value={searchQuery}
                  onFocus={() => { if (hasAnySuggestion) setShowSuggestions(true); }}
                  onKeyDown={(e) => { if (e.key === 'Escape') setShowSuggestions(false); }}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search Sony, boAt, Noise, JBL, ANC earbuds, speakers..."
                  autoComplete="off"
                  spellCheck={false}
                  enterKeyHint="search"
                  className="w-full px-4 py-2 text-sm text-slate-800 placeholder-slate-400 focus:outline-none"
                />
                <button
                  type="submit"
                  className="bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] px-5 flex items-center justify-center font-bold transition-colors"
                  aria-label="Search TechBazaar"
                >
                  <Search className="w-5 h-5" aria-hidden="true" />
                </button>
              </form>
            </search>

            {/* Suggestions Dropdown */}
            {showSuggestions && hasAnySuggestion && (
              <div className="absolute left-0 right-0 mt-1.5 bg-white border border-slate-200 rounded-2xl shadow-2xl z-50 overflow-hidden divide-y divide-slate-100">
                {activeSuggestions.products.length > 0 && (
                  <div className="p-2">
                    <p className="px-3 py-1 text-[10px] font-black uppercase tracking-wider text-slate-400">Products</p>
                    {activeSuggestions.products.map((p) => (
                      <Link
                        key={p.id}
                        to={`/product/${p.slug || p.id}`}
                        onClick={() => setShowSuggestions(false)}
                        className="flex items-center gap-3 px-3 py-2 rounded-xl hover:bg-amber-50 transition"
                      >
                        <img
                          src={resolveMediaUrl(p.image)}
                          alt=""
                          className="w-10 h-10 object-contain rounded-lg bg-slate-50 border border-slate-100 flex-shrink-0"
                        />
                        <div className="flex-1 min-w-0">
                          <p className="text-xs font-bold text-slate-900 truncate">{p.name}</p>
                          <p className="text-[11px] text-slate-500">{p.brand} • {p.category}</p>
                        </div>
                        <span className="text-xs font-black text-slate-900">₹{Number(p.price).toLocaleString('en-IN')}</span>
                      </Link>
                    ))}
                  </div>
                )}
                {(activeSuggestions.categories.length > 0 || activeSuggestions.brands.length > 0) && (
                  <div className="p-3 bg-slate-50 flex flex-wrap gap-2">
                    {activeSuggestions.categories.map((c) => (
                      <Link
                        key={`cat-${c.id}`}
                        to={`/products?category=${c.slug}`}
                        onClick={() => setShowSuggestions(false)}
                        className="text-[11px] font-bold bg-white border border-slate-200 hover:border-[#FFBE00] px-2.5 py-1 rounded-full text-slate-700"
                      >
                        Category: {c.name}
                      </Link>
                    ))}
                    {activeSuggestions.brands.map((b) => (
                      <Link
                        key={`brand-${b.id}`}
                        to={`/products?brand=${b.slug}`}
                        onClick={() => setShowSuggestions(false)}
                        className="text-[11px] font-bold bg-white border border-slate-200 hover:border-[#FFBE00] px-2.5 py-1 rounded-full text-slate-700"
                      >
                        Brand: {b.name}
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>

          {/* User actions */}
          <div className="flex items-center space-x-2 sm:space-x-4">
            {/* Notifications Bell for authenticated customers */}
            {isAuthenticated && (
              <div className="relative">
                <button
                  type="button"
                  onClick={() => setNotifOpen(!notifOpen)}
                  className="relative p-2 text-slate-700 hover:text-[#B48200] transition-colors flex flex-col items-center"
                  aria-label="Notifications"
                  aria-expanded={notifOpen}
                >
                  <Bell className="w-5 h-5" aria-hidden="true" />
                  {activeUnreadCount > 0 && (
                    <span className="absolute top-0 right-0 bg-blue-600 text-white text-[10px] font-bold rounded-full h-4 min-w-4 px-1 flex items-center justify-center shadow">
                      {activeUnreadCount}
                    </span>
                  )}
                  <span className="text-[11px] font-medium hidden sm:block">Alerts</span>
                </button>
                {notifOpen && (
                  <div className="absolute right-0 mt-2 w-80 bg-white rounded-2xl shadow-2xl border border-slate-200 z-50 overflow-hidden">
                    <div className="px-4 py-3 border-b border-slate-100 flex items-center justify-between bg-slate-50">
                      <span className="text-xs font-black text-slate-900">Notifications</span>
                      {activeUnreadCount > 0 && (
                        <button type="button" onClick={handleMarkAllRead} className="text-[11px] font-bold text-[#B48200] hover:underline">
                          Mark all read
                        </button>
                      )}
                    </div>
                    <div className="max-h-72 overflow-y-auto divide-y divide-slate-100">
                      {activeNotifications.length === 0 ? (
                        <p className="p-4 text-xs text-slate-500 text-center">No notifications yet.</p>
                      ) : (
                        activeNotifications.slice(0, 8).map((n) => (
                          <Link
                            key={n.id}
                            to={n.related_url || '/orders'}
                            onClick={() => setNotifOpen(false)}
                            className={`block p-3 hover:bg-slate-50 transition ${!n.is_read ? 'bg-amber-50/40' : ''}`}
                          >
                            <p className="text-xs font-bold text-slate-900">{n.title}</p>
                            <p className="text-[11px] text-slate-600 line-clamp-2 mt-0.5">{n.message}</p>
                            <p className="text-[10px] text-slate-400 mt-1 flex items-center gap-1">
                              <Clock className="w-3 h-3" aria-hidden="true" />
                              {new Date(n.created_at).toLocaleDateString()}
                            </p>
                          </Link>
                        ))
                      )}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Wishlist */}
            <Link
              to="/wishlist"
              aria-current={location.pathname === '/wishlist' ? 'page' : undefined}
              className="relative p-2 text-slate-700 hover:text-[#B48200] transition-colors flex flex-col items-center"
              title="Wishlist"
            >
              <Heart className="w-5 h-5" aria-hidden="true" />
              {wishlistCount > 0 && (
                <span className="absolute top-0 right-0 bg-rose-500 text-white text-[10px] font-bold rounded-full h-4 min-w-4 px-1 flex items-center justify-center shadow">
                  {wishlistCount}
                </span>
              )}
              <span className="text-[11px] font-medium hidden sm:block">Wishlist</span>
            </Link>

            {/* Cart */}
            <Link
              to="/cart"
              aria-current={location.pathname === '/cart' ? 'page' : undefined}
              className="relative p-2 text-slate-700 hover:text-[#B48200] transition-colors flex flex-col items-center"
              title="Shopping Cart"
            >
              <ShoppingCart className="w-5 h-5" aria-hidden="true" />
              {totalItems > 0 && (
                <span className="absolute top-0 right-0 bg-[#FFBE00] text-[#0B0B0C] text-[10px] font-black rounded-full h-4 min-w-4 px-1 flex items-center justify-center shadow">
                  {totalItems}
                </span>
              )}
              <span className="text-[11px] font-medium hidden sm:block">Cart</span>
            </Link>

            {/* User Account / Dropdown */}
            <div className="relative">
              {isAuthenticated ? (
                <div>
                  <button
                    type="button"
                    onClick={() => setUserDropdownOpen(!userDropdownOpen)}
                    aria-expanded={userDropdownOpen}
                    className="flex items-center space-x-1.5 p-1.5 rounded-lg border border-slate-200 hover:border-[#FFBE00] transition-all text-slate-800"
                  >
                    {user.avatar ? (
                      <img src={resolveMediaUrl(user.avatar)} alt="" className="w-8 h-8 rounded-full object-cover border border-[#FFBE00]" />
                    ) : (
                      <div className="w-8 h-8 rounded-full bg-[#FFFBEB] text-[#B48200] border border-[#FFBE00] font-bold flex items-center justify-center text-sm">
                        {user.first_name ? user.first_name[0].toUpperCase() : user.username[0].toUpperCase()}
                      </div>
                    )}
                    <div className="text-left hidden lg:block">
                      <p className="text-xs text-slate-600 leading-tight">Account</p>
                      <p className="text-xs font-bold text-slate-800 truncate max-w-[90px]">
                        {user.first_name || user.username}
                      </p>
                    </div>
                    <ChevronDown className="w-4 h-4 text-slate-500" aria-hidden="true" />
                  </button>

                  {userDropdownOpen && (
                    <div
                      className="absolute right-0 mt-2 w-56 bg-white rounded-xl shadow-xl border border-slate-100 py-2 z-50"
                      onClick={() => setUserDropdownOpen(false)}
                    >
                      <div className="px-4 py-2 border-b border-slate-100">
                        <p className="text-xs font-semibold text-slate-900">{user.username}</p>
                        <p className="text-[11px] text-slate-600 truncate">{user.email || 'No email registered'}</p>
                        {userRole && (
                          <span className="inline-block mt-1 uppercase text-[9px] font-black px-1.5 py-0.5 bg-amber-100 text-amber-900 rounded">
                            {userRole}
                          </span>
                        )}
                      </div>

                      {isAdmin && (
                        <Link to="/admin" className="flex items-center px-4 py-2 text-xs font-bold text-slate-900 bg-amber-50 hover:bg-amber-100">
                          <ShieldCheck className="w-4 h-4 mr-2 text-amber-600" aria-hidden="true" /> Admin Dashboard
                        </Link>
                      )}

                      <Link to="/profile" className="flex items-center px-4 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50">
                        <User className="w-4 h-4 mr-2 text-slate-500" aria-hidden="true" /> My Account &amp; Security
                      </Link>
                      <Link to="/orders" className="flex items-center px-4 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50">
                        <Package className="w-4 h-4 mr-2 text-slate-500" aria-hidden="true" /> My Orders &amp; Invoices
                      </Link>
                      <Link to="/wishlist" className="flex items-center px-4 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50">
                        <Heart className="w-4 h-4 mr-2 text-slate-500" aria-hidden="true" /> My Wishlist
                      </Link>
                      <div className="border-t border-slate-100 my-1"></div>
                      <button
                        type="button"
                        onClick={logout}
                        className="flex items-center w-full px-4 py-2 text-xs font-medium text-rose-600 hover:bg-rose-50"
                      >
                        <LogOut className="w-4 h-4 mr-2" aria-hidden="true" /> Logout
                      </button>
                    </div>
                  )}
                </div>
              ) : (
                <div className="flex items-center space-x-2">
                  <Link to="/login" className="text-xs font-bold px-3 py-1.5 rounded-lg border border-slate-300 text-slate-700 hover:border-[#FFBE00] hover:text-[#B48200] transition">
                    Login
                  </Link>
                  <Link to="/register" className="text-xs font-bold px-3.5 py-1.5 rounded-lg bg-[#FFBE00] text-[#0B0B0C] hover:bg-[#E5A800] transition hidden sm:inline-block shadow-sm">
                    Register
                  </Link>
                </div>
              )}

              {/* Mobile menu toggle */}
              <button
                type="button"
                onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                className="md:hidden p-2 text-slate-700 hover:text-[#B48200]"
                aria-label="Toggle navigation menu"
                aria-expanded={mobileMenuOpen}
              >
                {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
              </button>
            </div>
          </div>
        </div>

        {/* Mobile Search input */}
        <search className="md:hidden mt-3 block">
          <form onSubmit={handleSearch} className="flex w-full rounded-lg border-2 border-[#FFBE00] overflow-hidden shadow-sm">
            <label htmlFor="mobile-search-input" className="sr-only">Search TechBazaar</label>
            <input
              id="mobile-search-input"
              type="search"
              name="q"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search TechBazaar..."
              autoComplete="off"
              className="w-full px-3 py-2 text-xs text-slate-800 placeholder-slate-400 focus:outline-none"
            />
            <button type="submit" className="bg-[#FFBE00] text-[#0B0B0C] px-4 flex items-center justify-center font-bold" aria-label="Search">
              <Search className="w-4 h-4" aria-hidden="true" />
            </button>
          </form>
        </search>
      </div>

      {/* Category sub-navigation bar */}
      <nav aria-label="Primary" className="border-t border-slate-200 bg-white shadow-sm hidden md:block">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <ul className="flex items-center space-x-6 text-xs font-semibold text-slate-700 py-2.5 overflow-x-auto">
            <li className="flex-shrink-0">
              <Link
                to="/products"
                aria-current={location.pathname === '/products' && !location.search ? 'page' : undefined}
                className="hover:text-[#B48200] transition-colors"
              >
                All Electronics
              </Link>
            </li>
            {displayCategories.map((c) => {
              const active = location.search.includes(`category=${c.slug}`);
              return (
                <li key={c.slug} className="flex-shrink-0">
                  <Link
                    to={`/products?category=${c.slug}`}
                    aria-current={active ? 'page' : undefined}
                    className={`hover:text-[#B48200] transition-colors ${active ? 'text-[#B48200] font-black underline underline-offset-4' : ''}`}
                  >
                    {c.name}
                  </Link>
                </li>
              );
            })}
            <li className="flex-shrink-0 ml-auto flex items-center space-x-4">
              <Link to="/brands" aria-current={location.pathname === '/brands' ? 'page' : undefined} className="hover:text-[#B48200]">
                Brands
              </Link>
              <Link to="/products?special_offer=true" className="text-rose-600 font-bold hover:text-rose-700">
                Special Offers
              </Link>
            </li>
          </ul>
        </div>
      </nav>

      {/* Mobile drawer menu */}
      {mobileMenuOpen && (
        <nav aria-label="Mobile Navigation" className="md:hidden bg-white border-t border-slate-200 px-4 py-3 space-y-2">
          <Link to="/products" onClick={() => setMobileMenuOpen(false)} className="block py-1.5 text-xs font-bold text-slate-800">All Electronics</Link>
          {displayCategories.map((c) => (
            <Link key={c.slug} to={`/products?category=${c.slug}`} onClick={() => setMobileMenuOpen(false)} className="block py-1.5 text-xs font-medium text-slate-700">
              {c.name}
            </Link>
          ))}
          <Link to="/brands" onClick={() => setMobileMenuOpen(false)} className="block py-1.5 text-xs font-medium text-slate-700">Brands</Link>
          <Link to="/orders" onClick={() => setMobileMenuOpen(false)} className="block py-1.5 text-xs font-medium text-slate-700">My Orders</Link>
        </nav>
      )}
    </header>
  );
};

export default Navbar;
