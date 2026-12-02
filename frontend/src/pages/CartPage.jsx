import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Trash2,
  ArrowRight,
  ShieldCheck,
  ShoppingBag,
  Tag,
  Check,
  AlertCircle
} from 'lucide-react';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import api, { resolveMediaUrl } from '../api/axios';

const CartPage = () => {
  const {
    items,
    totalItems,
    subtotal,
    originalSubtotal,
    discountSavings,
    deliveryCharge,
    grandTotal,
    updateQuantity,
    removeItem,
    clearCart,
  } = useCart();
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();

  const [couponCode, setCouponCode] = useState('');
  const [couponDiscount, setCouponDiscount] = useState(0);
  const [couponMsg, setCouponMsg] = useState('');
  const [couponError, setCouponError] = useState('');
  const [applyingCoupon, setApplyingCoupon] = useState(false);

  const handleApplyCoupon = async (e) => {
    e.preventDefault();
    if (!couponCode.trim()) return;
    setApplyingCoupon(true);
    setCouponMsg('');
    setCouponError('');
    try {
      const res = await api.post('coupons/apply/', {
        code: couponCode.trim(),
        subtotal,
      });
      setCouponDiscount(res.data.discount);
      setCouponMsg(res.data.message);
    } catch (err) {
      setCouponError(err.response?.data?.error || 'Invalid coupon code');
      setCouponDiscount(0);
    } finally {
      setApplyingCoupon(false);
    }
  };

  const finalGrandTotal = Math.max(0, grandTotal - couponDiscount);

  if (!isAuthenticated) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center space-y-4">
        <div className="w-16 h-16 bg-[#FFFBEB] text-[#B48200] border border-[#FFBE00]/30 rounded-full flex items-center justify-center mx-auto">
          <ShoppingBag className="w-8 h-8" />
        </div>
        <h2 className="text-xl font-bold text-slate-800">Please Sign In to View Your Cart</h2>
        <p className="text-xs text-slate-500 max-w-sm mx-auto">
          Sign in to access your saved cart stored securely in your account across sessions.
        </p>
        <Link to="/login" className="inline-block px-6 py-2.5 bg-[#FFBE00] text-[#0B0B0C] font-black text-xs rounded-xl shadow-md hover:bg-[#E5A800]">
          Sign In to Continue
        </Link>
      </div>
    );
  }

  if (items.length === 0) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center space-y-4">
        <div className="w-16 h-16 bg-slate-100 text-slate-400 rounded-full flex items-center justify-center mx-auto">
          <ShoppingBag className="w-8 h-8" />
        </div>
        <h2 className="text-xl font-black text-slate-800">Your Shopping Cart is Empty</h2>
        <p className="text-xs text-slate-500 max-w-sm mx-auto">
          Explore wireless earbuds, Bluetooth speakers, headphones, and accessories to fill your cart.
        </p>
        <Link to="/products" className="inline-block px-6 py-2.5 bg-[#FFBE00] text-[#0B0B0C] font-black text-xs rounded-xl shadow-md hover:bg-[#E5A800]">
          Explore Products
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-black text-slate-900">
          Shopping Cart ({totalItems} {totalItems === 1 ? 'item' : 'items'})
        </h1>
        <button type="button" onClick={clearCart} className="text-xs font-bold text-rose-600 hover:text-rose-700 underline">
          Empty Cart
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div className="lg:col-span-8 space-y-4">
          {items.map((item) => {
            const prod = item.product;
            const price = Number(item.unit_price ?? prod.effective_price ?? prod.discounted_price ?? prod.original_price);
            const origPrice = Number(prod.original_price);
            const maxStock = item.variant ? item.variant.stock_quantity : (prod.available_stock ?? prod.stock_quantity);
            const primaryImg = resolveMediaUrl(prod.primary_image || prod.images?.[0]?.url || prod.images?.[0]?.image_url);

            return (
              <div key={item.id} className="bg-white rounded-2xl border border-slate-200 p-4 sm:p-5 flex flex-col sm:flex-row items-center sm:items-start gap-4 shadow-sm">
                <Link to={`/product/${prod.slug || prod.id}`} className="w-24 h-24 sm:w-28 sm:h-28 bg-slate-50 rounded-xl p-2 flex-shrink-0 flex items-center justify-center border border-slate-100">
                  <img src={primaryImg} alt={prod.name} className="w-full h-full object-contain" />
                </Link>

                <div className="flex-1 space-y-2 text-center sm:text-left w-full">
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] font-bold text-[#B48200] uppercase tracking-wide">{prod.brand?.name}</span>
                    <button type="button" onClick={() => removeItem(item.id)} className="text-slate-400 hover:text-rose-600 p-1 transition" aria-label="Remove item">
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>

                  <Link to={`/product/${prod.slug || prod.id}`} className="font-bold text-slate-900 text-sm hover:text-[#B48200] line-clamp-2 block">
                    {prod.name} {item.variant ? `(${item.variant.name})` : ''}
                  </Link>

                  <div className="flex items-baseline space-x-2 justify-center sm:justify-start">
                    <span className="text-base font-black text-slate-900">₹{price.toLocaleString('en-IN')}</span>
                    {origPrice > price && (
                      <span className="text-xs text-slate-400 line-through">₹{origPrice.toLocaleString('en-IN')}</span>
                    )}
                  </div>

                  <div className="flex items-center justify-between pt-2 border-t border-slate-100">
                    <div className="flex items-center space-x-2">
                      <span className="text-xs font-semibold text-slate-600">Qty:</span>
                      <div className="flex items-center border border-slate-300 rounded-lg bg-white overflow-hidden shadow-sm">
                        <button type="button" onClick={() => updateQuantity(item.id, Math.max(1, item.quantity - 1))} className="px-2.5 py-0.5 text-xs font-bold text-slate-600 hover:bg-slate-100">-</button>
                        <span className="px-3 py-0.5 text-xs font-bold text-slate-900">{item.quantity}</span>
                        <button type="button" onClick={() => updateQuantity(item.id, Math.min(maxStock, item.quantity + 1))} disabled={item.quantity >= maxStock} className="px-2.5 py-0.5 text-xs font-bold text-slate-600 hover:bg-slate-100 disabled:opacity-40">+</button>
                      </div>
                      <span className="text-[10px] text-slate-400">({maxStock} in stock)</span>
                    </div>

                    <div className="text-right">
                      <span className="text-xs text-slate-500">Item Total: </span>
                      <span className="text-sm font-black text-slate-900">₹{(price * item.quantity).toLocaleString('en-IN')}</span>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        <div className="lg:col-span-4 space-y-6">
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800 flex items-center gap-1.5">
              <Tag className="w-4 h-4 text-[#B48200]" /> Apply Promo Coupon
            </h3>

            {couponMsg && (
              <div role="status" className="p-2.5 bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold rounded-xl flex items-center gap-1.5">
                <Check className="w-4 h-4 text-emerald-600" />
                <span>{couponMsg}</span>
              </div>
            )}
            {couponError && (
              <div role="alert" className="p-2.5 bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold rounded-xl flex items-center gap-1.5">
                <AlertCircle className="w-4 h-4 text-rose-600" />
                <span>{couponError}</span>
              </div>
            )}

            <form onSubmit={handleApplyCoupon} className="flex gap-2">
              <input
                type="text"
                placeholder="Enter coupon code"
                value={couponCode}
                onChange={(e) => setCouponCode(e.target.value.toUpperCase())}
                className="w-full text-xs font-mono font-bold uppercase p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
              />
              <button
                type="submit"
                disabled={applyingCoupon || !couponCode.trim()}
                className="px-4 py-2.5 bg-[#0B0B0C] hover:bg-slate-800 text-white font-bold text-xs rounded-xl transition disabled:opacity-50"
              >
                {applyingCoupon ? '...' : 'Apply'}
              </button>
            </form>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
            <h3 className="text-sm font-black text-slate-900 pb-3 border-b border-slate-100">Price Details</h3>
            <div className="space-y-2.5 text-xs text-slate-600">
              <div className="flex justify-between">
                <span>Total MRP ({totalItems} items)</span>
                <span>₹{originalSubtotal.toLocaleString('en-IN')}</span>
              </div>
              {discountSavings > 0 && (
                <div className="flex justify-between text-emerald-600 font-semibold">
                  <span>Product / Sale Discount</span>
                  <span>-₹{discountSavings.toLocaleString('en-IN')}</span>
                </div>
              )}
              {couponDiscount > 0 && (
                <div className="flex justify-between text-emerald-600 font-semibold">
                  <span>Coupon Savings ({couponCode})</span>
                  <span>-₹{couponDiscount.toLocaleString('en-IN')}</span>
                </div>
              )}
              <div className="flex justify-between">
                <span>Delivery Charges</span>
                <span>{deliveryCharge === 0 ? <span className="text-emerald-600 font-bold uppercase">FREE</span> : `₹${deliveryCharge}`}</span>
              </div>
            </div>

            <div className="pt-3 border-t border-slate-200 flex justify-between items-baseline">
              <span className="text-sm font-black text-slate-900">Estimated Total</span>
              <span className="text-2xl font-black text-slate-900">₹{finalGrandTotal.toLocaleString('en-IN')}</span>
            </div>

            <button
              type="button"
              onClick={() => navigate('/checkout', { state: { couponCode: couponDiscount > 0 ? couponCode : '', couponDiscount } })}
              className="w-full py-3.5 bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] rounded-xl text-xs font-black uppercase tracking-wider shadow-lg shadow-[#FFBE00]/25 transition flex items-center justify-center space-x-2"
            >
              <span>Proceed to Checkout</span>
              <ArrowRight className="w-4 h-4" />
            </button>

            <div className="pt-2 flex items-center justify-center space-x-1.5 text-slate-400 text-[11px]">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
              <span>Totals validated on server • Verified GST Invoicing</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CartPage;
