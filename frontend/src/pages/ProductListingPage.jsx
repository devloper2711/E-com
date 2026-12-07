import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  Filter,
  SlidersHorizontal,
  X,
  Star,
  PackageOpen,
  LayoutGrid,
  List
} from 'lucide-react';
import api, { toArray } from '../api/axios';
import ProductCard from '../components/ProductCard';

const ProductListingPage = () => {
  const [searchParams, setSearchParams] = useSearchParams();

  const [products, setProducts] = useState([]);
  const [totalCount, setTotalCount] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const currentPage = Math.max(1, Number(searchParams.get('page') || 1));
  const [categories, setCategories] = useState([]);
  const [brands, setBrands] = useState([]);
  const [loading, setLoading] = useState(true);
  const [fetchError, setFetchError] = useState('');
  const [mobileFilterOpen, setMobileFilterOpen] = useState(false);
  const [viewMode, setViewMode] = useState('grid');

  const searchQuery = searchParams.get('q') || '';
  const selectedBrand = searchParams.get('brand') || '';
  const selectedCategory = searchParams.get('category') || '';
  const selectedRating = searchParams.get('rating') || '';
  const selectedDiscount = searchParams.get('discount') || '';
  const inStockOnly = searchParams.get('in_stock') === 'true';
  const featuredOnly = searchParams.get('featured') === 'true';
  const bestsellerOnly = searchParams.get('bestseller') === 'true';
  const trendingOnly = searchParams.get('trending') === 'true';
  const newArrivalOnly = searchParams.get('new_arrival') === 'true';
  const specialOfferOnly = searchParams.get('special_offer') === 'true';
  const discountedOnly = searchParams.get('discounted_only') === 'true';
  const sortParam = searchParams.get('sort') || 'newest';
  const minPriceParam = searchParams.get('min_price') || '';
  const maxPriceParam = searchParams.get('max_price') || '';

  const [localMinPrice, setLocalMinPrice] = useState(minPriceParam);
  const [localMaxPrice, setLocalMaxPrice] = useState(maxPriceParam);

  useEffect(() => {
    setLocalMinPrice(minPriceParam);
    setLocalMaxPrice(maxPriceParam);
  }, [minPriceParam, maxPriceParam]);

  useEffect(() => {
    const loadMeta = async () => {
      try {
        const [cRes, bRes] = await Promise.all([api.get('categories/'), api.get('brands/')]);
        setCategories(toArray(cRes.data));
        setBrands(toArray(bRes.data));
      } catch {
        setCategories([]);
        setBrands([]);
      }
    };
    loadMeta();
  }, []);

  useEffect(() => {
    const fetchFilteredProducts = async () => {
      setLoading(true);
      setFetchError('');
      try {
        const params = new URLSearchParams(searchParams);
        if (!params.get('page')) {
          params.set('page', currentPage.toString());
        }
        const res = await api.get(`products/?${params.toString()}`);
        const list = toArray(res.data);
        if (Array.isArray(res.data?.results)) {
          setProducts(list);
          setTotalCount(res.data.count ?? list.length);
          setTotalPages(Math.max(1, Math.ceil((res.data.count ?? list.length) / 12)));
        } else {
          setProducts(list);
          setTotalCount(list.length);
          setTotalPages(1);
        }
      } catch {
        setProducts([]);
        setTotalCount(0);
        setTotalPages(1);
        setFetchError('Unable to load products right now. Make sure the backend API is running and configured.');
      } finally {
        setLoading(false);
      }
    };

    fetchFilteredProducts();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, [searchParams, currentPage]);

  const setPage = (pageNum) => {
    const newParams = new URLSearchParams(searchParams);
    if (pageNum <= 1) {
      newParams.delete('page');
    } else {
      newParams.set('page', String(pageNum));
    }
    setSearchParams(newParams);
  };

  const updateFilter = (key, value) => {
    const newParams = new URLSearchParams(searchParams);
    if (value === null || value === '' || value === false) {
      newParams.delete(key);
    } else {
      newParams.set(key, value);
    }
    newParams.delete('page');
    setSearchParams(newParams);
  };

  const handlePriceApply = (e) => {
    e.preventDefault();
    const newParams = new URLSearchParams(searchParams);
    if (localMinPrice) newParams.set('min_price', localMinPrice);
    else newParams.delete('min_price');

    if (localMaxPrice) newParams.set('max_price', localMaxPrice);
    else newParams.delete('max_price');

    newParams.delete('page');
    setSearchParams(newParams);
  };

  const clearAllFilters = () => {
    setLocalMinPrice('');
    setLocalMaxPrice('');
    setSearchParams(new URLSearchParams());
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-black text-slate-900">
            {searchQuery ? `Search results for "${searchQuery}"` : 'Electronics & Audio Catalog'}
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Showing {products.length} of {totalCount} genuine products with official brand warranty
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <button
            type="button"
            onClick={() => setMobileFilterOpen(!mobileFilterOpen)}
            className="lg:hidden flex items-center space-x-1.5 px-3 py-2 bg-white border border-slate-300 rounded-xl text-xs font-bold text-slate-700 shadow-sm"
          >
            <Filter className="w-4 h-4" />
            <span>Filters</span>
          </button>

          {/* Grid / List View Toggle */}
          <div className="flex items-center border border-slate-300 rounded-xl overflow-hidden bg-white">
            <button
              type="button"
              onClick={() => setViewMode('grid')}
              aria-label="Grid view"
              aria-pressed={viewMode === 'grid'}
              className={`p-2 ${viewMode === 'grid' ? 'bg-[#FFBE00] text-[#0B0B0C]' : 'text-slate-600 hover:bg-slate-50'}`}
            >
              <LayoutGrid className="w-4 h-4" />
            </button>
            <button
              type="button"
              onClick={() => setViewMode('list')}
              aria-label="List view"
              aria-pressed={viewMode === 'list'}
              className={`p-2 ${viewMode === 'list' ? 'bg-[#FFBE00] text-[#0B0B0C]' : 'text-slate-600 hover:bg-slate-50'}`}
            >
              <List className="w-4 h-4" />
            </button>
          </div>

          {/* Sort Dropdown */}
          <div className="flex items-center space-x-2 text-xs">
            <label htmlFor="sort-select" className="font-semibold text-slate-500 hidden sm:inline">Sort by:</label>
            <select
              id="sort-select"
              value={sortParam}
              onChange={(e) => updateFilter('sort', e.target.value)}
              className="bg-white border border-slate-300 text-slate-800 text-xs font-semibold py-2 px-3 rounded-xl shadow-sm outline-none focus:border-[#FFBE00] cursor-pointer"
            >
              <option value="newest">Newest First</option>
              <option value="popularity">Popularity</option>
              <option value="best_selling">Best Selling</option>
              <option value="price_low">Price: Low to High</option>
              <option value="price_high">Price: High to Low</option>
              <option value="rating">Highest Rated</option>
              <option value="discount">Biggest Discount</option>
            </select>
          </div>
        </div>
      </div>

      {/* Active Filter Chips */}
      {(selectedCategory || selectedBrand || selectedRating || selectedDiscount || inStockOnly || featuredOnly || bestsellerOnly || trendingOnly || newArrivalOnly || specialOfferOnly || discountedOnly || minPriceParam || maxPriceParam || searchQuery) && (
        <div className="flex flex-wrap items-center gap-2 pt-4 pb-2">
          <span className="text-xs font-bold text-slate-500 mr-1">Active Filters:</span>
          {searchQuery && (
            <span className="bg-[#FFFBEB] text-[#B48200] text-xs px-2.5 py-1 rounded-lg border border-[#FFBE00]/40 flex items-center gap-1 font-semibold">
              Query: {searchQuery}
              <button type="button" onClick={() => updateFilter('q', '')} aria-label="Remove search filter"><X className="w-3 h-3" /></button>
            </span>
          )}
          {selectedCategory && (
            <span className="bg-[#FFFBEB] text-[#B48200] text-xs px-2.5 py-1 rounded-lg border border-[#FFBE00]/40 flex items-center gap-1 font-semibold">
              Category: {selectedCategory}
              <button type="button" onClick={() => updateFilter('category', '')} aria-label="Remove category filter"><X className="w-3 h-3" /></button>
            </span>
          )}
          {selectedBrand && (
            <span className="bg-[#FFFBEB] text-[#B48200] text-xs px-2.5 py-1 rounded-lg border border-[#FFBE00]/40 flex items-center gap-1 font-semibold">
              Brand: {selectedBrand}
              <button type="button" onClick={() => updateFilter('brand', '')} aria-label="Remove brand filter"><X className="w-3 h-3" /></button>
            </span>
          )}
          {selectedDiscount && (
            <span className="bg-[#FFFBEB] text-[#B48200] text-xs px-2.5 py-1 rounded-lg border border-[#FFBE00]/40 flex items-center gap-1 font-semibold">
              {selectedDiscount}%+ Off
              <button type="button" onClick={() => updateFilter('discount', '')} aria-label="Remove discount filter"><X className="w-3 h-3" /></button>
            </span>
          )}
          {selectedRating && (
            <span className="bg-[#FFFBEB] text-[#B48200] text-xs px-2.5 py-1 rounded-lg border border-[#FFBE00]/40 flex items-center gap-1 font-semibold">
              {selectedRating}★ &amp; above
              <button type="button" onClick={() => updateFilter('rating', '')} aria-label="Remove rating filter"><X className="w-3 h-3" /></button>
            </span>
          )}
          {bestsellerOnly && (
            <span className="bg-slate-900 text-[#FFBE00] text-xs px-2.5 py-1 rounded-lg flex items-center gap-1 font-semibold">
              Best Sellers
              <button type="button" onClick={() => updateFilter('bestseller', '')}><X className="w-3 h-3" /></button>
            </span>
          )}
          {featuredOnly && (
            <span className="bg-[#FFFBEB] text-[#B48200] text-xs px-2.5 py-1 rounded-lg border border-[#FFBE00]/40 flex items-center gap-1 font-semibold">
              Featured
              <button type="button" onClick={() => updateFilter('featured', '')}><X className="w-3 h-3" /></button>
            </span>
          )}
          {trendingOnly && (
            <span className="bg-purple-50 text-purple-800 text-xs px-2.5 py-1 rounded-lg border border-purple-200 flex items-center gap-1 font-semibold">
              Trending
              <button type="button" onClick={() => updateFilter('trending', '')}><X className="w-3 h-3" /></button>
            </span>
          )}
          {specialOfferOnly && (
            <span className="bg-rose-50 text-rose-800 text-xs px-2.5 py-1 rounded-lg border border-rose-200 flex items-center gap-1 font-semibold">
              Special Offers
              <button type="button" onClick={() => updateFilter('special_offer', '')}><X className="w-3 h-3" /></button>
            </span>
          )}
          {discountedOnly && (
            <span className="bg-amber-50 text-amber-800 text-xs px-2.5 py-1 rounded-lg border border-amber-200 flex items-center gap-1 font-semibold">
              On Sale
              <button type="button" onClick={() => updateFilter('discounted_only', '')}><X className="w-3 h-3" /></button>
            </span>
          )}
          {newArrivalOnly && (
            <span className="bg-blue-50 text-blue-800 text-xs px-2.5 py-1 rounded-lg border border-blue-200 flex items-center gap-1 font-semibold">
              New Arrivals
              <button type="button" onClick={() => updateFilter('new_arrival', '')}><X className="w-3 h-3" /></button>
            </span>
          )}
          {inStockOnly && (
            <span className="bg-emerald-50 text-emerald-800 text-xs px-2.5 py-1 rounded-lg border border-emerald-300 flex items-center gap-1 font-semibold">
              In Stock Only
              <button type="button" onClick={() => updateFilter('in_stock', '')}><X className="w-3 h-3" /></button>
            </span>
          )}
          <button type="button" onClick={clearAllFilters} className="text-xs text-rose-600 hover:text-rose-700 font-bold ml-2 underline">
            Clear All
          </button>
        </div>
      )}

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8 mt-6">
        <aside className={`lg:block ${mobileFilterOpen ? 'block fixed inset-0 z-50 bg-white p-6 overflow-y-auto' : 'hidden'}`}>
          {mobileFilterOpen && (
            <div className="flex items-center justify-between pb-4 mb-4 border-b border-slate-200 lg:hidden">
              <span className="text-base font-bold text-slate-900">Filter Products</span>
              <button type="button" onClick={() => setMobileFilterOpen(false)} className="p-2 text-slate-600" aria-label="Close filters">
                <X className="w-5 h-5" />
              </button>
            </div>
          )}

          <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-6 shadow-sm">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <span className="text-xs font-black uppercase tracking-wider text-slate-900 flex items-center gap-1.5">
                <SlidersHorizontal className="w-4 h-4 text-[#B48200]" /> Filter Options
              </span>
              <button type="button" onClick={clearAllFilters} className="text-[11px] font-bold text-[#B48200] hover:underline">
                Reset
              </button>
            </div>

            {/* Category Filter */}
            <div>
              <h3 className="text-xs font-bold text-slate-900 mb-2.5">Category</h3>
              <div className="space-y-1.5 max-h-48 overflow-y-auto pr-1">
                <label className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                  <input type="radio" name="category" checked={!selectedCategory} onChange={() => updateFilter('category', '')} />
                  <span>All Categories</span>
                </label>
                {categories.map((c) => (
                  <label key={c.id} className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                    <input type="radio" name="category" checked={selectedCategory === c.slug} onChange={() => updateFilter('category', c.slug)} />
                    <span>{c.name}</span>
                  </label>
                ))}
              </div>
            </div>

            {/* Brand Filter */}
            <div className="pt-4 border-t border-slate-100">
              <h3 className="text-xs font-bold text-slate-900 mb-2.5">Brand</h3>
              <div className="space-y-1.5 max-h-48 overflow-y-auto pr-1">
                <label className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                  <input type="radio" name="brand" checked={!selectedBrand} onChange={() => updateFilter('brand', '')} />
                  <span>All Brands</span>
                </label>
                {brands.map((b) => (
                  <label key={b.id} className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                    <input type="radio" name="brand" checked={selectedBrand === b.slug} onChange={() => updateFilter('brand', b.slug)} />
                    <span>{b.name}</span>
                  </label>
                ))}
              </div>
            </div>

            {/* Price Filter */}
            <div className="pt-4 border-t border-slate-100">
              <h3 className="text-xs font-bold text-slate-900 mb-2.5">Price Range (₹)</h3>
              <form onSubmit={handlePriceApply} className="space-y-2">
                <div className="grid grid-cols-2 gap-2">
                  <input
                    type="number"
                    placeholder="Min (₹)"
                    value={localMinPrice}
                    onChange={(e) => setLocalMinPrice(e.target.value)}
                    className="w-full text-xs p-2 border border-slate-200 rounded-lg outline-none focus:border-[#FFBE00]"
                  />
                  <input
                    type="number"
                    placeholder="Max (₹)"
                    value={localMaxPrice}
                    onChange={(e) => setLocalMaxPrice(e.target.value)}
                    className="w-full text-xs p-2 border border-slate-200 rounded-lg outline-none focus:border-[#FFBE00]"
                  />
                </div>
                <button type="submit" className="w-full py-1.5 bg-slate-100 hover:bg-[#FFBE00] hover:text-black rounded-lg text-xs font-bold text-slate-700 transition-colors">
                  Apply Price
                </button>
              </form>
            </div>

            {/* Discount Filter */}
            <div className="pt-4 border-t border-slate-100">
              <h3 className="text-xs font-bold text-slate-900 mb-2.5">Discount</h3>
              <div className="space-y-1.5">
                {[50, 40, 25, 10].map((pct) => (
                  <label key={pct} className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                    <input
                      type="radio"
                      name="discount"
                      checked={selectedDiscount === pct.toString()}
                      onChange={() => updateFilter('discount', selectedDiscount === pct.toString() ? '' : pct.toString())}
                    />
                    <span>{pct}% Off or more</span>
                  </label>
                ))}
              </div>
            </div>

            {/* Rating Filter */}
            <div className="pt-4 border-t border-slate-100">
              <h3 className="text-xs font-bold text-slate-900 mb-2.5">Customer Rating</h3>
              <div className="space-y-1.5">
                {[4, 3, 2].map((stars) => (
                  <button
                    key={stars}
                    type="button"
                    onClick={() => updateFilter('rating', selectedRating === stars.toString() ? '' : stars.toString())}
                    className={`flex items-center space-x-1.5 text-xs py-1 px-2 rounded-lg w-full text-left transition ${
                      selectedRating === stars.toString() ? 'bg-amber-100 text-amber-900 font-bold' : 'text-slate-700 hover:bg-slate-50'
                    }`}
                  >
                    <div className="flex text-amber-400">
                      {[...Array(stars)].map((_, i) => (
                        <Star key={i} className="w-3.5 h-3.5 fill-current" />
                      ))}
                    </div>
                    <span>{stars}★ &amp; above</span>
                  </button>
                ))}
              </div>
            </div>

            {/* Availability & Collections */}
            <div className="pt-4 border-t border-slate-100 space-y-2">
              <h3 className="text-xs font-bold text-slate-900 mb-2">Highlights &amp; Availability</h3>
              <label className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                <input type="checkbox" checked={inStockOnly} onChange={(e) => updateFilter('in_stock', e.target.checked ? 'true' : '')} />
                <span>In Stock Only</span>
              </label>
              <label className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                <input type="checkbox" checked={bestsellerOnly} onChange={(e) => updateFilter('bestseller', e.target.checked ? 'true' : '')} />
                <span>Best Sellers</span>
              </label>
              <label className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                <input type="checkbox" checked={newArrivalOnly} onChange={(e) => updateFilter('new_arrival', e.target.checked ? 'true' : '')} />
                <span>New Arrivals</span>
              </label>
              <label className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                <input type="checkbox" checked={featuredOnly} onChange={(e) => updateFilter('featured', e.target.checked ? 'true' : '')} />
                <span>Featured</span>
              </label>
              <label className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                <input type="checkbox" checked={trendingOnly} onChange={(e) => updateFilter('trending', e.target.checked ? 'true' : '')} />
                <span>Trending</span>
              </label>
              <label className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                <input type="checkbox" checked={specialOfferOnly} onChange={(e) => updateFilter('special_offer', e.target.checked ? 'true' : '')} />
                <span>Special Offers</span>
              </label>
              <label className="flex items-center space-x-2 text-xs text-slate-700 cursor-pointer">
                <input type="checkbox" checked={discountedOnly} onChange={(e) => updateFilter('discounted_only', e.target.checked ? 'true' : '')} />
                <span>On Sale / Discounted</span>
              </label>
            </div>
          </div>
        </aside>

        {/* Product Results */}
        <div className="lg:col-span-3 space-y-6">
          {fetchError && (
            <div role="alert" className="p-4 bg-rose-50 border border-rose-200 text-rose-700 rounded-2xl text-xs font-semibold">
              {fetchError}
            </div>
          )}
          {loading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
              {[...Array(6)].map((_, i) => (
                <div key={i} className="h-80 bg-white rounded-2xl border border-slate-200 animate-pulse" />
              ))}
            </div>
          ) : products.length === 0 ? (
            <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center space-y-3">
              <PackageOpen className="w-12 h-12 text-slate-300 mx-auto" />
              <h3 className="text-base font-bold text-slate-800">No products match your filters</h3>
              <p className="text-xs text-slate-500">Try adjusting your price range, brand, or category filters.</p>
              <button type="button" onClick={clearAllFilters} className="px-5 py-2.5 bg-[#FFBE00] text-black font-black text-xs rounded-xl">
                Reset All Filters
              </button>
            </div>
          ) : (
            <div className={viewMode === 'list' ? 'space-y-4' : 'grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6'}>
              {products.map((prod) => (
                <ProductCard key={prod.id} product={prod} viewMode={viewMode} />
              ))}
            </div>
          )}

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex items-center justify-center space-x-2 pt-4">
              <button
                type="button"
                disabled={currentPage <= 1}
                onClick={() => setPage(Math.max(1, currentPage - 1))}
                className="px-3.5 py-2 rounded-xl border border-slate-300 bg-white text-xs font-bold disabled:opacity-40"
              >
                Previous
              </button>
              <span className="text-xs font-bold text-slate-600 px-3">
                Page {currentPage} of {totalPages}
              </span>
              <button
                type="button"
                disabled={currentPage >= totalPages}
                onClick={() => setPage(Math.min(totalPages, currentPage + 1))}
                className="px-3.5 py-2 rounded-xl border border-slate-300 bg-white text-xs font-bold disabled:opacity-40"
              >
                Next
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ProductListingPage;
