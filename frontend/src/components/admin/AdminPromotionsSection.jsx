import React, { useState, useEffect } from 'react';
import { Plus, Edit2, Trash2, Sparkles, X } from 'lucide-react';
import api from '../../api/axios';

const AdminPromotionsSection = ({ products, categories, brands }) => {
  const [promotions, setPromotions] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [editingPromo, setEditingPromo] = useState(null);
  const [form, setForm] = useState({
    name: '',
    description: '',
    sale_type: 'festival',
    discount_percentage: 20,
    start_date: '',
    end_date: '',
    is_active: true,
    priority: 1,
    allow_coupon_stack: false,
    applicable_products: [],
    applicable_categories: [],
    applicable_brands: [],
  });

  const fetchPromotions = async () => {
    try {
      const res = await api.get('coupons/promotions/admin/');
      setPromotions(res.data.results || res.data || []);
    } catch (err) {
      console.error('Failed to load promotions', err);
    }
  };

  useEffect(() => {
    fetchPromotions();
  }, []);

  const openCreate = () => {
    setEditingPromo(null);
    setForm({
      name: '',
      description: '',
      sale_type: 'festival',
      discount_percentage: 20,
      start_date: '',
      end_date: '',
      is_active: true,
      priority: 1,
      allow_coupon_stack: false,
      applicable_products: [],
      applicable_categories: [],
      applicable_brands: [],
    });
    setShowModal(true);
  };

  const openEdit = (p) => {
    setEditingPromo(p);
    setForm({
      name: p.name,
      description: p.description || '',
      sale_type: p.sale_type,
      discount_percentage: p.discount_percentage,
      start_date: p.start_date ? p.start_date.slice(0, 16) : '',
      end_date: p.end_date ? p.end_date.slice(0, 16) : '',
      is_active: p.is_active,
      priority: p.priority || 1,
      allow_coupon_stack: p.allow_coupon_stack || false,
      applicable_products: p.applicable_products || [],
      applicable_categories: p.applicable_categories || [],
      applicable_brands: p.applicable_brands || [],
    });
    setShowModal(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const payload = {
      ...form,
      discount_percentage: Number(form.discount_percentage),
      start_date: form.start_date ? new Date(form.start_date).toISOString() : null,
      end_date: form.end_date ? new Date(form.end_date).toISOString() : null,
    };
    try {
      if (editingPromo) {
        await api.put(`coupons/promotions/admin/${editingPromo.id}/`, payload);
      } else {
        await api.post('coupons/promotions/admin/', payload);
      }
      setShowModal(false);
      fetchPromotions();
    } catch (err) {
      alert('Failed to save promotion: ' + JSON.stringify(err.response?.data || err.message));
    }
  };

  const handleToggleActive = async (p) => {
    try {
      await api.patch(`coupons/promotions/admin/${p.id}/`, { is_active: !p.is_active });
      fetchPromotions();
    } catch {
      alert('Failed to update status');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this sale/promotion?')) return;
    try {
      await api.delete(`coupons/promotions/admin/${id}/`);
      fetchPromotions();
    } catch {
      alert('Failed to delete promotion');
    }
  };

  const toggleMulti = (field, id) => {
    const arr = form[field] || [];
    setForm({
      ...form,
      [field]: arr.includes(id) ? arr.filter((x) => x !== id) : [...arr, id],
    });
  };

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-5">
      <div className="flex flex-wrap justify-between items-center gap-3 pb-3 border-b border-slate-100">
        <div>
          <h2 className="text-sm font-black text-slate-900 flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-[#B48200]" /> Sales &amp; Promotional Offers
          </h2>
          <p className="text-xs text-slate-500">Schedule Festival Sales, Flash Sales, and Category/Brand/Product-specific discounts (non-stacking priority applied automatically)</p>
        </div>
        <button type="button" onClick={openCreate} className="px-4 py-2 bg-[#FFBE00] hover:bg-[#E5A800] text-black font-black rounded-xl text-xs flex items-center gap-1.5">
          <Plus className="w-4 h-4" /> Create Sale / Offer
        </button>
      </div>

      {promotions.length === 0 ? (
        <p className="text-xs text-slate-500 text-center py-8">No sales or promotions configured yet. Create a Festival Sale or Flash Sale to get started.</p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {promotions.map((p) => (
            <div key={p.id} className="p-4 rounded-2xl border border-slate-200 bg-slate-50 space-y-2.5">
              <div className="flex justify-between items-start gap-2">
                <div>
                  <span className="text-[10px] font-black uppercase px-2 py-0.5 rounded bg-amber-100 text-amber-900">
                    {p.sale_type?.replace('_', ' ')}
                  </span>
                  <h3 className="text-sm font-black text-slate-900 mt-1">{p.name}</h3>
                </div>
                <span className="text-lg font-black text-emerald-700">{p.discount_percentage}% OFF</span>
              </div>
              {p.description && <p className="text-xs text-slate-600">{p.description}</p>}
              <div className="text-[11px] text-slate-500 space-y-0.5">
                <p>Schedule: {p.start_date ? new Date(p.start_date).toLocaleString() : 'Immediate'} → {p.end_date ? new Date(p.end_date).toLocaleString() : 'No Expiry'}</p>
                <p>
                  Scope:{' '}
                  {p.product_names?.length || p.category_names?.length || p.brand_names?.length
                    ? [
                        p.product_names?.length ? `${p.product_names.length} products` : null,
                        p.category_names?.length ? `Categories: ${p.category_names.join(', ')}` : null,
                        p.brand_names?.length ? `Brands: ${p.brand_names.join(', ')}` : null,
                      ].filter(Boolean).join(' • ')
                    : 'All Store Products'}
                </p>
                <p>Coupon Stacking: {p.allow_coupon_stack ? 'Allowed' : 'Disabled (Best Discount Priority)'}</p>
              </div>
              <div className="flex items-center justify-between pt-2 border-t border-slate-200">
                <button
                  type="button"
                  onClick={() => handleToggleActive(p)}
                  className={`px-2.5 py-1 rounded-lg text-[11px] font-bold ${
                    p.is_live ? 'bg-emerald-100 text-emerald-800' : p.is_active ? 'bg-blue-100 text-blue-800' : 'bg-slate-200 text-slate-700'
                  }`}
                >
                  {p.is_live ? 'Live Now (Click to Pause)' : p.is_active ? 'Scheduled / Active' : 'Inactive (Click to Activate)'}
                </button>
                <div className="flex gap-1">
                  <button type="button" onClick={() => openEdit(p)} className="p-1.5 hover:bg-white rounded-lg text-blue-600"><Edit2 className="w-3.5 h-3.5" /></button>
                  <button type="button" onClick={() => handleDelete(p.id)} className="p-1.5 hover:bg-white rounded-lg text-rose-600"><Trash2 className="w-3.5 h-3.5" /></button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {showModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-2xl w-full p-6 space-y-4 max-h-[92vh] overflow-y-auto shadow-2xl">
            <div className="flex justify-between items-center pb-2 border-b border-slate-200">
              <h3 className="text-base font-black text-slate-900">{editingPromo ? 'Edit Sale / Offer' : 'Create Sale / Promotional Offer'}</h3>
              <button type="button" onClick={() => setShowModal(false)}><X className="w-5 h-5 text-slate-400" /></button>
            </div>
            <form onSubmit={handleSubmit} className="space-y-3 text-xs">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold mb-1">Sale Name</label>
                  <input type="text" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="e.g. Festival Audio Sale" className="w-full p-2.5 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">Sale Type</label>
                  <select value={form.sale_type} onChange={(e) => setForm({ ...form, sale_type: e.target.value })} className="w-full p-2.5 border rounded-xl bg-white">
                    <option value="festival">Festival Offer</option>
                    <option value="flash">Flash Sale</option>
                    <option value="limited_time">Limited-Time Offer</option>
                    <option value="seasonal">Seasonal Sale</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div>
                  <label className="block font-semibold mb-1">Discount Percentage (%)</label>
                  <input type="number" min="1" max="90" step="0.5" required value={form.discount_percentage} onChange={(e) => setForm({ ...form, discount_percentage: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">Start Date &amp; Time</label>
                  <input type="datetime-local" value={form.start_date} onChange={(e) => setForm({ ...form, start_date: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                </div>
                <div>
                  <label className="block font-semibold mb-1">End Date &amp; Time</label>
                  <input type="datetime-local" value={form.end_date} onChange={(e) => setForm({ ...form, end_date: e.target.value })} className="w-full p-2.5 border rounded-xl" />
                </div>
              </div>

              <div>
                <label className="block font-semibold mb-1">Description</label>
                <textarea rows="2" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="w-full p-2.5 border rounded-xl" />
              </div>

              <div>
                <label className="block font-semibold mb-1">Applicable Categories (leave empty for all)</label>
                <div className="flex flex-wrap gap-1.5 max-h-24 overflow-y-auto p-2 border rounded-xl bg-slate-50">
                  {categories.map((c) => (
                    <button key={c.id} type="button" onClick={() => toggleMulti('applicable_categories', c.id)} className={`px-2 py-1 rounded-lg font-bold ${form.applicable_categories.includes(c.id) ? 'bg-[#FFBE00] text-black' : 'bg-white border text-slate-600'}`}>
                      {c.name}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="block font-semibold mb-1">Applicable Brands (leave empty for all)</label>
                <div className="flex flex-wrap gap-1.5 max-h-24 overflow-y-auto p-2 border rounded-xl bg-slate-50">
                  {brands.map((b) => (
                    <button key={b.id} type="button" onClick={() => toggleMulti('applicable_brands', b.id)} className={`px-2 py-1 rounded-lg font-bold ${form.applicable_brands.includes(b.id) ? 'bg-[#FFBE00] text-black' : 'bg-white border text-slate-600'}`}>
                      {b.name}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="block font-semibold mb-1">Specific Products (optional)</label>
                <div className="flex flex-wrap gap-1.5 max-h-28 overflow-y-auto p-2 border rounded-xl bg-slate-50">
                  {products.slice(0, 40).map((prod) => (
                    <button key={prod.id} type="button" onClick={() => toggleMulti('applicable_products', prod.id)} className={`px-2 py-1 rounded-lg font-bold ${form.applicable_products.includes(prod.id) ? 'bg-slate-900 text-[#FFBE00]' : 'bg-white border text-slate-600'}`}>
                      {prod.name}
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex flex-wrap gap-4 pt-1">
                <label className="flex items-center gap-2 font-semibold cursor-pointer">
                  <input type="checkbox" checked={form.is_active} onChange={(e) => setForm({ ...form, is_active: e.target.checked })} />
                  <span>Sale Active</span>
                </label>
                <label className="flex items-center gap-2 font-semibold cursor-pointer">
                  <input type="checkbox" checked={form.allow_coupon_stack} onChange={(e) => setForm({ ...form, allow_coupon_stack: e.target.checked })} />
                  <span>Allow Coupon Stacking</span>
                </label>
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t">
                <button type="button" onClick={() => setShowModal(false)} className="px-4 py-2 bg-slate-100 rounded-xl font-bold">Cancel</button>
                <button type="submit" className="px-5 py-2 bg-[#FFBE00] text-black font-black rounded-xl">Save Sale</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminPromotionsSection;
