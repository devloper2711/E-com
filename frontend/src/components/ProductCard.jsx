import React, { useState, useRef, useId, useEffect } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { Heart, Star, ShoppingCart, Check, AlertCircle, Eye, X, ShieldCheck } from 'lucide-react';
import { useCart } from '../context/CartContext';
import { useWishlist } from '../context/WishlistContext';
import { useAuth } from '../context/AuthContext';
import { resolveMediaUrl, handleImageError } from '../api/axios';

const QuickViewDialog = ({
  dialogRef,
  titleId,
  product,
  primaryImg,
  sellingPrice,
  originalPrice,
  discountPct,
  adding,
  added,
  onAddToCart,
  onClose,
}) => (
  <dialog
    ref={dialogRef}
    aria-labelledby={titleId}
    closedby="any"
    className="rounded-3xl max-w-2xl w-full p-0 border border-slate-200 shadow-2xl bg-white"
  >
    <div className="p-6 sm:p-7 space-y-5">
      <div className="flex items-start justify-between gap-4 pb-3 border-b border-slate-100">
        <div>
          <span className="text-[11px] font-black uppercase tracking-wider text-[#B48200]">
            {product.brand?.name} • {product.category?.name}
          </span>
          <h1 id={titleId} className="text-lg font-black text-slate-900 mt-0.5">{product.name}</h1>
        </div>
        <button
          type="button"
          onClick={onClose}
          aria-label="Close quick view"
          className="p-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 items-center">
        <div className="aspect-square bg-slate-50 rounded-2xl p-5 flex items-center justify-center border border-slate-100">
          <img src={primaryImg} alt={product.name} onError={handleImageError} className="w-full h-full object-contain" />
        </div>
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <span className="inline-flex items-center bg-[#FFFBEB] text-[#B48200] px-2 py-0.5 rounded-md text-xs font-bold border border-[#FFBE00]/30">
              {parseFloat(product.rating || 4.5).toFixed(1)} <Star className="w-3 h-3 ml-1 fill-[#FFBE00] text-[#FFBE00]" />
            </span>
            <span className="text-xs text-slate-500">({product.review_count || 0} reviews)</span>
          </div>

          <div className="flex items-baseline gap-2.5">
            <span className="text-2xl font-black text-slate-900">₹{sellingPrice.toLocaleString('en-IN')}</span>
            {discountPct > 0 && (
              <>
                <span className="text-sm text-slate-400 line-through">₹{originalPrice.toLocaleString('en-IN')}</span>
                <span className="text-xs font-black text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">{discountPct}% OFF</span>
              </>
            )}
          </div>

          {product.active_promotion && (
            <div className="text-[11px] font-bold bg-rose-50 text-rose-700 border border-rose-200 px-2.5 py-1 rounded-lg">
              Sale: {product.active_promotion.name} ({product.active_promotion.discount_percentage}% OFF)
            </div>
          )}

          <p className="text-xs text-slate-600">
            SKU: <span className="font-mono font-semibold">{product.sku}</span> • {product.warranty}
          </p>
          <p className="text-xs font-bold text-slate-800 flex items-center gap-1.5">
            <ShieldCheck className="w-4 h-4 text-emerald-600" />
            {product.stock_quantity > 0 ? `In Stock (${product.stock_quantity} available)` : 'Currently Out of Stock'}
          </p>

          <div className="flex gap-2 pt-2">
            <button
              type="button"
              onClick={onAddToCart}
              disabled={product.stock_quantity <= 0 || adding}
              className="flex-1 py-2.5 px-4 rounded-xl bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] text-xs font-black disabled:opacity-50"
            >
              {added ? 'Added to Cart!' : adding ? 'Adding...' : 'Add to Cart'}
            </button>
            <Link
              to={`/product/${product.slug || product.id}`}
              onClick={onClose}
              className="py-2.5 px-4 rounded-xl bg-slate-900 hover:bg-black text-white text-xs font-bold"
            >
              Full Details
            </Link>
          </div>
        </div>
      </div>
    </div>
  </dialog>
);

