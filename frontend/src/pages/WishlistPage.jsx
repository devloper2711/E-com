import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Heart, ShoppingBag, Trash2, CheckCircle2, AlertCircle } from 'lucide-react';
import { useWishlist } from '../context/WishlistContext';
import { useCart } from '../context/CartContext';
import api from '../api/axios';
import ProductCard from '../components/ProductCard';

const WishlistPage = () => {
  const { wishlistItems, wishlistCount, removeFromWishlist, fetchWishlist, loading } = useWishlist();
  const { fetchCart } = useCart();
  const [feedback, setFeedback] = useState({ type: '', text: '' });

  const handleMoveToCart = async (product, itemId) => {
    setFeedback({ type: '', text: '' });
    try {
      const res = await api.post(`wishlist/item/${itemId}/move-to-cart/`);
      await Promise.all([fetchCart(), fetchWishlist()]);
      setFeedback({ type: 'success', text: res.data?.message || `Moved ${product.name} from wishlist to cart!` });
    } catch (err) {
      setFeedback({ type: 'error', text: err.response?.data?.error || err.message || 'Failed to move to cart' });
    }
  };

  const handleRemove = async (itemId) => {
    setFeedback({ type: '', text: '' });
    try {
      await removeFromWishlist(itemId);
      setFeedback({ type: 'success', text: 'Removed item from wishlist.' });
    } catch (err) {
      setFeedback({ type: 'error', text: err.response?.data?.error || 'Failed to remove item' });
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div className="flex items-center justify-between pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-black text-slate-900">My Wishlist</h1>
          <p className="text-xs text-slate-500">Your favorite audio products saved for later ({wishlistCount} items)</p>
        </div>
      </div>

      {feedback.text && (
        <div
          role={feedback.type === 'error' ? 'alert' : 'status'}
          className={`p-3 rounded-xl text-xs font-bold flex items-center gap-2 border ${
            feedback.type === 'error'
              ? 'bg-rose-50 text-rose-800 border-rose-200'
              : 'bg-emerald-50 text-emerald-800 border-emerald-200'
          }`}
        >
          {feedback.type === 'error' ? <AlertCircle className="w-4 h-4 flex-shrink-0" /> : <CheckCircle2 className="w-4 h-4 flex-shrink-0" />}
          <span>{feedback.text}</span>
        </div>
      )}

      {loading ? (
        <div className="text-center py-16">
          <div className="w-10 h-10 border-4 border-[#FFBE00] border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
          <p className="text-xs text-slate-500">Loading wishlist items...</p>
        </div>
      ) : wishlistItems.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center space-y-3">
          <Heart className="w-12 h-12 text-slate-300 mx-auto" />
          <h3 className="text-base font-bold text-slate-800">Your wishlist is currently empty</h3>
          <p className="text-xs text-slate-500">Tap the heart icon on any product card to save it here.</p>
          <Link
            to="/products"
            className="inline-block mt-2 px-5 py-2.5 bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] font-black text-xs rounded-xl"
          >
            Browse Products
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
          {wishlistItems.map((item) => (
            <div key={item.id} className="relative group">
              <ProductCard product={item.product} />
              <div className="grid grid-cols-2 gap-2 mt-2">
                <button
                  type="button"
                  onClick={() => handleMoveToCart(item.product, item.id)}
                  className="py-1.5 bg-[#FFBE00] hover:bg-[#E5A800] text-black rounded-xl text-xs font-black transition flex items-center justify-center gap-1"
                >
                  <ShoppingBag className="w-3.5 h-3.5" /> Move to Cart
                </button>
                <button
                  type="button"
                  onClick={() => handleRemove(item.id)}
                  className="py-1.5 bg-slate-100 hover:bg-rose-50 text-slate-600 hover:text-rose-600 rounded-xl text-xs font-bold transition flex items-center justify-center gap-1"
                >
                  <Trash2 className="w-3.5 h-3.5" /> Remove
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default WishlistPage;
