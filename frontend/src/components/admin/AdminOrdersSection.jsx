import React, { useState, useEffect, useCallback } from 'react';
import { Search, Truck, Download, Eye, Printer, X, Filter } from 'lucide-react';
import api, { resolveMediaUrl } from '../../api/axios';

const AdminOrdersSection = ({ products, categories, brands, onOrderUpdated }) => {
  const [orders, setOrders] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);

  const [filters, setFilters] = useState({
    order_id: '',
    product: '',
    sku: '',
    category: '',
    brand: '',
    customer: '',
    status: '',
    payment_status: '',
    payment_method: '',
    delivery_status: '',
    start_date: '',
    end_date: '',
  });

  const [selectedOrder, setSelectedOrder] = useState(null);
  const [shipmentOrder, setShipmentOrder] = useState(null);
  const [shipmentForm, setShipmentForm] = useState({
    courier_name: 'BlueDart Express',
    tracking_number: '',
    status: 'in_transit',
    notes: '',
  });

  const fetchFilteredOrders = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams({ with_summary: '1' });
      Object.entries(filters).forEach(([k, v]) => {
        if (v) params.set(k, v);
      });
      const res = await api.get(`orders/admin/all/?${params.toString()}`);
      setOrders(res.data.orders || []);
      setSummary(res.data.summary || null);
    } catch (err) {
      console.error('Failed to fetch orders', err);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    fetchFilteredOrders();
  }, [fetchFilteredOrders]);

  const handleStatusUpdate = async (orderId, newStatus, newPaymentStatus) => {
    try {
      await api.put(`orders/admin/${orderId}/status/`, {
        status: newStatus,
        payment_status: newPaymentStatus,
      });
      fetchFilteredOrders();
      if (onOrderUpdated) onOrderUpdated();
    } catch {
      alert('Failed to update order status');
    }
  };

  const handleShipmentSubmit = async (e) => {
    e.preventDefault();
    if (!shipmentOrder) return;
    try {
      await api.put(`orders/admin/${shipmentOrder.id}/shipment/`, shipmentForm);
      setShipmentOrder(null);
      fetchFilteredOrders();
    } catch {
      alert('Failed to update shipment');
    }
  };

  const handleExportOrdersCsv = async () => {
    try {
      const params = new URLSearchParams({ export: 'csv' });
      Object.entries(filters).forEach(([k, v]) => {
        if (v) params.set(k, v);
      });
      const res = await api.get(`orders/admin/all/?${params.toString()}`, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement('a');
      a.href = url;
      a.setAttribute('download', `techbazaar_orders_${new Date().toISOString().split('T')[0]}.csv`);
      document.body.appendChild(a);
      a.click();
      a.remove();
    } catch {
      alert('Failed to export orders CSV');
    }
  };

  const handlePrintInvoice = async (invoiceNumber) => {
    try {
      const res = await api.get(`orders/documents/${invoiceNumber}/print/`, { responseType: 'text' });
      const win = window.open('', '_blank');
      if (win) {
        win.document.write(res.data);
        win.document.close();
      }
    } catch {
      alert('Invoice print view unavailable for this order.');
    }
  };

  const resetFilters = () => {
    setFilters({
      order_id: '', product: '', sku: '', category: '', brand: '',
      customer: '', status: '', payment_status: '', payment_method: '',
      delivery_status: '', start_date: '', end_date: '',
    });
  };

  return (
    <div className="space-y-6">
      {/* Filter Panel */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-sm font-black text-slate-900 flex items-center gap-2">
              <Filter className="w-4 h-4 text-[#B48200]" /> Product-Wise &amp; Order Filters
            </h2>
            <p className="text-xs text-slate-500">Filter orders by product, SKU, category, brand, customer, payment, or date range</p>
          </div>
          <div className="flex items-center gap-2">
            <button type="button" onClick={resetFilters} className="px-3 py-1.5 bg-slate-100 hover:bg-slate-200 rounded-xl text-xs font-bold text-slate-700">
              Reset Filters
            </button>
            <button type="button" onClick={handleExportOrdersCsv} className="px-3.5 py-1.5 bg-slate-900 hover:bg-black text-white rounded-xl text-xs font-bold flex items-center gap-1.5">
              <Download className="w-3.5 h-3.5" /> Export Filtered CSV
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
          <div className="relative">
            <input
              type="text"
              placeholder="Order ID (e.g. ORD-...)"
              value={filters.order_id}
              onChange={(e) => setFilters({ ...filters, order_id: e.target.value })}
              className="w-full p-2.5 pl-8 border border-slate-200 rounded-xl"
            />
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-3" />
          </div>

          <select value={filters.product} onChange={(e) => setFilters({ ...filters, product: e.target.value })} className="p-2.5 border border-slate-200 rounded-xl bg-white">
            <option value="">All Products</option>
            {products.map((p) => (
              <option key={p.id} value={p.id}>{p.name} ({p.sku})</option>
            ))}
          </select>

          <input
            type="text"
            placeholder="Filter by SKU..."
            value={filters.sku}
            onChange={(e) => setFilters({ ...filters, sku: e.target.value })}
            className="p-2.5 border border-slate-200 rounded-xl font-mono"
          />

          <select value={filters.category} onChange={(e) => setFilters({ ...filters, category: e.target.value })} className="p-2.5 border border-slate-200 rounded-xl bg-white">
            <option value="">All Categories</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>{c.name}</option>
            ))}
          </select>

          <select value={filters.brand} onChange={(e) => setFilters({ ...filters, brand: e.target.value })} className="p-2.5 border border-slate-200 rounded-xl bg-white">
            <option value="">All Brands</option>
            {brands.map((b) => (
              <option key={b.id} value={b.id}>{b.name}</option>
            ))}
          </select>

          <input
            type="text"
            placeholder="Customer name, email, phone..."
            value={filters.customer}
            onChange={(e) => setFilters({ ...filters, customer: e.target.value })}
            className="p-2.5 border border-slate-200 rounded-xl"
          />

          <select value={filters.status} onChange={(e) => setFilters({ ...filters, status: e.target.value })} className="p-2.5 border border-slate-200 rounded-xl bg-white">
            <option value="">All Order Statuses</option>
            <option value="pending">Pending</option>
            <option value="confirmed">Confirmed</option>
            <option value="processing">Processing</option>
            <option value="packed">Packed</option>
            <option value="shipped">Shipped</option>
            <option value="out_for_delivery">Out for Delivery</option>
            <option value="delivered">Delivered</option>
            <option value="cancelled">Cancelled</option>
          </select>

          <select value={filters.payment_status} onChange={(e) => setFilters({ ...filters, payment_status: e.target.value })} className="p-2.5 border border-slate-200 rounded-xl bg-white">
            <option value="">All Payment Statuses</option>
            <option value="pending">Pending</option>
            <option value="paid">Paid</option>
            <option value="failed">Failed</option>
            <option value="refunded">Refunded</option>
            <option value="cancelled">Cancelled</option>
          </select>

          <select value={filters.payment_method} onChange={(e) => setFilters({ ...filters, payment_method: e.target.value })} className="p-2.5 border border-slate-200 rounded-xl bg-white">
            <option value="">All Payment Methods</option>
            <option value="cod">Cash on Delivery</option>
            <option value="upi">UPI</option>
            <option value="credit_card">Credit Card</option>
            <option value="debit_card">Debit Card</option>
            <option value="netbanking">Net Banking</option>
            <option value="razorpay">Razorpay</option>
          </select>

          <select value={filters.delivery_status} onChange={(e) => setFilters({ ...filters, delivery_status: e.target.value })} className="p-2.5 border border-slate-200 rounded-xl bg-white">
            <option value="">All Delivery Statuses</option>
            <option value="pending">Pending Dispatch</option>
            <option value="label_created">Label Created</option>
            <option value="picked_up">Picked Up</option>
            <option value="in_transit">In Transit</option>
            <option value="out_for_delivery">Out for Delivery</option>
            <option value="delivered">Delivered</option>
          </select>

          <input type="date" aria-label="Start Date" value={filters.start_date} onChange={(e) => setFilters({ ...filters, start_date: e.target.value })} className="p-2.5 border border-slate-200 rounded-xl" />
          <input type="date" aria-label="End Date" value={filters.end_date} onChange={(e) => setFilters({ ...filters, end_date: e.target.value })} className="p-2.5 border border-slate-200 rounded-xl" />
        </div>

        {/* Product-Wise Summary Cards */}
        {summary && (
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 pt-2">
            <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
              <span className="text-[10px] font-bold uppercase text-slate-500">Matching Orders</span>
              <p className="text-lg font-black text-slate-900">{summary.total_orders}</p>
            </div>
            <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
              <span className="text-[10px] font-bold uppercase text-slate-500">Units Sold</span>
              <p className="text-lg font-black text-slate-900">{summary.total_units_sold}</p>
            </div>
            <div className="p-3 bg-[#FFFBEB] rounded-xl border border-[#FFBE00]/40">
              <span className="text-[10px] font-bold uppercase text-[#B48200]">Filtered Revenue</span>
              <p className="text-lg font-black text-slate-900">₹{Number(summary.total_revenue || 0).toLocaleString('en-IN')}</p>
            </div>
            <div className="p-3 bg-amber-50 rounded-xl border border-amber-200">
              <span className="text-[10px] font-bold uppercase text-amber-700">Pending</span>
              <p className="text-lg font-black text-amber-900">{summary.pending_orders}</p>
            </div>
            <div className="p-3 bg-emerald-50 rounded-xl border border-emerald-200">
              <span className="text-[10px] font-bold uppercase text-emerald-700">Delivered</span>
              <p className="text-lg font-black text-emerald-900">{summary.delivered_orders}</p>
            </div>
            <div className="p-3 bg-rose-50 rounded-xl border border-rose-200">
              <span className="text-[10px] font-bold uppercase text-rose-700">Cancelled</span>
              <p className="text-lg font-black text-rose-900">{summary.cancelled_orders}</p>
            </div>
          </div>
        )}
      </div>

      {/* Orders Table */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
        <div tabindex="0" role="region" aria-label="Orders table" className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider">
              <tr>
                <th className="p-3">Order ID</th>
                <th className="p-3">Customer</th>
                <th className="p-3">Products</th>
                <th className="p-3">Amount</th>
                <th className="p-3">Payment</th>
                <th className="p-3">Order Status</th>
                <th className="p-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr><td colSpan="7" className="p-8 text-center text-slate-400">Loading orders...</td></tr>
              ) : orders.length === 0 ? (
                <tr><td colSpan="7" className="p-8 text-center text-slate-400">No orders match the current filters.</td></tr>
              ) : (
                orders.map((ord) => (
                  <tr key={ord.id} className="hover:bg-slate-50 transition">
                    <td className="p-3">
                      <p className="font-mono font-bold text-blue-600">{ord.order_number}</p>
                      <p className="text-[10px] text-slate-400">{new Date(ord.created_at).toLocaleString()}</p>
                    </td>
                    <td className="p-3">
                      <p className="font-bold text-slate-800">{ord.shipping_full_name}</p>
                      <p className="text-[10px] text-slate-500">{ord.shipping_phone} • {ord.shipping_city}</p>
                    </td>
                    <td className="p-3 max-w-[220px]">
                      {ord.items?.slice(0, 2).map((it) => (
                        <p key={it.id} className="text-[11px] text-slate-700 truncate">
                          {it.quantity}× {it.product_name}
                        </p>
                      ))}
                      {ord.items?.length > 2 && <p className="text-[10px] text-slate-400">+{ord.items.length - 2} more items</p>}
                    </td>
                    <td className="p-3 font-black text-slate-900">₹{Number(ord.grand_total).toLocaleString('en-IN')}</td>
                    <td className="p-3">
                      <span className="text-[10px] font-bold uppercase block text-slate-500 mb-1">{ord.payment_method}</span>
                      <select
                        value={ord.payment_status}
                        onChange={(e) => handleStatusUpdate(ord.id, ord.status, e.target.value)}
                        className="text-[11px] font-bold p-1 border rounded bg-white"
                      >
                        <option value="pending">Pending</option>
                        <option value="paid">Paid</option>
                        <option value="failed">Failed</option>
                        <option value="refunded">Refunded</option>
                        <option value="cancelled">Cancelled</option>
                      </select>
                    </td>
                    <td className="p-3">
                      <select
                        value={ord.status}
                        onChange={(e) => handleStatusUpdate(ord.id, e.target.value, ord.payment_status)}
                        className="text-[11px] font-bold p-1 border rounded bg-white"
                      >
                        <option value="pending">Pending</option>
                        <option value="confirmed">Confirmed</option>
                        <option value="processing">Processing</option>
                        <option value="packed">Packed</option>
                        <option value="shipped">Shipped</option>
                        <option value="out_for_delivery">Out for Delivery</option>
                        <option value="delivered">Delivered</option>
                        <option value="cancelled">Cancelled</option>
                      </select>
                    </td>
                    <td className="p-3 text-right whitespace-nowrap space-x-1">
                      <button type="button" onClick={() => setSelectedOrder(ord)} className="p-1.5 bg-slate-100 hover:bg-slate-200 rounded-lg text-slate-700" title="View Order Details">
                        <Eye className="w-3.5 h-3.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setShipmentOrder(ord);
                          setShipmentForm({
                            courier_name: ord.shipment?.courier_name || 'BlueDart Express',
                            tracking_number: ord.shipment?.tracking_number || '',
                            status: ord.shipment?.status || 'in_transit',
                            notes: ord.shipment?.notes || '',
                          });
                        }}
                        className="p-1.5 bg-blue-50 hover:bg-blue-100 rounded-lg text-blue-700"
                        title="Update Shipment & Tracking"
                      >
                        <Truck className="w-3.5 h-3.5" />
                      </button>
                      <button type="button" onClick={() => handlePrintInvoice(ord.invoice_number || `INV-${ord.order_number}`)} className="p-1.5 bg-amber-50 hover:bg-amber-100 rounded-lg text-amber-800" title="Print Invoice">
                        <Printer className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Order Detail Modal */}
      {selectedOrder && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-2xl w-full p-6 space-y-4 max-h-[90vh] overflow-y-auto shadow-2xl">
            <div className="flex justify-between items-center pb-3 border-b border-slate-200">
              <div>
                <h3 className="text-base font-black text-slate-900">Order {selectedOrder.order_number}</h3>
                <p className="text-xs text-slate-500">Invoice: {selectedOrder.invoice_number}</p>
              </div>
              <button type="button" onClick={() => setSelectedOrder(null)} className="p-1.5 bg-slate-100 rounded-lg"><X className="w-4 h-4" /></button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs bg-slate-50 p-4 rounded-2xl">
              <div>
                <p className="font-bold text-slate-800">Customer &amp; Shipping Address</p>
                <p>{selectedOrder.shipping_full_name} ({selectedOrder.shipping_phone})</p>
                <p className="text-slate-600">{selectedOrder.shipping_street_address}, {selectedOrder.shipping_city}, {selectedOrder.shipping_state} - {selectedOrder.shipping_postal_code}</p>
              </div>
              <div>
                <p className="font-bold text-slate-800">Payment &amp; Totals</p>
                <p>Method: {selectedOrder.payment_method?.toUpperCase()} ({selectedOrder.payment_status})</p>
                <p>Discount: ₹{selectedOrder.discount_amount} | Tax: ₹{selectedOrder.gst_amount}</p>
                <p className="font-black text-sm mt-1">Grand Total: ₹{Number(selectedOrder.grand_total).toLocaleString('en-IN')}</p>
              </div>
            </div>

            <div className="space-y-2">
              <p className="text-xs font-bold text-slate-800">Ordered Products</p>
              {selectedOrder.items?.map((it) => (
                <div key={it.id} className="flex items-center gap-3 p-2.5 border border-slate-100 rounded-xl text-xs">
                  <img src={resolveMediaUrl(it.product_image)} alt="" className="w-12 h-12 object-contain bg-slate-50 rounded-lg" />
                  <div className="flex-1">
                    <p className="font-bold">{it.product_name}</p>
                    <p className="text-slate-500">SKU: {it.product_sku || 'N/A'} | Qty: {it.quantity} × ₹{it.unit_price}</p>
                  </div>
                  <span className="font-black">₹{Number(it.item_total).toLocaleString('en-IN')}</span>
                </div>
              ))}
            </div>

            {selectedOrder.status_history?.length > 0 && (
              <div className="space-y-2">
                <p className="text-xs font-bold text-slate-800">Status History</p>
                <div className="space-y-1.5 text-[11px] bg-slate-50 p-3 rounded-xl">
                  {selectedOrder.status_history.map((h) => (
                    <div key={h.id} className="flex justify-between">
                      <span><strong>{h.from_status} → {h.to_status}</strong>: {h.notes}</span>
                      <span className="text-slate-400">{new Date(h.created_at).toLocaleString()}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Shipment Modal */}
      {shipmentOrder && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 space-y-4 shadow-2xl">
            <h3 className="text-sm font-black text-slate-900">Shipment for {shipmentOrder.order_number}</h3>
            <form onSubmit={handleShipmentSubmit} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold mb-1">Courier Service</label>
                <input type="text" required value={shipmentForm.courier_name} onChange={(e) => setShipmentForm({ ...shipmentForm, courier_name: e.target.value })} className="w-full text-xs p-2.5 border rounded-xl" />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1">Tracking Number</label>
                <input type="text" required value={shipmentForm.tracking_number} onChange={(e) => setShipmentForm({ ...shipmentForm, tracking_number: e.target.value })} className="w-full text-xs p-2.5 border rounded-xl font-mono" />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1">Shipment Status</label>
                <select value={shipmentForm.status} onChange={(e) => setShipmentForm({ ...shipmentForm, status: e.target.value })} className="w-full text-xs p-2.5 border rounded-xl">
                  <option value="pending">Pending Dispatch</option>
                  <option value="label_created">Label Created</option>
                  <option value="picked_up">Picked Up by Courier</option>
                  <option value="in_transit">In Transit</option>
                  <option value="out_for_delivery">Out for Delivery</option>
                  <option value="delivered">Delivered</option>
                </select>
              </div>
              <div className="flex gap-2 pt-2">
                <button type="submit" className="px-4 py-2 bg-[#FFBE00] text-black rounded-xl text-xs font-black">Save Tracking</button>
                <button type="button" onClick={() => setShipmentOrder(null)} className="px-4 py-2 bg-slate-100 rounded-xl text-xs font-bold">Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminOrdersSection;