const ProductCard = ({ product, viewMode = 'grid' }) => {
  const { addToCart } = useCart();
  const { isInWishlist, toggleWishlist } = useWishlist();
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const dialogRef = useRef(null);
  const titleId = useId();

  const [adding, setAdding] = useState(false);
  const [added, setAdded] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState('');

  useEffect(() => {
    const dialog = dialogRef.current;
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

  const isFavorited = isInWishlist(product.id);
  const rawImg = product.primary_image || product.images?.[0]?.url || product.images?.[0]?.image_url;
  const primaryImg = resolveMediaUrl(rawImg);

  const sellingPrice = Number(product.effective_price ?? product.discounted_price ?? product.original_price);
  const originalPrice = Number(product.original_price);
  const discountPct = Number(product.effective_discount_percentage ?? product.discount_percentage ?? 0);

  const requireAuthRedirect = () => {
    navigate('/login', { state: { from: location } });
  };

  const handleAddToCart = async (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (!isAuthenticated) {
      requireAuthRedirect();
      return;
    }
    try {
      setAdding(true);
      setFeedbackMsg('');
      await addToCart(product.id, 1);
      setAdded(true);
      setTimeout(() => setAdded(false), 2000);
    } catch (err) {
      setFeedbackMsg(err.response?.data?.error || err.message || 'Unable to add to cart');
    } finally {
      setAdding(false);
    }
  };

  const handleToggleWishlist = async (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (!isAuthenticated) {
      requireAuthRedirect();
      return;
    }
    try {
      await toggleWishlist(product.id);
    } catch {
      requireAuthRedirect();
    }
  };

  const openQuickView = (e) => {
    e.preventDefault();
    e.stopPropagation();
    dialogRef.current?.showModal();
  };

  const closeQuickView = () => {
    dialogRef.current?.close();
  };

  if (viewMode === 'list') {
    return (
      <>
        <div className="group bg-white rounded-2xl border border-slate-200 hover:border-[#FFBE00] hover:shadow-lg transition-all p-4 flex flex-col sm:flex-row gap-5 items-center relative">
          <Link to={`/product/${product.slug || product.id}`} className="w-36 h-36 bg-slate-50 rounded-xl p-3 flex-shrink-0 flex items-center justify-center relative">
            {discountPct > 0 && (
              <span className="absolute top-2 left-2 bg-[#FFBE00] text-[#0B0B0C] text-[10px] font-black px-2 py-0.5 rounded-full">
                {discountPct}% OFF
              </span>
            )}
            <img src={primaryImg} alt={product.name} onError={handleImageError} loading="lazy" className="w-full h-full object-contain" />
          </Link>

          <div className="flex-1 min-w-0 space-y-2">
            <div className="flex flex-wrap items-center gap-2 text-[11px]">
              <span className="font-black text-[#B48200] uppercase">{product.brand?.name}</span>
              <span className="text-slate-400">•</span>
              <span className="text-slate-600">{product.category?.name}</span>
              {product.is_bestseller && <span className="bg-amber-100 text-amber-900 font-bold px-2 py-0.5 rounded-full text-[10px]">Best Seller</span>}
              {product.is_new_arrival && <span className="bg-blue-100 text-blue-800 font-bold px-2 py-0.5 rounded-full text-[10px]">New Arrival</span>}
            </div>
            <Link to={`/product/${product.slug || product.id}`} className="block font-bold text-slate-900 text-base hover:text-[#B48200] transition-colors">
              {product.name}
            </Link>
            <div className="flex items-center space-x-2">
              <span className="inline-flex items-center bg-[#FFFBEB] text-[#B48200] px-1.5 py-0.5 rounded text-xs font-bold border border-[#FFBE00]/30">
                {parseFloat(product.rating || 4.5).toFixed(1)} <Star className="w-3 h-3 ml-1 fill-[#FFBE00] text-[#FFBE00]" />
              </span>
              <span className="text-xs text-slate-600">({product.review_count || 0} reviews)</span>
              <span className={`text-xs font-bold ml-2 ${product.stock_quantity > 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
                {product.stock_quantity > 0 ? 'In Stock' : 'Out of Stock'}
              </span>
            </div>
            {feedbackMsg && <p className="text-[11px] text-rose-600 font-semibold">{feedbackMsg}</p>}
          </div>

          <div className="sm:text-right space-y-2 flex-shrink-0 w-full sm:w-44">
            <div>
              <span className="text-xl font-black text-slate-900">₹{sellingPrice.toLocaleString('en-IN')}</span>
              {discountPct > 0 && (
                <span className="text-xs text-slate-500 line-through ml-2">₹{originalPrice.toLocaleString('en-IN')}</span>
              )}
            </div>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={handleAddToCart}
                disabled={product.stock_quantity <= 0 || adding}
                className={`flex-1 py-2 px-3 rounded-xl text-xs font-black transition flex items-center justify-center gap-1 ${
                  added ? 'bg-emerald-600 text-white' : 'bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] disabled:bg-slate-200 disabled:text-slate-500'
                }`}
              >
                <ShoppingCart className="w-3.5 h-3.5" />
                <span>{product.stock_quantity <= 0 ? 'Out of Stock' : added ? 'Added' : 'Add'}</span>
              </button>
              <button type="button" onClick={openQuickView} className="p-2 rounded-xl border border-slate-200 hover:border-[#FFBE00]" title="Quick View" aria-label="Quick View">
                <Eye className="w-4 h-4 text-slate-600" />
              </button>
              <button type="button" onClick={handleToggleWishlist} className="p-2 rounded-xl border border-slate-200 hover:border-rose-300" title="Wishlist" aria-label="Toggle Wishlist">
                <Heart className={`w-4 h-4 ${isFavorited ? 'fill-rose-500 text-rose-500' : 'text-slate-400'}`} />
              </button>
            </div>
          </div>
        </div>
        <QuickViewDialog
          dialogRef={dialogRef}
          titleId={titleId}
          product={product}
          primaryImg={primaryImg}
          sellingPrice={sellingPrice}
          originalPrice={originalPrice}
          discountPct={discountPct}
          adding={adding}
          added={added}
          onAddToCart={handleAddToCart}
          onClose={closeQuickView}
        />
      </>
    );
  }

  return (
    <>
      <div className="group bg-white rounded-2xl border border-slate-200 hover:border-[#FFBE00] hover:shadow-xl transition-all duration-300 flex flex-col h-full overflow-hidden relative">
        {/* Top badges */}
        <div className="absolute top-3 left-3 z-10 flex flex-col gap-1">
          {discountPct > 0 && (
            <span className="bg-[#FFBE00] text-[#0B0B0C] text-[11px] font-black px-2 py-0.5 rounded-full shadow-sm w-fit">
              {discountPct}% OFF
            </span>
          )}
          {product.is_bestseller && (
            <span className="bg-slate-900 text-[#FFBE00] text-[10px] font-bold px-2 py-0.5 rounded-full shadow-sm w-fit">
              Best Seller
            </span>
          )}
          {product.is_new_arrival && !product.is_bestseller && (
            <span className="bg-blue-600 text-white text-[10px] font-bold px-2 py-0.5 rounded-full shadow-sm w-fit">
              New Arrival
            </span>
          )}
        </div>

        {/* Top-right action buttons: Wishlist + Quick View */}
        <div className="absolute top-3 right-3 z-10 flex flex-col gap-1.5">
          <button
            type="button"
            onClick={handleToggleWishlist}
            className={`p-2 rounded-full backdrop-blur-md transition-all shadow-sm ${
              isFavorited
                ? 'bg-rose-50 text-rose-500'
                : 'bg-white/90 text-slate-400 hover:text-rose-500 hover:bg-white'
            }`}
            title={isFavorited ? 'Remove from Wishlist' : 'Add to Wishlist'}
            aria-label={isFavorited ? 'Remove from Wishlist' : 'Add to Wishlist'}
          >
            <Heart className={`w-4 h-4 ${isFavorited ? 'fill-current' : ''}`} />
          </button>
          <button
            type="button"
            onClick={openQuickView}
            className="p-2 rounded-full bg-white/90 text-slate-500 hover:text-slate-900 hover:bg-white backdrop-blur-md shadow-sm transition-all"
            title="Quick View"
            aria-label={`Quick view ${product.name}`}
          >
            <Eye className="w-4 h-4" />
          </button>
        </div>

        {/* Product Image */}
        <Link
          to={`/product/${product.slug || product.id}`}
          className="block relative aspect-square overflow-hidden bg-slate-50 flex items-center justify-center p-4"
        >
          <img
            src={primaryImg}
            alt={product.name}
            onError={handleImageError}
            className="w-full h-full object-contain group-hover:scale-105 transition-transform duration-500"
            loading="lazy"
          />
        </Link>

        {/* Product Information */}
        <div className="p-4 flex flex-col flex-1">
          <div className="flex items-center justify-between text-xs mb-1">
            <span className="font-black text-[#B48200] uppercase tracking-wider text-[11px]">
              {product.brand?.name || 'TechBazaar'}
            </span>
            <span className="text-slate-600 text-[11px] truncate max-w-[110px]">
              {product.category?.name}
            </span>
          </div>

          <Link
            to={`/product/${product.slug || product.id}`}
            className="font-semibold text-slate-900 text-sm hover:text-[#B48200] line-clamp-2 transition-colors mb-2 min-h-[40px]"
            title={product.name}
          >
            {product.name}
          </Link>

          <div className="flex items-center space-x-1.5 mb-3">
            <div className="flex items-center bg-[#FFFBEB] text-[#B48200] px-1.5 py-0.5 rounded-md text-xs font-bold border border-[#FFBE00]/30">
              <span>{parseFloat(product.rating || 4.5).toFixed(1)}</span>
              <Star className="w-3 h-3 ml-1 fill-[#FFBE00] text-[#FFBE00]" />
            </div>
            <span className="text-xs text-slate-600">({product.review_count || 0})</span>
            {product.stock_quantity <= 5 && product.stock_quantity > 0 && (
              <span className="text-[10px] text-amber-600 font-semibold ml-auto">
                Only {product.stock_quantity} left!
              </span>
            )}
          </div>

          <div className="mt-auto pt-2 border-t border-slate-100 flex items-baseline justify-between mb-3">
            <div>
              <span className="text-lg font-black text-slate-900">
                ₹{sellingPrice.toLocaleString('en-IN')}
              </span>
              {discountPct > 0 && (
                <span className="text-xs text-slate-500 line-through ml-2">
                  ₹{originalPrice.toLocaleString('en-IN')}
                </span>
              )}
            </div>
            <span className={`text-[10px] font-bold ${product.stock_quantity > 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
              {product.stock_quantity > 0 ? 'In Stock' : 'Sold Out'}
            </span>
          </div>

          {feedbackMsg && (
            <p className="text-[11px] text-rose-600 font-semibold mb-2">{feedbackMsg}</p>
          )}

          {product.stock_quantity > 0 ? (
            <button
              type="button"
              onClick={handleAddToCart}
              disabled={adding}
              className={`w-full py-2 px-3 rounded-xl text-xs font-black transition-all flex items-center justify-center space-x-1.5 ${
                added
                  ? 'bg-emerald-600 text-white'
                  : 'bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] shadow-sm hover:shadow-md'
              }`}
            >
              {added ? (
                <>
                  <Check className="w-4 h-4" />
                  <span>Added to Cart!</span>
                </>
              ) : (
                <>
                  <ShoppingCart className="w-4 h-4" />
                  <span>{adding ? 'Adding...' : 'Add to Cart'}</span>
                </>
              )}
            </button>
          ) : (
            <button
              type="button"
              disabled
              className="w-full py-2 px-3 rounded-xl text-xs font-bold bg-slate-200 text-slate-500 cursor-not-allowed flex items-center justify-center space-x-1"
            >
              <AlertCircle className="w-4 h-4" />
              <span>Out of Stock</span>
            </button>
          )}
        </div>
      </div>
      <QuickViewDialog
        dialogRef={dialogRef}
        titleId={titleId}
        product={product}
        primaryImg={primaryImg}
        sellingPrice={sellingPrice}
        originalPrice={originalPrice}
        discountPct={discountPct}
        adding={adding}
        added={added}
        onAddToCart={handleAddToCart}
        onClose={closeQuickView}
      />
    </>
  );
};

export default ProductCard;
