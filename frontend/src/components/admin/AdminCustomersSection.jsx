import React, { useState, useEffect, useCallback } from 'react';
import { Search, Eye, X, MapPin, Package, ShieldCheck } from 'lucide-react';
import api from '../../api/axios';

const AdminCustomersSection = ({ isSuperAdmin }) => {
  const [customers, setCustomers] = useState([]);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [selectedProfile, setSelectedProfile] = useState(null);
  const [roleTarget, setRoleTarget] = useState(null);
  const [roleForm, setRoleForm] = useState({ role: 'customer', is_active: true });

  const fetchCustomers = useCallback(async () => {
    try {
      const params = new URLSearchParams();
      if (search) params.set('search', search);
      if (statusFilter) params.set('status', statusFilter);
      const res = await api.get(`accounts/admin/customers/?${params.toString()}`);
      setCustomers(res.data || []);
    } catch (err) {
      console.error('Failed to fetch customers', err);
    }
  }, [search, statusFilter]);

  useEffect(() => {
    fetchCustomers();
  }, [fetchCustomers]);

  const openProfile = async (custId) => {
    try {
      const res = await api.get(`accounts/admin/customers/${custId}/`);
      setSelectedProfile(res.data);
    } catch {
      alert('Failed to load customer details');
    }
  };

  const toggleActive = async (c) => {
    try {
      await api.put(`accounts/admin/customers/${c.id}/`, { is_active: !c.is_active });
      fetchCustomers();
    } catch (err) {
      alert(err.response?.data?.error || 'Super Admin privileges required');
    }
  };

  const handleRoleSave = async (e) => {
    e.preventDefault();
    if (!roleTarget) return;
    try {
      await api.put(`accounts/admin/customers/${roleTarget.id}/`, roleForm);
      setRoleTarget(null);
      fetchCustomers();
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to update role');
    }
  };

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
      <div className="flex flex-wrap justify-between items-center gap-3 pb-3 border-b border-slate-100">
        <div>
          <h2 className="text-sm font-black text-slate-900">Customers &amp; Staff Management ({customers.length})</h2>
          <p className="text-xs text-slate-500">Inspect customer profiles, saved addresses, order history, total spend, and account status</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="relative">
            <input
              type="text"
              placeholder="Search name, email, phone..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="text-xs p-2 pl-8 border border-slate-200 rounded-xl w-56"
            />
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" />
          </div>
          <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} className="text-xs p-2 border border-slate-200 rounded-xl bg-white">
            <option value="">All Status</option>
            <option value="active">Active</option>
            <option value="inactive">Deactivated</option>
          </select>
        </div>
      </div>

      <div tabindex="0" role="region" aria-label="Customers list" className="overflow-x-auto">
        <table className="w-full text-xs text-left">
          <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider">
            <tr>
              <th className="p-3">Customer</th>
              <th className="p-3">Contact</th>
              <th className="p-3">Orders</th>
              <th className="p-3">Total Spent</th>
              <th className="p-3">Role</th>
              <th className="p-3">Status</th>
              <th className="p-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {customers.map((c) => (
              <tr key={c.id} className="hover:bg-slate-50 transition">
                <td className="p-3">
                  <p className="font-bold text-slate-900">{c.first_name} {c.last_name} <span className="font-mono text-slate-400">(@{c.username})</span></p>
                  <p className="text-[10px] text-slate-400">Joined {new Date(c.date_joined).toLocaleDateString()}</p>
                </td>
                <td className="p-3">
                  <p className="text-slate-700">{c.email || '—'}</p>
                  <p className="text-[11px] text-slate-500">{c.phone || 'No phone'}</p>
                </td>
                <td className="p-3 font-bold text-slate-800">{c.orders_count ?? 0}</td>
                <td className="p-3 font-black text-slate-900">₹{Number(c.total_spent || 0).toLocaleString('en-IN')}</td>
                <td className="p-3">
                  <span className="font-bold text-[11px] capitalize text-purple-700 bg-purple-50 px-2 py-0.5 rounded">
                    {c.role || 'customer'}
                  </span>
                </td>
                <td className="p-3">
                  <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${c.is_active ? 'bg-emerald-100 text-emerald-800' : 'bg-rose-100 text-rose-800'}`}>
                    {c.is_active ? 'Active' : 'Inactive'}
                  </span>
                </td>
                <td className="p-3 text-right whitespace-nowrap space-x-1">
                  <button type="button" onClick={() => openProfile(c.id)} className="px-2.5 py-1 bg-slate-100 hover:bg-slate-200 rounded-lg font-bold inline-flex items-center gap-1">
                    <Eye className="w-3.5 h-3.5" /> Profile
                  </button>
                  {isSuperAdmin && (
                    <>
                      <button type="button" onClick={() => toggleActive(c)} className="px-2.5 py-1 bg-amber-50 hover:bg-amber-100 text-amber-900 rounded-lg font-bold">
                        {c.is_active ? 'Deactivate' : 'Activate'}
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setRoleTarget(c);
                          setRoleForm({ role: c.role || 'customer', is_active: c.is_active });
                        }}
                        className="px-2.5 py-1 bg-purple-50 hover:bg-purple-100 text-purple-700 rounded-lg font-bold"
                      >
                        Role
                      </button>
                    </>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Customer Detail Modal */}
      {selectedProfile && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-3xl w-full p-6 space-y-5 max-h-[90vh] overflow-y-auto shadow-2xl">
            <div className="flex justify-between items-center pb-3 border-b border-slate-200">
              <div>
                <h3 className="text-base font-black text-slate-900">
                  {selectedProfile.customer.first_name} {selectedProfile.customer.last_name} (@{selectedProfile.customer.username})
                </h3>
                <p className="text-xs text-slate-500">{selectedProfile.customer.email} • {selectedProfile.customer.phone || 'No phone'}</p>
              </div>
              <button type="button" onClick={() => setSelectedProfile(null)} className="p-1.5 bg-slate-100 rounded-lg"><X className="w-4 h-4" /></button>
            </div>

            <div className="grid grid-cols-3 gap-3 text-xs">
              <div className="p-3 bg-slate-50 rounded-xl border">
                <span className="text-[10px] font-bold uppercase text-slate-500">Total Orders</span>
                <p className="text-lg font-black">{selectedProfile.total_orders}</p>
              </div>
              <div className="p-3 bg-[#FFFBEB] rounded-xl border border-[#FFBE00]/40">
                <span className="text-[10px] font-bold uppercase text-[#B48200]">Total Spent</span>
                <p className="text-lg font-black">₹{Number(selectedProfile.total_spent || 0).toLocaleString('en-IN')}</p>
              </div>
              <div className="p-3 bg-slate-50 rounded-xl border">
                <span className="text-[10px] font-bold uppercase text-slate-500">Account Status</span>
                <p className="text-lg font-black">{selectedProfile.customer.is_active ? 'Active' : 'Inactive'}</p>
              </div>
            </div>

            <div className="space-y-2">
              <h4 className="text-xs font-bold text-slate-800 flex items-center gap-1.5"><MapPin className="w-3.5 h-3.5 text-[#B48200]" /> Saved Addresses ({selectedProfile.addresses?.length || 0})</h4>
              {selectedProfile.addresses?.length === 0 ? (
                <p className="text-xs text-slate-400">No saved addresses.</p>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
                  {selectedProfile.addresses.map((a) => (
                    <div key={a.id} className="p-3 bg-slate-50 rounded-xl border">
                      <p className="font-bold">{a.full_name} ({a.phone})</p>
                      <p className="text-slate-600">{a.street_address}, {a.city}, {a.state} - {a.postal_code}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="space-y-2">
              <h4 className="text-xs font-bold text-slate-800 flex items-center gap-1.5"><Package className="w-3.5 h-3.5 text-[#B48200]" /> Order History ({selectedProfile.orders?.length || 0})</h4>
              {selectedProfile.orders?.length === 0 ? (
                <p className="text-xs text-slate-400">No orders placed yet.</p>
              ) : (
                <div className="space-y-2 max-h-60 overflow-y-auto">
                  {selectedProfile.orders.map((o) => (
                    <div key={o.id} className="p-3 bg-slate-50 rounded-xl border text-xs flex justify-between items-center">
                      <div>
                        <p className="font-mono font-bold text-blue-600">{o.order_number}</p>
                        <p className="text-[11px] text-slate-500">{new Date(o.created_at).toLocaleDateString()} • {o.items?.length || 0} items</p>
                      </div>
                      <div className="text-right">
                        <p className="font-black">₹{Number(o.grand_total).toLocaleString('en-IN')}</p>
                        <p className="text-[10px] uppercase font-bold text-slate-600">{o.status} ({o.payment_status})</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Role Modal */}
      {roleTarget && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 space-y-4 shadow-2xl">
            <h3 className="text-sm font-black text-slate-900 flex items-center gap-2"><ShieldCheck className="w-4 h-4 text-purple-600" /> Role for {roleTarget.username}</h3>
            <form onSubmit={handleRoleSave} className="space-y-3 text-xs">
              <select value={roleForm.role} onChange={(e) => setRoleForm({ ...roleForm, role: e.target.value })} className="w-full p-2.5 border rounded-xl">
                <option value="customer">Customer</option>
                <option value="product_manager">Product Manager</option>
                <option value="inventory_manager">Inventory Manager</option>
                <option value="order_manager">Order Manager</option>
                <option value="customer_support">Customer Support</option>
                <option value="marketing_manager">Marketing Manager</option>
                <option value="viewer">Viewer</option>
                <option value="super_admin">Super Admin</option>
              </select>
              <label className="flex items-center gap-2 font-semibold">
                <input type="checkbox" checked={roleForm.is_active} onChange={(e) => setRoleForm({ ...roleForm, is_active: e.target.checked })} />
                <span>Account Active</span>
              </label>
              <div className="flex justify-end gap-2">
                <button type="button" onClick={() => setRoleTarget(null)} className="px-4 py-2 bg-slate-100 rounded-xl font-bold">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-purple-600 text-white rounded-xl font-bold">Save</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminCustomersSection;
