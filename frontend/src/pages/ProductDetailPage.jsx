import React, { useState, useEffect, useRef, useId } from 'react';
import { useParams, Link, useNavigate, useLocation } from 'react-router-dom';
import {
  Star,
  ShieldCheck,
  Truck,
  RotateCcw,
  CheckCircle,
  AlertTriangle,
  Heart,
  ShoppingCart,
  Zap,
  ChevronRight,
  ZoomIn,
  X,
  Plus,
  Edit2,
  Trash2
} from 'lucide-react';
import api, { resolveMediaUrl, handleImageError, toArray } from '../api/axios';
import { useCart } from '../context/CartContext';
import { useWishlist } from '../context/WishlistContext';
import { useAuth } from '../context/AuthContext';
import ProductCard from '../components/ProductCard';

const ProductDetailPage = () => {
  const { identifier } = useParams();
  const navigate = useNavigate();
  const location = useLocation();
  const { addToCart } = useCart();
  const { isInWishlist, toggleWishlist } = useWishlist();
  const { user, isAuthenticated } = useAuth();

  const zoomDialogRef = useRef(null);
  const zoomTitleId = useId();

  const [product, setProduct] = useState(null);
  const [selectedImage, setSelectedImage] = useState('');
  const [selectedVariant, setSelectedVariant] = useState(null);
  const [zoomOrigin, setZoomOrigin] = useState('50% 50%');
  const [isZooming, setIsZooming] = useState(false);
  const [quantity, setQuantity] = useState(1);
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [cartFeedback, setCartFeedback] = useState('');

  // Review Form state
  const [reviewRating, setReviewRating] = useState(5);
  const [reviewTitle, setReviewTitle] = useState('');
  const [reviewComment, setReviewComment] = useState('');
  const [editingReviewId, setEditingReviewId] = useState(null);
  const [submittingReview, setSubmittingReview] = useState(false);
  const [reviewSuccess, setReviewSuccess] = useState(false);

  // Delivery Pincode checker
  const [pincodeInput, setPincodeInput] = useState('');
  const [pincodeChecking, setPincodeChecking] = useState(false);
  const [pincodeResult, setPincodeResult] = useState(null);

  useEffect(() => {
    const dialog = zoomDialogRef.current;
    if (!dialog || 'closedBy' in HTMLDialogElement.prototype) return;
    const handleClick = (event) => {
      if (event.target !== dialog) return;
      const rect = dialog.getBoundingClientRect();
      const inside =
        rect.top <= event.clientY &&
        event.clientY <= rect.top + rect.height &&
        rect.left <= event.clientX &&
        event.clientX <= rect.left + rect.width;
      if (!inside) dialog.close();
    };
    dialog.addEventListener('click', handleClick);
    return () => dialog.removeEventListener('click', handleClick);
  }, []);

  useEffect(() => {
    const fetchDetail = async () => {
      setLoading(true);
      setCartFeedback('');
      try {
        const res = await api.get(`products/detail/${identifier}/`);
        setProduct(res.data);
        setSelectedVariant(res.data.variants?.find((v) => v.is_active) || null);
        if (res.data.images && res.data.images.length > 0) {
          const primary = res.data.images.find((i) => i.is_primary) || res.data.images[0];
          setSelectedImage(resolveMediaUrl(primary.url || primary.image_url));
        } else {
          setSelectedImage(resolveMediaUrl(''));
        }

        api.get(`reviews/product/${res.data.id}/`)
          .then((revRes) => setReviews(toArray(revRes.data)))
          .catch(() => setReviews([]));

        if (isAuthenticated) {
          api.post('accounts/recently-viewed/', { product_id: res.data.id }).catch(() => {});
        }
      } catch {
        setProduct(null);
      } finally {
        setLoading(false);
      }
    };

    fetchDetail();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, [identifier, isAuthenticated]);

  const handleCheckPincode = async (e) => {
    e.preventDefault();
    if (!pincodeInput || pincodeInput.trim().length !== 6) {
      setPincodeResult({ serviceable: false, message: 'Please enter a valid 6-digit Indian PIN code.' });
      return;
    }
    setPincodeChecking(true);
    try {
      const res = await api.get(`orders/pincode-check/?pincode=${pincodeInput.trim()}`);
      setPincodeResult(res.data);
    } catch (err) {
      setPincodeResult({
        serviceable: false,
        message: err.response?.data?.message || 'Unable to check delivery for this PIN code.',
      });
    } finally {
      setPincodeChecking(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-16 text-center">
        <div className="w-12 h-12 border-4 border-[#FFBE00] border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
        <p className="text-xs text-slate-500 font-bold">Loading product details...</p>
      </div>
    );
  }

  if (!product) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-16 text-center space-y-4">
        <h2 className="text-xl font-bold text-slate-800">Product Not Found</h2>
        <Link to="/products" className="inline-block px-5 py-2.5 bg-[#FFBE00] text-black font-bold rounded-xl text-xs">
          Back to Catalog
        </Link>
      </div>
    );
  }

  const isFavorited = isInWishlist(product.id);
  const priceMod = selectedVariant ? Number(selectedVariant.price_modifier || 0) : 0;
  const baseSelling = Number(product.effective_price ?? product.discounted_price ?? product.original_price);
  const effectiveSellingPrice = Math.max(0, baseSelling + priceMod);
  const effectiveMrp = Math.max(0, Number(product.original_price) + priceMod);
  const activeStock = selectedVariant ? selectedVariant.stock_quantity : (product.available_stock ?? product.stock_quantity);
  const activeSku = selectedVariant ? selectedVariant.sku : product.sku;

  const handleAddToCart = async () => {
    if (!isAuthenticated) {
      navigate('/login', { state: { from: location } });
      return;
    }
    try {
      setActionLoading(true);
      await addToCart(product.id, quantity, selectedVariant?.id || null);
      setCartFeedback('Added to your shopping cart!');
      setTimeout(() => setCartFeedback(''), 3000);
    } catch (err) {
      setCartFeedback(err.response?.data?.error || err.message || 'Unable to add to cart');
    } finally {
      setActionLoading(false);
    }
  };

  const handleBuyNow = async () => {
    if (!isAuthenticated) {
      navigate('/login', { state: { from: location } });
      return;
    }
    try {
      setActionLoading(true);
      await addToCart(product.id, quantity, selectedVariant?.id || null);
      navigate('/checkout');
    } catch (err) {
      setCartFeedback(err.response?.data?.error || err.message || 'Unable to proceed');
    } finally {
      setActionLoading(false);
    }
  };

  const handleAddBundle = async () => {
    if (!isAuthenticated) {
      navigate('/login', { state: { from: location } });
      return;
    }
    try {
      setActionLoading(true);
      await addToCart(product.id, 1);
      for (const item of (product.frequently_bought_together || []).slice(0, 2)) {
        if (item.stock_quantity > 0) {
          await addToCart(item.id, 1);
        }
      }
      navigate('/cart');
    } catch (err) {
      setCartFeedback(err.response?.data?.error || 'Could not add bundle');
    } finally {
      setActionLoading(false);
    }
  };

  const handleToggleWishlist = async () => {
    if (!isAuthenticated) {
      navigate('/login', { state: { from: location } });
      return;
    }
    try {
      await toggleWishlist(product.id);
    } catch (err) {
      setCartFeedback(err.response?.data?.error || err.message || 'Unable to update wishlist');
    }
  };

  const handleReviewSubmit = async (e) => {
    e.preventDefault();
    if (!isAuthenticated) {
      navigate('/login', { state: { from: location } });
      return;
    }
    setSubmittingReview(true);
    try {
      const res = editingReviewId
        ? await api.put(`reviews/${editingReviewId}/`, {
            rating: reviewRating,
            title: reviewTitle,
            comment: reviewComment,
          })
        : await api.post(`reviews/product/${product.id}/create/`, {
            rating: reviewRating,
            title: reviewTitle,
            comment: reviewComment,
          });
      setReviews([res.data, ...reviews.filter((r) => r.id !== res.data.id)]);
      setReviewSuccess(true);
      setEditingReviewId(null);
      setReviewComment('');
      setReviewTitle('');
      const refreshed = await api.get(`products/detail/${identifier}/`);
      setProduct(refreshed.data);
      setTimeout(() => setReviewSuccess(false), 3000);
    } catch (err) {
      setCartFeedback(err.response?.data?.error || 'Failed to submit review');
    } finally {
      setSubmittingReview(false);
    }
  };

  const handleEditReview = (r) => {
    setEditingReviewId(r.id);
    setReviewRating(r.rating);
    setReviewTitle(r.title || '');
    setReviewComment(r.comment || '');
  };

  const handleDeleteReview = async (reviewId) => {
    if (!window.confirm('Delete your review?')) return;
    try {
      await api.delete(`reviews/${reviewId}/`);
      setReviews((prev) => prev.filter((r) => r.id !== reviewId));
      const refreshed = await api.get(`products/detail/${identifier}/`);
      setProduct(refreshed.data);
    } catch (err) {
      setCartFeedback(err.response?.data?.error || 'Failed to delete review');
    }
  };

  const handleImageMouseMove = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * 100;
    const y = ((e.clientY - rect.top) / rect.height) * 100;
    setZoomOrigin(`${x.toFixed(1)}% ${y.toFixed(1)}%`);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-12">
      {/* Breadcrumb */}
      <nav aria-label="Breadcrumb" className="flex items-center space-x-2 text-xs font-medium text-slate-500">
        <Link to="/" className="hover:text-[#B48200]">Home</Link>
        <ChevronRight className="w-3.5 h-3.5" aria-hidden="true" />
        <Link to={`/products?category=${product.category?.slug}`} className="hover:text-[#B48200]">
          {product.category?.name}
        </Link>
        <ChevronRight className="w-3.5 h-3.5" aria-hidden="true" />
        <Link to={`/products?brand=${product.brand?.slug}`} className="hover:text-[#B48200]">
          {product.brand?.name}
        </Link>
        <ChevronRight className="w-3.5 h-3.5" aria-hidden="true" />
        <span className="text-slate-800 font-semibold truncate max-w-xs">{product.name}</span>
      </nav>

      {/* Main Showcase */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-10">
        {/* Left: Gallery with Interactive Zoom */}
        <div className="lg:col-span-5 space-y-4">
          <div
            onMouseEnter={() => setIsZooming(true)}
            onMouseLeave={() => setIsZooming(false)}
            onMouseMove={handleImageMouseMove}
            className="relative aspect-square bg-white rounded-3xl border border-slate-200 p-8 flex items-center justify-center overflow-hidden shadow-sm cursor-zoom-in"
            onClick={() => zoomDialogRef.current?.showModal()}
          >
            {product.effective_discount_percentage > 0 && (
              <span className="absolute top-4 left-4 z-10 bg-emerald-600 text-white text-xs font-black px-2.5 py-1 rounded-full shadow">
                {product.effective_discount_percentage}% OFF
              </span>
            )}
            <button
              type="button"
              onClick={(e) => { e.stopPropagation(); handleToggleWishlist(); }}
              aria-label={isFavorited ? 'Remove from Wishlist' : 'Add to Wishlist'}
              className={`absolute top-4 right-4 z-10 p-2.5 rounded-full border shadow-sm transition ${
                isFavorited ? 'bg-rose-50 border-rose-200 text-rose-500' : 'bg-white border-slate-200 text-slate-400 hover:text-rose-500'
              }`}
            >
              <Heart className={`w-5 h-5 ${isFavorited ? 'fill-current' : ''}`} />
            </button>
            <img
              src={selectedImage}
              alt={product.name}
              onError={handleImageError}
              style={isZooming ? { transformOrigin: zoomOrigin, transform: 'scale(1.65)' } : undefined}
              className="w-full h-full object-contain transition-transform duration-150"
            />
            <span className="absolute bottom-3 right-3 bg-slate-900/75 text-white text-[10px] font-bold px-2.5 py-1 rounded-full flex items-center gap-1">
              <ZoomIn className="w-3 h-3" /> Hover or Click to Zoom
            </span>
          </div>

          {product.images && product.images.length > 0 && (
            <div className="flex items-center space-x-3 overflow-x-auto pb-2">
              {product.images.map((img, idx) => {
                const resolved = resolveMediaUrl(img.url || img.image_url);
                return (
                  <button
                    key={img.id || idx}
                    type="button"
                    onClick={() => setSelectedImage(resolved)}
                    className={`w-20 h-20 rounded-xl bg-white border-2 p-2 flex-shrink-0 transition overflow-hidden ${
                      selectedImage === resolved ? 'border-[#FFBE00] shadow' : 'border-slate-200 hover:border-slate-300'
                    }`}
                  >
                    <img src={resolved} alt={img.alt_text || ''} onError={handleImageError} loading="lazy" className="w-full h-full object-contain" />
                  </button>
                );
              })}
            </div>
          )}
        </div>

        {/* Right: Info & Actions */}
        <div className="lg:col-span-7 space-y-6">
          <div>
            <div className="flex flex-wrap items-center gap-2 mb-2">
              <span className="bg-[#FFFBEB] text-[#B48200] text-xs font-black px-2.5 py-0.5 rounded-md border border-[#FFBE00]/30 uppercase tracking-wider">
                {product.brand?.name}
              </span>
              <span className="text-xs text-slate-500 font-mono">
                Model: {product.model_number || 'N/A'} | SKU: {activeSku}
              </span>
            </div>

            <h1 className="text-2xl sm:text-3xl font-black text-slate-900 leading-snug">{product.name}</h1>

            <div className="flex items-center space-x-3 mt-3">
              <div className="flex items-center bg-[#FFFBEB] text-[#B48200] px-2 py-0.5 rounded-lg text-xs font-black border border-[#FFBE00]/30">
                <span>{parseFloat(product.rating || 4.5).toFixed(1)}</span>
                <Star className="w-3.5 h-3.5 ml-1 fill-[#FFBE00] text-[#FFBE00]" />
              </div>
              <span className="text-xs text-slate-600">{product.review_count || 0} Ratings &amp; {reviews.length} Reviews</span>
              <span className="text-xs text-emerald-600 font-bold">✓ Genuine Brand Warranty</span>
            </div>
          </div>

          {/* Pricing Box */}
          <div className="bg-slate-50 rounded-2xl p-4 sm:p-5 border border-slate-200 flex flex-wrap items-baseline gap-4">
            <div>
              <span className="text-3xl font-black text-slate-900">₹{effectiveSellingPrice.toLocaleString('en-IN')}</span>
              {effectiveMrp > effectiveSellingPrice && (
                <span className="text-sm text-slate-500 line-through ml-3">₹{effectiveMrp.toLocaleString('en-IN')}</span>
              )}
            </div>
            {effectiveMrp > effectiveSellingPrice && (
              <span className="bg-[#FFFBEB] text-[#B48200] border border-[#FFBE00]/40 text-xs font-black px-2.5 py-1 rounded-lg">
                Save ₹{(effectiveMrp - effectiveSellingPrice).toLocaleString('en-IN')} ({product.effective_discount_percentage}% OFF)
              </span>
            )}
            {product.active_promotion && (
              <span className="bg-rose-100 text-rose-800 text-xs font-black px-2.5 py-1 rounded-lg">
                {product.active_promotion.name}
              </span>
            )}
            <p className="w-full text-[11px] text-slate-500 mt-1">
              Inclusive of GST ({product.gst_rate || 18}%) • Free Express Shipping over ₹499
            </p>
          </div>

          {/* Product Variants */}
          {product.variants && product.variants.length > 0 && (
            <div className="space-y-2">
              <span className="text-xs font-bold text-slate-800 block">Select Edition / Variant:</span>
              <div className="flex flex-wrap gap-2">
                {product.variants.filter((v) => v.is_active).map((v) => (
                  <button
                    key={v.id}
                    type="button"
                    onClick={() => setSelectedVariant(v)}
                    className={`px-3.5 py-2 rounded-xl text-xs font-bold border-2 transition ${
                      selectedVariant?.id === v.id
                        ? 'border-[#FFBE00] bg-[#FFFBEB] text-[#0B0B0C]'
                        : 'border-slate-200 bg-white text-slate-700 hover:border-slate-300'
                    }`}
                  >
                    {v.name} {Number(v.price_modifier) !== 0 ? `(${Number(v.price_modifier) > 0 ? '+' : ''}₹${v.price_modifier})` : ''}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Delivery Pincode Checker */}
          <div className="p-4 bg-white rounded-2xl border border-slate-200 space-y-2.5 shadow-sm">
            <span className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
              <Truck className="w-4 h-4 text-[#FFBE00]" /> Check Delivery Pincode Availability
            </span>
            <form onSubmit={handleCheckPincode} className="flex gap-2">
              <label htmlFor="pincode-check-input" className="sr-only">6-digit PIN code</label>
              <input
                id="pincode-check-input"
                type="text"
                inputMode="numeric"
                maxLength={6}
                value={pincodeInput}
                onChange={(e) => setPincodeInput(e.target.value.replace(/\D/g, ''))}
                placeholder="Enter 6-digit PIN code (e.g. 560001)"
                className="w-full text-xs px-3 py-2 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00] font-mono"
              />
              <button
                type="submit"
                disabled={pincodeChecking}
                className="px-4 py-2 bg-slate-900 hover:bg-black text-white text-xs font-bold rounded-xl transition flex-shrink-0"
              >
                {pincodeChecking ? 'Checking...' : 'Check'}
              </button>
            </form>
            {pincodeResult && (
              <div className={`p-2.5 rounded-xl text-xs font-medium border ${
                pincodeResult.serviceable ? 'bg-emerald-50 text-emerald-800 border-emerald-200' : 'bg-rose-50 text-rose-800 border-rose-200'
              }`}>
                {pincodeResult.message}
              </div>
            )}
          </div>

          <div className="space-y-2">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">Product Overview &amp; Features</h3>
            {product.short_description && <p className="text-xs font-semibold text-slate-800">{product.short_description}</p>}
            <p className="text-xs sm:text-sm text-slate-700 leading-relaxed">{product.description}</p>
          </div>

          {/* Stock & Quantity */}
          <div className="space-y-3 pt-2">
            <div className="flex items-center space-x-3">
              <span className="text-xs font-bold text-slate-800">Availability:</span>
              {activeStock > 0 ? (
                <span className="inline-flex items-center gap-1 text-xs font-bold text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded-md">
                  <CheckCircle className="w-3.5 h-3.5" /> In Stock ({activeStock} units available)
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 text-xs font-bold text-rose-600 bg-rose-50 px-2 py-0.5 rounded-md">
                  <AlertTriangle className="w-3.5 h-3.5" /> Out of Stock
                </span>
              )}
            </div>

            {activeStock > 0 && (
              <div className="flex items-center space-x-4">
                <span className="text-xs font-bold text-slate-800">Quantity:</span>
                <div className="flex items-center border border-slate-300 rounded-xl bg-white overflow-hidden shadow-sm">
                  <button type="button" onClick={() => setQuantity((q) => Math.max(1, q - 1))} className="px-3 py-1 text-slate-600 hover:bg-slate-100 font-bold">-</button>
                  <span className="px-4 py-1 text-xs font-bold text-slate-800">{quantity}</span>
                  <button type="button" onClick={() => setQuantity((q) => Math.min(activeStock, q + 1))} className="px-3 py-1 text-slate-600 hover:bg-slate-100 font-bold">+</button>
                </div>
              </div>
            )}
          </div>

          {cartFeedback && (
            <div role="status" className="p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-bold rounded-xl">
              {cartFeedback}
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
            <button
              type="button"
              onClick={handleAddToCart}
              disabled={activeStock <= 0 || actionLoading}
              className="py-3.5 px-6 rounded-xl font-black text-xs uppercase tracking-wider bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] shadow-lg shadow-[#FFBE00]/25 transition-all flex items-center justify-center space-x-2 disabled:opacity-50"
            >
              <ShoppingCart className="w-4 h-4" />
              <span>Add to Cart</span>
            </button>

            <button
              type="button"
              onClick={handleBuyNow}
              disabled={activeStock <= 0 || actionLoading}
              className="py-3.5 px-6 rounded-xl font-black text-xs uppercase tracking-wider bg-[#0B0B0C] hover:bg-slate-800 text-white shadow-lg transition-all flex items-center justify-center space-x-2 disabled:opacity-50"
            >
              <Zap className="w-4 h-4 text-[#FFBE00]" />
              <span>Buy Now</span>
            </button>
          </div>

          <div className="grid grid-cols-3 gap-3 pt-4 border-t border-slate-200 text-center">
            <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
              <Truck className="w-5 h-5 text-[#B48200] mx-auto mb-1" />
              <p className="text-[11px] font-bold text-slate-800">Express Delivery</p>
              <p className="text-[10px] text-slate-500">2-4 Business Days</p>
            </div>
            <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
              <ShieldCheck className="w-5 h-5 text-[#B48200] mx-auto mb-1" />
              <p className="text-[11px] font-bold text-slate-800">{product.warranty}</p>
              <p className="text-[10px] text-slate-500">Official Warranty</p>
            </div>
            <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
              <RotateCcw className="w-5 h-5 text-[#B48200] mx-auto mb-1" />
              <p className="text-[11px] font-bold text-slate-800">7 Days Replacement</p>
              <p className="text-[10px] text-slate-500">Easy Return Policy</p>
            </div>
          </div>
        </div>
      </div>

      {/* Technical Specifications */}
      <section className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 space-y-4">
        <h2 className="text-lg font-black text-slate-900">Technical Specifications</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {product.color && (
            <div className="flex justify-between py-2.5 px-3 bg-slate-50 rounded-xl text-xs">
              <span className="font-semibold text-slate-500">Color</span>
              <span className="font-bold text-slate-900">{product.color}</span>
            </div>
          )}
          {product.weight && (
            <div className="flex justify-between py-2.5 px-3 bg-slate-50 rounded-xl text-xs">
              <span className="font-semibold text-slate-500">Weight</span>
              <span className="font-bold text-slate-900">{product.weight}</span>
            </div>
          )}
          {product.dimensions && (
            <div className="flex justify-between py-2.5 px-3 bg-slate-50 rounded-xl text-xs">
              <span className="font-semibold text-slate-500">Dimensions</span>
              <span className="font-bold text-slate-900">{product.dimensions}</span>
            </div>
          )}
          {product.specifications?.map((spec) => (
            <div key={spec.id} className="flex justify-between py-2.5 px-3 bg-slate-50 rounded-xl text-xs">
              <span className="font-semibold text-slate-500">{spec.key}</span>
              <span className="font-bold text-slate-900">{spec.value}</span>
            </div>
          ))}
        </div>
      </section>

      {/* Frequently Bought Together */}
      {product.frequently_bought_together && product.frequently_bought_together.length > 0 && (
        <section className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-black text-slate-900">Frequently Bought Together</h2>
              <p className="text-xs text-slate-500">Complete your setup with compatible accessories</p>
            </div>
            <button
              type="button"
              onClick={handleAddBundle}
              disabled={actionLoading}
              className="px-4 py-2.5 bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] font-black text-xs rounded-xl flex items-center gap-1.5 self-start"
            >
              <Plus className="w-4 h-4" /> Add Bundle to Cart
            </button>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            {product.frequently_bought_together.map((item) => (
              <ProductCard key={`fbt-${item.id}`} product={item} />
            ))}
          </div>
        </section>
      )}

      {/* Customer Reviews */}
      <section className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
          <div>
            <h2 className="text-lg font-black text-slate-900">Customer Reviews &amp; Ratings</h2>
            <p className="text-xs text-slate-500">Verified buyer feedback</p>
          </div>
          <div className="flex items-center space-x-2">
            <span className="text-2xl font-black text-slate-900">{parseFloat(product.rating || 4.5).toFixed(1)}</span>
            <div className="flex text-amber-400">
              {[...Array(5)].map((_, i) => <Star key={i} className="w-4 h-4 fill-current" />)}
            </div>
            <span className="text-xs text-slate-500 font-semibold">({reviews.length} written reviews)</span>
          </div>
        </div>

        <form onSubmit={handleReviewSubmit} className="bg-slate-50 p-5 rounded-2xl border border-slate-200 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold text-slate-800 uppercase">{editingReviewId ? 'Edit Your Review' : 'Write a Review'}</h3>
            {editingReviewId && (
              <button
                type="button"
                onClick={() => { setEditingReviewId(null); setReviewTitle(''); setReviewComment(''); setReviewRating(5); }}
                className="text-[11px] font-bold text-slate-500 hover:underline"
              >
                Cancel Edit
              </button>
            )}
          </div>
          {reviewSuccess && <p className="text-xs font-bold text-emerald-700">Review saved successfully!</p>}
          <div className="flex flex-wrap gap-3">
            <select value={reviewRating} onChange={(e) => setReviewRating(Number(e.target.value))} className="text-xs p-2 border border-slate-300 rounded-xl bg-white">
              {[5, 4, 3, 2, 1].map((r) => <option key={r} value={r}>{r} Stars</option>)}
            </select>
            <input
              type="text"
              placeholder="Review headline"
              value={reviewTitle}
              onChange={(e) => setReviewTitle(e.target.value)}
              className="flex-1 text-xs p-2 border border-slate-300 rounded-xl bg-white"
            />
          </div>
          <textarea
            rows="2"
            required
            placeholder="Share your experience with this product..."
            value={reviewComment}
            onChange={(e) => setReviewComment(e.target.value)}
            className="w-full text-xs p-2.5 border border-slate-300 rounded-xl bg-white"
          />
          <button type="submit" disabled={submittingReview} className="px-5 py-2 bg-[#0B0B0C] text-white text-xs font-bold rounded-xl">
            {submittingReview ? 'Saving...' : editingReviewId ? 'Update Review' : 'Submit Review'}
          </button>
        </form>

        <div className="space-y-4">
          {reviews.length === 0 ? (
            <p className="text-xs text-slate-500">No written reviews yet. Be the first to review this product!</p>
          ) : (
            reviews.map((r) => {
              const isOwn = isAuthenticated && (user?.id === r.user?.id || user?.username === r.user_username);
              return (
                <div key={r.id} className="p-4 rounded-2xl border border-slate-100 bg-slate-50/50 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold text-slate-900">{r.user_username || r.user?.username || 'Customer'}</span>
                      {r.is_verified_purchase && (
                        <span className="text-[10px] text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded font-bold">Verified Purchase</span>
                      )}
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-[11px] text-slate-400">{new Date(r.created_at).toLocaleDateString()}</span>
                      {isOwn && (
                        <>
                          <button type="button" onClick={() => handleEditReview(r)} className="text-slate-500 hover:text-blue-600 p-1" aria-label="Edit review">
                            <Edit2 className="w-3.5 h-3.5" />
                          </button>
                          <button type="button" onClick={() => handleDeleteReview(r.id)} className="text-slate-500 hover:text-rose-600 p-1" aria-label="Delete review">
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        </>
                      )}
                    </div>
                  </div>
                  <div className="flex text-amber-400">
                    {[...Array(r.rating)].map((_, i) => <Star key={i} className="w-3.5 h-3.5 fill-current" />)}
                  </div>
                  {r.title && <p className="text-xs font-bold text-slate-800">{r.title}</p>}
                  <p className="text-xs text-slate-600">{r.comment}</p>
                </div>
              );
            })
          )}
        </div>
      </section>

      {/* Related Products */}
      {product.related_products && product.related_products.length > 0 && (
        <section className="space-y-6">
          <h2 className="text-xl font-black text-slate-900">Related Products</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {product.related_products.slice(0, 4).map((rel) => (
              <ProductCard key={`rel-${rel.id}`} product={rel} />
            ))}
          </div>
        </section>
      )}

      {/* Fullscreen Zoom Dialog */}
      <dialog ref={zoomDialogRef} aria-labelledby={zoomTitleId} closedby="any" className="rounded-3xl max-w-3xl w-full p-4 bg-white border border-slate-200 shadow-2xl">
        <div className="flex items-center justify-between pb-3 border-b border-slate-100">
          <h1 id={zoomTitleId} className="text-sm font-black text-slate-900">{product.name}</h1>
          <button type="button" onClick={() => zoomDialogRef.current?.close()} aria-label="Close zoom view" className="p-1.5 rounded-lg bg-slate-100 hover:bg-slate-200">
            <X className="w-4 h-4" />
          </button>
        </div>
        <div className="p-4 flex items-center justify-center max-h-[75vh]">
          <img src={selectedImage} alt={product.name} className="max-h-[68vh] w-auto object-contain" />
        </div>
      </dialog>
    </div>
  );
};

export default ProductDetailPage;
