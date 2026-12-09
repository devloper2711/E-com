import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, AlertCircle } from 'lucide-react';
import api, { resolveMediaUrl, handleImageError, toArray } from '../api/axios';

const BrandsPage = () => {
  const [brands, setBrands] = useState([]);
  const [loading, setLoading] = useState(true);
  const [fetchError, setFetchError] = useState('');

  useEffect(() => {
    const fetchBrands = async () => {
      try {
        setFetchError('');
        const res = await api.get('brands/');
        setBrands(toArray(res.data));
      } catch {
        setBrands([]);
        setFetchError('Unable to load brands because the backend API is not connected yet.');
      } finally {
        setLoading(false);
      }
    };
    fetchBrands();
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-10">
      <div className="text-center max-w-2xl mx-auto space-y-3">
        <span className="text-[11px] font-black uppercase tracking-wider text-black bg-[#FFBE00] px-3 py-1 rounded-full">
          Official Brand Partners
        </span>
        <h1 className="text-3xl font-black text-slate-900 tracking-tight">Shop by Brand</h1>
        <p className="text-xs sm:text-sm text-slate-500">
          Browse genuine electronic and audio products from leading global audio engineers and smart tech makers.
        </p>
      </div>

      {fetchError && (
        <div role="alert" className="p-4 bg-amber-50 border border-amber-300 text-amber-900 rounded-2xl text-xs font-semibold flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-amber-700 flex-shrink-0" aria-hidden="true" />
          <span>{fetchError}</span>
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-6">
          {[...Array(8)].map((_, i) => (
            <div key={i} className="h-40 bg-slate-200 animate-pulse rounded-2xl" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-6">
          {brands.map((b) => (
            <Link
              key={b.id}
              to={`/products?brand=${b.slug}`}
              className="bg-white rounded-2xl border border-slate-200 p-6 flex flex-col items-center justify-between text-center hover:border-[#FFBE00] hover:shadow-lg transition-all group"
            >
              <div className="h-20 flex items-center justify-center w-full mb-3">
                {b.effective_logo || b.logo ? (
                  <img src={resolveMediaUrl(b.effective_logo || b.logo)} alt={b.name} onError={handleImageError} className="max-h-14 max-w-[120px] object-contain group-hover:scale-105 transition-transform" />
                ) : (
                  <div className="w-14 h-14 rounded-2xl bg-slate-100 flex items-center justify-center font-black text-xl text-slate-700">
                    {b.name.substring(0, 2).toUpperCase()}
                  </div>
                )}
              </div>
              <h3 className="font-black text-slate-900 text-sm mb-1">{b.name}</h3>
              <p className="text-[11px] text-slate-400 line-clamp-1 mb-4">{b.description || `Official ${b.name} Storefront`}</p>
              <span className="inline-flex items-center gap-1 text-xs font-bold text-[#B48200] group-hover:text-black">
                View Collection <ArrowRight className="w-3.5 h-3.5" />
              </span>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
};

export default BrandsPage;
