import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Headphones, Radio, Volume2, Cable, ArrowRight, AlertCircle } from 'lucide-react';
import api, { toArray } from '../api/axios';

const CategoriesPage = () => {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [fetchError, setFetchError] = useState('');

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        setFetchError('');
        const res = await api.get('categories/');
        setCategories(toArray(res.data));
      } catch {
        setCategories([]);
        setFetchError('Unable to load categories because the backend API is not connected yet.');
      } finally {
        setLoading(false);
      }
    };
    fetchCategories();
  }, []);

  const getIcon = (slug) => {
    switch (slug) {
      case 'tws-earbuds': return Headphones;
      case 'bluetooth-neckbands': return Radio;
      case 'wireless-headphones': return Headphones;
      case 'bluetooth-speakers': return Volume2;
      default: return Cable;
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-10">
      <div className="text-center max-w-2xl mx-auto space-y-3">
        <span className="text-[11px] font-black uppercase tracking-wider text-black bg-[#FFBE00] px-3 py-1 rounded-full">
          Product Categories
        </span>
        <h1 className="text-3xl font-black text-slate-900 tracking-tight">Explore All Categories</h1>
        <p className="text-xs sm:text-sm text-slate-500">
          Find exactly what fits your audio lifestyle, from daily workout neckbands to audiophile studio headphones.
        </p>
      </div>

      {fetchError && (
        <div role="alert" className="p-4 bg-amber-50 border border-amber-300 text-amber-900 rounded-2xl text-xs font-semibold flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-amber-700 flex-shrink-0" aria-hidden="true" />
          <span>{fetchError}</span>
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="h-48 bg-slate-200 animate-pulse rounded-2xl" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {categories.map((cat) => {
            const Icon = getIcon(cat.slug);
            return (
              <Link
                key={cat.id}
                to={`/products?category=${cat.slug}`}
                className="bg-white rounded-2xl border border-slate-200 p-6 flex flex-col justify-between hover:border-[#FFBE00] hover:shadow-lg transition-all group"
              >
                <div className="flex items-center space-x-4 mb-4">
                  <div className="w-14 h-14 rounded-2xl bg-[#FFBE00]/10 border border-[#FFBE00]/30 text-slate-900 flex items-center justify-center flex-shrink-0 group-hover:bg-[#FFBE00] transition-colors">
                    <Icon className="w-7 h-7 text-[#E5A800] group-hover:text-black transition-colors" />
                  </div>
                  <div>
                    <h3 className="font-black text-slate-900 text-base">{cat.name}</h3>
                    <p className="text-xs text-slate-500 line-clamp-1">{cat.description || 'Premium Electronics'}</p>
                  </div>
                </div>

                {cat.subcategories && cat.subcategories.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 mb-4">
                    {cat.subcategories.slice(0, 3).map((sub) => (
                      <span key={sub.id} className="text-[11px] bg-slate-100 text-slate-600 px-2.5 py-0.5 rounded-md font-semibold">
                        {sub.name}
                      </span>
                    ))}
                  </div>
                )}

                <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-bold text-[#B48200] group-hover:text-black">
                  <span>Browse Category</span>
                  <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
              </Link>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default CategoriesPage;
