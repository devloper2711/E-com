import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Sparkles,
  ArrowRight,
  TrendingUp,
  Award,
  Zap,
  Tag,
  Star,
  Quote,
  Headphones,
  Speaker,
  Activity,
  Cable,
  Clock,
  Percent,
  AlertCircle
} from 'lucide-react';
import api, { resolveMediaUrl, handleImageError, toArray, API_BASE_URL } from '../api/axios';
import { useAuth } from '../context/AuthContext';
import ProductCard from '../components/ProductCard';

const HomePage = () => {
  const { isAuthenticated } = useAuth();
  const [featured, setFeatured] = useState([]);
  const [bestsellers, setBestsellers] = useState([]);
  const [trending, setTrending] = useState([]);
  const [newArrivals, setNewArrivals] = useState([]);
  const [specialOffers, setSpecialOffers] = useState([]);
  const [discounted, setDiscounted] = useState([]);
  const [recentlyViewed, setRecentlyViewed] = useState([]);
  const [categories, setCategories] = useState([]);
  const [brands, setBrands] = useState([]);
  const [banners, setBanners] = useState([]);
  const [activePromos, setActivePromos] = useState([]);
  const [publicReviews, setPublicReviews] = useState([]);
  const [activeBannerIdx, setActiveBannerIdx] = useState(0);
  const [loading, setLoading] = useState(true);
  const [backendUnavailable, setBackendUnavailable] = useState(false);

  useEffect(() => {
    const fetchHomeData = async () => {
      try {
        setLoading(true);
        setBackendUnavailable(false);
        const [
          featRes, bestRes, trendRes, newRes, specRes, discRes,
          catRes, brandRes, bannerRes, promoRes, revRes
        ] = await Promise.all([
          api.get('products/?featured=true'),
          api.get('products/?bestseller=true'),
          api.get('products/?trending=true'),
          api.get('products/?new_arrival=true'),
          api.get('products/?special_offer=true'),
          api.get('products/?discounted_only=true&sort=discount'),
          api.get('categories/'),
          api.get('brands/'),
          api.get('dashboard/banners/'),
          api.get('coupons/promotions/active/').catch(() => ({ data: [] })),
          api.get('dashboard/reviews/public/').catch(() => ({ data: [] })),
        ]);

        const sliceList = (res, n) => toArray(res.data).slice(0, n);
        setFeatured(sliceList(featRes, 4));
        setBestsellers(sliceList(bestRes, 8));
        setTrending(sliceList(trendRes, 4));
        setNewArrivals(sliceList(newRes, 4));
        setSpecialOffers(sliceList(specRes, 4));
        setDiscounted(sliceList(discRes, 4));
        setCategories(toArray(catRes.data));
        setBrands(toArray(brandRes.data));
        setBanners(toArray(bannerRes.data));
        setActivePromos(toArray(promoRes.data));
        setPublicReviews(toArray(revRes.data));
      } catch {
        setBackendUnavailable(true);
      } finally {
        setLoading(false);
      }
    };

    fetchHomeData();
  }, []);

  useEffect(() => {
    if (!isAuthenticated) return;
    api.get('accounts/recently-viewed/')
      .then((res) => setRecentlyViewed(toArray(res.data).slice(0, 4)))
      .catch(() => {});
  }, [isAuthenticated]);

  const visibleRecentlyViewed = isAuthenticated ? recentlyViewed : [];

  const getCategoryIcon = (slug) => {
    switch (slug) {
      case 'tws-earbuds':
        return <Headphones className="w-8 h-8 text-blue-600" aria-hidden="true" />;
      case 'bluetooth-neckbands':
        return <Activity className="w-8 h-8 text-indigo-600" aria-hidden="true" />;
      case 'wireless-headphones':
        return <Headphones className="w-8 h-8 text-violet-600" aria-hidden="true" />;
      case 'bluetooth-speakers':
        return <Speaker className="w-8 h-8 text-amber-600" aria-hidden="true" />;
      default:
        return <Cable className="w-8 h-8 text-emerald-600" aria-hidden="true" />;
    }
  };

  const activeBanner = banners.length > 0 ? banners[activeBannerIdx] : null;
  const recommended = featured.length > 0 ? featured : bestsellers.slice(0, 4);

  return (
    <div className="space-y-12 pb-16">
      {/* 1. Dynamic Hero Promotional Banner */}
      <section className="relative bg-[#0B0B0C] text-white overflow-hidden py-12 md:py-20 px-4 sm:px-6 lg:px-8 border-b border-slate-800">
        <div className="absolute inset-0 opacity-15 bg-[radial-gradient(#FFBE00_1px,transparent_1px)] [background-size:24px_24px]"></div>
        <div className="max-w-7xl mx-auto relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          <div className="lg:col-span-7 space-y-5 text-center lg:text-left">
            <div className="inline-flex items-center space-x-2 bg-[#FFBE00]/15 text-[#FFBE00] border border-[#FFBE00]/30 px-3.5 py-1 rounded-full text-xs font-black tracking-wide uppercase">
              <Sparkles className="w-3.5 h-3.5" aria-hidden="true" />
              <span>TechBazaar Official Store • SHOP • TECH • MORE</span>
            </div>
            <h1 className="text-3xl sm:text-5xl lg:text-6xl font-black tracking-tight leading-tight">
              {activeBanner ? (
                activeBanner.title
              ) : (
                <>Next-Gen Audio &amp; <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#FECE02] via-[#FFBE00] to-amber-400">Pure Acoustic Precision</span></>
              )}
            </h1>
            <p className="text-sm sm:text-base text-slate-300 max-w-xl mx-auto lg:mx-0">
              {activeBanner ? (
                activeBanner.subtitle
              ) : (
                'Discover active noise-cancelling headphones, wireless earbuds, neckbands, Bluetooth speakers, and smart audio accessories from Sony, JBL, boAt, Noise, OnePlus, and Samsung.'
              )}
            </p>
            <div className="flex flex-wrap gap-3 justify-center lg:justify-start pt-2">
              <Link
                to={activeBanner ? activeBanner.button_link : '/products'}
                className="bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] font-black px-7 py-3 rounded-xl shadow-lg shadow-[#FFBE00]/20 transition-all flex items-center gap-2 text-sm uppercase tracking-wide"
              >
                <span>{activeBanner ? activeBanner.button_text : 'Shop Now'}</span>
                <ArrowRight className="w-4 h-4" aria-hidden="true" />
              </Link>
              <Link
                to="/products?bestseller=true"
                className="bg-white/10 hover:bg-white/20 text-white font-bold px-6 py-3 rounded-xl backdrop-blur border border-white/20 transition-all text-sm"
              >
                Top Best Sellers
              </Link>
            </div>

            {banners.length > 1 && (
              <div className="flex items-center space-x-2 pt-3 justify-center lg:justify-start">
                {banners.map((b, idx) => (
                  <button
                    key={b.id}
                    type="button"
                    aria-label={`Show banner ${idx + 1}`}
                    onClick={() => setActiveBannerIdx(idx)}
                    className={`h-2 rounded-full transition-all ${
                      activeBannerIdx === idx ? 'w-8 bg-[#FFBE00]' : 'w-2 bg-slate-700 hover:bg-slate-500'
                    }`}
                  />
                ))}
              </div>
            )}
          </div>

          <div className="lg:col-span-5 relative flex justify-center">
            <div className="relative w-72 sm:w-88 aspect-square rounded-3xl bg-gradient-to-tr from-[#FFBE00]/20 via-slate-800/80 to-[#0B0B0C] p-5 border border-[#FFBE00]/25 backdrop-blur-md shadow-2xl flex items-center justify-center">
              <img
                src={resolveMediaUrl(activeBanner?.image || activeBanner?.image_url)}
                alt={activeBanner?.title || 'TechBazaar Flagship Showcase'}
                onError={handleImageError}
                fetchPriority="high"
                className="w-full h-full object-contain drop-shadow-2xl hover:scale-105 transition-transform duration-500"
              />
            </div>
          </div>
        </div>
      </section>

      {/* Backend status banner when backend API is not deployed yet */}
      {backendUnavailable && !loading && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div role="status" className="bg-amber-50 border border-amber-300 text-amber-950 rounded-2xl p-4 sm:p-5 flex items-start gap-3 shadow-sm">
            <AlertCircle className="w-5 h-5 text-amber-700 flex-shrink-0 mt-0.5" aria-hidden="true" />
            <div className="text-xs space-y-1">
              <p className="font-black text-sm">Live Backend Connection Pending</p>
              <p className="text-amber-900 leading-relaxed">
                This frontend is configured for <code className="font-mono bg-amber-100 px-1.5 py-0.5 rounded">{API_BASE_URL}</code>. Live product catalog, authentication, cart, and order features will become active once the Django backend is deployed and connected.
              </p>
            </div>
          </div>
        </section>
      )}

      {/* Active Sales & Promotions Strip (from DB) */}
      {activePromos.length > 0 && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="bg-gradient-to-r from-[#0B0B0C] via-slate-900 to-[#0B0B0C] border border-[#FFBE00]/40 rounded-2xl p-5 text-white flex flex-col sm:flex-row items-center justify-between gap-4 shadow-lg">
            <div className="flex items-center gap-3">
              <span className="bg-[#FFBE00] text-[#0B0B0C] text-xs font-black px-3 py-1 rounded-full uppercase">
                {activePromos[0].sale_type?.replace('_', ' ')}
              </span>
              <div>
                <h2 className="text-base font-black">{activePromos[0].name} — Up to {activePromos[0].discount_percentage}% OFF</h2>
                <p className="text-xs text-slate-300">{activePromos[0].description || 'Limited-time promotional pricing active across eligible electronics.'}</p>
              </div>
            </div>
            <Link to="/products?discounted_only=true&sort=discount" className="px-5 py-2.5 bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] font-black rounded-xl text-xs uppercase flex-shrink-0">
              Shop Sale
            </Link>
          </div>
        </section>
      )}

      {/* 2. Shop by Category */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-xl sm:text-2xl font-black text-slate-900">Shop by Category</h2>
            <p className="text-xs text-slate-500">Wireless earbuds, Bluetooth earphones, neckbands, speakers, headphones &amp; accessories</p>
          </div>
          <Link to="/categories" className="text-xs font-bold text-[#B48200] hover:text-amber-800 flex items-center gap-1">
            <span>All Categories</span>
            <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
          </Link>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
          {categories.filter((c) => !c.parent).map((cat) => (
            <Link
              key={cat.id}
              to={`/products?category=${cat.slug}`}
              className="group bg-white p-5 rounded-2xl border border-slate-200 hover:border-[#FFBE00] hover:shadow-lg transition-all duration-300 text-center flex flex-col items-center"
            >
              <div className="w-16 h-16 rounded-2xl bg-slate-50 group-hover:bg-[#FFFBEB] transition-colors flex items-center justify-center mb-3 overflow-hidden">
                {cat.effective_image || cat.image ? (
                  <img src={resolveMediaUrl(cat.effective_image || cat.image)} alt="" loading="lazy" className="w-12 h-12 object-contain" />
                ) : (
                  getCategoryIcon(cat.slug)
                )}
              </div>
              <h3 className="font-bold text-slate-900 text-sm group-hover:text-[#B48200] transition-colors">
                {cat.name}
              </h3>
              <p className="text-[11px] text-slate-600 mt-1 line-clamp-1">
                {cat.product_count ? `${cat.product_count} products` : cat.description || 'Explore collection'}
              </p>
            </Link>
          ))}
        </div>
      </section>

      {/* 3. Shop by Brand */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="bg-slate-100 rounded-2xl p-6 sm:p-8 border border-slate-200">
          <div className="text-center max-w-xl mx-auto mb-6">
            <h2 className="text-lg sm:text-xl font-black text-slate-900">Official Brand Stores</h2>
            <p className="text-xs text-slate-600">Authorized warranty and genuine merchandise from leading electronics manufacturers</p>
          </div>

          <div className="grid grid-cols-3 sm:grid-cols-4 md:grid-cols-7 gap-3">
            {brands.map((b) => (
              <Link
                key={b.id}
                to={`/products?brand=${b.slug}`}
                className="bg-white rounded-xl p-4 text-center font-extrabold text-sm text-slate-800 border border-slate-200 hover:border-[#FFBE00] hover:text-[#B48200] hover:shadow-md transition-all flex flex-col items-center justify-center aspect-video"
              >
                <span className="text-base sm:text-lg">{b.name}</span>
                <span className="text-[10px] font-medium text-slate-600 mt-0.5">Explore</span>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* 4. Featured Products */}
      {featured.length > 0 && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center space-x-2">
              <div className="p-2 bg-[#FFFBEB] text-[#B48200] border border-[#FFBE00]/30 rounded-xl">
                <Sparkles className="w-5 h-5" aria-hidden="true" />
              </div>
              <div>
                <h2 className="text-xl sm:text-2xl font-black text-slate-900">Featured Products</h2>
                <p className="text-xs text-slate-500">Handpicked flagship electronics with standout performance</p>
              </div>
            </div>
            <Link to="/products?featured=true" className="text-xs font-bold text-[#B48200] hover:text-amber-800">
              View All →
            </Link>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {featured.map((prod) => (
              <ProductCard key={prod.id} product={prod} />
            ))}
          </div>
        </section>
      )}

      {/* 5. Best Sellers */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-2">
            <div className="p-2 bg-[#FFFBEB] text-[#B48200] border border-[#FFBE00]/30 rounded-xl">
              <Award className="w-5 h-5" aria-hidden="true" />
            </div>
            <div>
              <h2 className="text-xl sm:text-2xl font-black text-slate-900">Best Sellers</h2>
              <p className="text-xs text-slate-500">Most popular choices selected by TechBazaar shoppers</p>
            </div>
          </div>
          <Link to="/products?bestseller=true" className="text-xs font-bold text-[#B48200] hover:text-amber-800">
            View All →
          </Link>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="h-80 bg-white rounded-2xl border border-slate-200 animate-pulse" />
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
            {bestsellers.map((prod) => (
              <ProductCard key={prod.id} product={prod} />
            ))}
          </div>
        )}
      </section>

      {/* 6. Special Offers & Discounted Products */}
      {(specialOffers.length > 0 || discounted.length > 0) && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-10">
          {specialOffers.length > 0 && (
            <div>
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center space-x-2">
                  <div className="p-2 bg-rose-50 text-rose-600 border border-rose-200 rounded-xl">
                    <Tag className="w-5 h-5" aria-hidden="true" />
                  </div>
                  <div>
                    <h2 className="text-xl sm:text-2xl font-black text-slate-900">Special Offers</h2>
                    <p className="text-xs text-slate-500">Curated deals on bestselling wireless audio &amp; accessories</p>
                  </div>
                </div>
                <Link to="/products?special_offer=true" className="text-xs font-bold text-[#B48200] hover:text-amber-800">
                  View All →
                </Link>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
                {specialOffers.map((prod) => (
                  <ProductCard key={prod.id} product={prod} />
                ))}
              </div>
            </div>
          )}

          {discounted.length > 0 && (
            <div>
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center space-x-2">
                  <div className="p-2 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded-xl">
                    <Percent className="w-5 h-5" aria-hidden="true" />
                  </div>
                  <div>
                    <h2 className="text-xl sm:text-2xl font-black text-slate-900">Top Discounted Deals</h2>
                    <p className="text-xs text-slate-500">Biggest price drops across top electronics brands</p>
                  </div>
                </div>
                <Link to="/products?discounted_only=true&sort=discount" className="text-xs font-bold text-[#B48200] hover:text-amber-800">
                  View All →
                </Link>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
                {discounted.map((prod) => (
                  <ProductCard key={prod.id} product={prod} />
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      {/* 7. Trending Products */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-2">
            <div className="p-2 bg-[#FFFBEB] text-[#B48200] border border-[#FFBE00]/30 rounded-xl">
              <TrendingUp className="w-5 h-5" aria-hidden="true" />
            </div>
            <div>
              <h2 className="text-xl sm:text-2xl font-black text-slate-900">Trending Now</h2>
              <p className="text-xs text-slate-500">The most searched audio gear this week</p>
            </div>
          </div>
          <Link to="/products?trending=true" className="text-xs font-bold text-[#B48200] hover:text-amber-800">
            View All →
          </Link>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {trending.map((prod) => (
            <ProductCard key={prod.id} product={prod} />
          ))}
        </div>
      </section>

      {/* 8. New Arrivals */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-2">
            <div className="p-2 bg-[#FFFBEB] text-[#B48200] border border-[#FFBE00]/30 rounded-xl">
              <Zap className="w-5 h-5" aria-hidden="true" />
            </div>
            <div>
              <h2 className="text-xl sm:text-2xl font-black text-slate-900">New Arrivals</h2>
              <p className="text-xs text-slate-500">Fresh releases featuring Bluetooth 5.4 &amp; Active Noise Cancellation</p>
            </div>
          </div>
          <Link to="/products?new_arrival=true" className="text-xs font-bold text-[#B48200] hover:text-amber-800">
            View All →
          </Link>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {newArrivals.map((prod) => (
            <ProductCard key={prod.id} product={prod} />
          ))}
        </div>
      </section>

      {/* 9. Recommended for You */}
      {recommended.length > 0 && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h2 className="text-xl sm:text-2xl font-black text-slate-900">Recommended Products</h2>
              <p className="text-xs text-slate-500">Top-rated picks chosen by customer satisfaction</p>
            </div>
            <Link to="/products?sort=rating" className="text-xs font-bold text-[#B48200] hover:text-amber-800">
              View All →
            </Link>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {recommended.map((prod) => (
              <ProductCard key={`rec-${prod.id}`} product={prod} />
            ))}
          </div>
        </section>
      )}

      {/* 10. Recently Viewed Products (Persistent from PostgreSQL) */}
      {visibleRecentlyViewed.length > 0 && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center space-x-2">
              <div className="p-2 bg-slate-100 text-slate-700 rounded-xl">
                <Clock className="w-5 h-5" aria-hidden="true" />
              </div>
              <div>
                <h2 className="text-xl sm:text-2xl font-black text-slate-900">Recently Viewed</h2>
                <p className="text-xs text-slate-500">Pick up right where you left off</p>
              </div>
            </div>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {visibleRecentlyViewed.map((prod) => (
              <ProductCard key={`rv-${prod.id}`} product={prod} />
            ))}
          </div>
        </section>
      )}

      {/* 11. Verified Customer Reviews from PostgreSQL */}
      {publicReviews.length > 0 && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-xl mx-auto mb-8">
            <h2 className="text-xl sm:text-2xl font-black text-slate-900">Verified Customer Reviews</h2>
            <p className="text-xs text-slate-500">Real product reviews submitted by TechBazaar customers</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {publicReviews.slice(0, 3).map((rev) => (
              <div key={rev.id} className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm relative">
                <Quote className="w-8 h-8 text-amber-100 absolute top-4 right-4" aria-hidden="true" />
                <div className="flex items-center space-x-1 text-amber-400 mb-2">
                  {[...Array(rev.rating || 5)].map((_, i) => (
                    <Star key={i} className="w-4 h-4 fill-current" />
                  ))}
                </div>
                {rev.title && <p className="text-xs font-bold text-slate-900 mb-1">{rev.title}</p>}
                <p className="text-xs text-slate-700 leading-relaxed mb-4 line-clamp-3">
                  &ldquo;{rev.comment}&rdquo;
                </p>
                <div className="flex items-center space-x-3 pt-2 border-t border-slate-100">
                  <div className="w-8 h-8 rounded-full bg-slate-900 text-[#FFBE00] font-black text-xs flex items-center justify-center">
                    {(rev.user_username || 'C')[0].toUpperCase()}
                  </div>
                  <div className="min-w-0">
                    <p className="text-xs font-bold text-slate-900 truncate">{rev.user_username || 'Customer'}</p>
                    <p className="text-[10px] text-slate-500 truncate">On {rev.product_name}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
};

export default HomePage;
