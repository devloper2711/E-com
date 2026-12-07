import React, { useState, useEffect, useRef, useId, useCallback } from 'react';
import { Link } from 'react-router-dom';
import {
  Truck,
  CheckCircle,
  Clock,
  ShoppingBag,
  RotateCcw,
  FileText,
  Printer,
  X,
  Ban,
  Eye
} from 'lucide-react';
import api, { resolveMediaUrl, toArray } from '../api/axios';

const TRACK_STEPS = ['confirmed', 'processing', 'packed', 'shipped', 'out_for_delivery', 'delivered'];

const MyOrdersPage = () => {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  const [returnOrder, setReturnOrder] = useState(null);
  const [returnReason, setReturnReason] = useState('Damaged or Defective Item');
  const [returnDesc, setReturnDesc] = useState('');
  const [submittingReturn, setSubmittingReturn] = useState(false);

  const [selectedInvoice, setSelectedInvoice] = useState(null);
  const [selectedOrderDetail, setSelectedOrderDetail] = useState(null);
  const invoiceDialogRef = useRef(null);
  const returnDialogRef = useRef(null);
  const detailDialogRef = useRef(null);
  const invoiceTitleId = useId();
  const returnTitleId = useId();
  const detailTitleId = useId();

  const fetchOrders = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.get('orders/my-orders/');
      setOrders(toArray(res.data));
    } catch {
      setOrders([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchOrders();
  }, [fetchOrders]);

  const handleReturnSubmit = async (e) => {
    e.preventDefault();
    if (!returnOrder) return;
    setSubmittingReturn(true);
    try {
      await api.post(`orders/detail/${returnOrder.order_number}/return/`, {
        reason: returnReason,
        description: returnDesc,
      });
      setReturnOrder(null);
      returnDialogRef.current?.close();
      setReturnDesc('');
      fetchOrders();
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to submit return request');
    } finally {
      setSubmittingReturn(false);
    }
  };

  const handleCancelOrder = async (orderNumber) => {
    if (!window.confirm(`Are you sure you want to cancel order ${orderNumber}?`)) return;
    try {
      await api.post(`orders/detail/${orderNumber}/cancel/`);
      fetchOrders();
    } catch (err) {
      alert(err.response?.data?.error || 'Unable to cancel this order.');
    }
  };

  const handleViewInvoice = async (orderNumber) => {
    try {
      const res = await api.get(`orders/detail/${orderNumber}/invoice/`);
      setSelectedInvoice(res.data);
      setTimeout(() => invoiceDialogRef.current?.showModal(), 20);
    } catch {
      alert('Failed to retrieve tax invoice for this order.');
    }
  };

  const handleViewOrderDetail = async (orderNumber) => {
    try {
      const res = await api.get(`orders/detail/${orderNumber}/`);
      setSelectedOrderDetail(res.data);
      setTimeout(() => detailDialogRef.current?.showModal(), 20);
    } catch {
      alert('Failed to load order details.');
    }
  };

  const handleOpenPrintHtml = async (docNumber) => {
    try {
      const res = await api.get(`orders/documents/${docNumber}/print/`, { responseType: 'text' });
      const win = window.open('', '_blank');
      if (win) {
        win.document.write(res.data);
        win.document.close();
      }
    } catch {
      alert('Unable to load printable slip.');
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'delivered':
        return <span className="bg-emerald-100 text-emerald-800 text-xs font-bold px-2.5 py-1 rounded-full flex items-center gap-1"><CheckCircle className="w-3.5 h-3.5" /> Delivered</span>;
      case 'out_for_delivery':
        return <span className="bg-indigo-100 text-indigo-800 text-xs font-bold px-2.5 py-1 rounded-full flex items-center gap-1"><Truck className="w-3.5 h-3.5" /> Out for Delivery</span>;
      case 'shipped':
        return <span className="bg-amber-100 text-amber-900 text-xs font-bold px-2.5 py-1 rounded-full flex items-center gap-1"><Truck className="w-3.5 h-3.5 text-amber-600" /> Shipped</span>;
      case 'processing':
      case 'packed':
      case 'confirmed':
        return <span className="bg-blue-100 text-blue-800 text-xs font-bold px-2.5 py-1 rounded-full flex items-center gap-1"><Clock className="w-3.5 h-3.5" /> {status.replace('_', ' ')}</span>;
      case 'cancelled':
        return <span className="bg-rose-100 text-rose-800 text-xs font-bold px-2.5 py-1 rounded-full">Cancelled</span>;
      default:
        return <span className="bg-slate-100 text-slate-800 text-xs font-bold px-2.5 py-1 rounded-full uppercase">{status}</span>;
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      <div className="flex items-center justify-between pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-black text-slate-900">My Orders &amp; Tracking</h1>
          <p className="text-xs text-slate-500">Track order milestones, download GST tax invoices, manage cancellations, returns, and refunds</p>
        </div>
      </div>

      {loading ? (
        <div className="text-center py-16">
          <div className="w-10 h-10 border-4 border-[#FFBE00] border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
          <p className="text-xs text-slate-500 font-semibold">Loading orders...</p>
        </div>
      ) : orders.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center space-y-3">
          <ShoppingBag className="w-12 h-12 text-slate-300 mx-auto" />
          <h3 className="text-base font-bold text-slate-800">You haven&apos;t placed any orders yet</h3>
          <Link to="/products" className="inline-block mt-2 px-5 py-2.5 bg-[#FFBE00] text-[#0B0B0C] font-black text-xs rounded-xl hover:bg-[#E5A800]">
            Explore Catalog
          </Link>
        </div>
      ) : (
        <div className="space-y-6">
          {orders.map((ord) => {
            const stepIdx = TRACK_STEPS.indexOf(ord.status);
            return (
              <div key={ord.id} className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm">
                <div className="bg-slate-50 p-4 border-b border-slate-200 flex flex-wrap items-center justify-between gap-3 text-xs">
                  <div className="flex flex-wrap items-center gap-5">
                    <div>
                      <span className="text-slate-500 block">Order Placed</span>
                      <span className="font-bold text-slate-800">{new Date(ord.created_at).toLocaleDateString()}</span>
                    </div>
                    <div>
                      <span className="text-slate-500 block">Total Amount</span>
                      <span className="font-black text-slate-900">₹{Number(ord.grand_total).toLocaleString('en-IN')}</span>
                    </div>
                    <div>
                      <span className="text-slate-500 block">Payment</span>
                      <span className={`font-bold uppercase ${ord.payment_status === 'paid' ? 'text-emerald-700' : 'text-amber-700'}`}>
                        {ord.payment_method} ({ord.payment_status})
                      </span>
                    </div>
                  </div>
                  <div className="flex items-center space-x-3">
                    <span className="font-mono font-bold text-[#B48200]">{ord.order_number}</span>
                    {getStatusBadge(ord.status)}
                  </div>
                </div>

                {/* Live Tracking Progress Bar */}
                {ord.status !== 'cancelled' && (
                  <div className="px-5 pt-4 pb-2 border-b border-slate-100">
                    <div className="grid grid-cols-6 gap-1 text-center">
                      {TRACK_STEPS.map((st, idx) => {
                        const completed = stepIdx >= idx;
                        return (
                          <div key={st} className="space-y-1">
                            <div className={`h-1.5 rounded-full ${completed ? 'bg-[#FFBE00]' : 'bg-slate-200'}`} />
                            <p className={`text-[10px] font-bold capitalize ${completed ? 'text-slate-900' : 'text-slate-400'}`}>
                              {st.replace(/_/g, ' ')}
                            </p>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}

                <div className="p-5 space-y-4">
                  {ord.items.map((it) => (
                    <div key={it.id} className="flex items-center space-x-4">
                      <img
                        src={resolveMediaUrl(it.product_image)}
                        alt=""
                        className="w-16 h-16 object-contain bg-slate-50 rounded-xl p-2 border border-slate-100 flex-shrink-0"
                      />
                      <div className="flex-1 min-w-0">
                        <h4 className="text-xs font-bold text-slate-900 truncate">{it.product_name} {it.variant_name ? `(${it.variant_name})` : ''}</h4>
                        <p className="text-[11px] text-slate-500">
                          Qty: {it.quantity} • Unit: ₹{Number(it.unit_price).toLocaleString('en-IN')}
                          {it.product_sku && <span className="ml-2 font-mono text-[10px] text-slate-400">SKU: {it.product_sku}</span>}
                        </p>
                      </div>
                      <span className="text-sm font-black text-slate-900">₹{Number(it.item_total).toLocaleString('en-IN')}</span>
                    </div>
                  ))}
                </div>

                {ord.shipment && (
                  <div className="bg-[#FFFBEB]/60 px-5 py-3 border-t border-slate-100 flex flex-wrap justify-between items-center text-xs gap-2">
                    <div className="flex items-center gap-2">
                      <Truck className="w-4 h-4 text-[#B48200]" />
                      <span><strong>Courier:</strong> {ord.shipment.courier_name}</span>
                      {ord.shipment.tracking_number && (
                        <span className="font-mono text-slate-800 bg-white px-2 py-0.5 rounded border border-amber-300 font-bold">
                          AWB: {ord.shipment.tracking_number}
                        </span>
                      )}
                    </div>
                    <span className="text-[11px] font-bold text-slate-700 uppercase">
                      Delivery Status: {ord.shipment.status.replace(/_/g, ' ')}
                    </span>
                  </div>
                )}

                {ord.return_requests && ord.return_requests.length > 0 && (
                  <div className="bg-amber-50 px-5 py-2.5 border-t border-amber-200 text-xs flex justify-between items-center text-amber-900">
                    <span><strong>Return Request:</strong> {ord.return_requests[0].reason}</span>
                    <span className="font-bold uppercase text-[10px] bg-amber-200 px-2 py-0.5 rounded">
                      {ord.return_requests[0].status.replace(/_/g, ' ')}
                    </span>
                  </div>
                )}

                {ord.refunds && ord.refunds.length > 0 && (
                  <div className="bg-emerald-50 px-5 py-2.5 border-t border-emerald-200 text-xs flex justify-between items-center text-emerald-900">
                    <span><strong>Refund Reference:</strong> {ord.refunds[0].refund_reference || `#${ord.refunds[0].id}`} (₹{Number(ord.refunds[0].amount).toLocaleString('en-IN')})</span>
                    <span className="font-bold uppercase text-[10px] bg-emerald-200 px-2 py-0.5 rounded">
                      Refund Status: {ord.refunds[0].status}
                    </span>
                  </div>
                )}

                <div className="bg-slate-50 p-4 border-t border-slate-100 flex flex-wrap justify-between items-center text-xs text-slate-600 gap-2">
                  <div>
                    <span className="font-bold text-slate-800">Ship to: </span>
                    <span>{ord.shipping_full_name}, {ord.shipping_city} ({ord.shipping_postal_code})</span>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <button
                      type="button"
                      onClick={() => handleViewOrderDetail(ord.order_number)}
                      className="px-3 py-1.5 bg-[#0B0B0C] hover:bg-slate-800 text-white font-bold rounded-lg text-xs flex items-center gap-1.5 shadow-sm transition"
                    >
                      <Eye className="w-3.5 h-3.5 text-[#FFBE00]" />
                      <span>Order Details</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => handleViewInvoice(ord.order_number)}
                      className="px-3 py-1.5 bg-white hover:bg-slate-100 border border-slate-300 text-slate-800 font-bold rounded-lg text-xs flex items-center gap-1.5 shadow-sm transition"
                    >
                      <FileText className="w-3.5 h-3.5 text-[#B48200]" />
                      <span>Download Invoice</span>
                    </button>

                    <button
                      type="button"
                      onClick={() => handleOpenPrintHtml(ord.invoice_number || `INV-${ord.order_number}`)}
                      className="px-3 py-1.5 bg-white hover:bg-slate-100 border border-slate-300 text-slate-800 font-bold rounded-lg text-xs flex items-center gap-1.5 shadow-sm transition"
                    >
                      <Printer className="w-3.5 h-3.5 text-slate-600" />
                      <span>Print Slip</span>
                    </button>

                    {['pending', 'confirmed'].includes(ord.status) && (
                      <button
                        type="button"
                        onClick={() => handleCancelOrder(ord.order_number)}
                        className="px-3 py-1.5 bg-white hover:bg-rose-50 border border-rose-200 text-rose-600 font-bold rounded-lg text-xs flex items-center gap-1 shadow-sm transition"
                      >
                        <Ban className="w-3.5 h-3.5" />
                        <span>Cancel Order</span>
                      </button>
                    )}

                    {ord.status === 'delivered' && (!ord.return_requests || ord.return_requests.length === 0) && (
                      <button
                        type="button"
                        onClick={() => {
                          setReturnOrder(ord);
                          setTimeout(() => returnDialogRef.current?.showModal(), 20);
                        }}
                        className="px-3 py-1.5 bg-white hover:bg-amber-50 border border-amber-300 text-amber-900 font-bold rounded-lg text-xs flex items-center gap-1 shadow-sm transition"
                      >
                        <RotateCcw className="w-3.5 h-3.5 text-[#B48200]" />
                        <span>Request Return</span>
                      </button>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Tax Invoice Modal */}
      <dialog ref={invoiceDialogRef} aria-labelledby={invoiceTitleId} closedby="any" className="rounded-3xl max-w-3xl w-full p-0 bg-white border border-slate-200 shadow-2xl">
        {selectedInvoice && (
          <div className="p-6 sm:p-8 space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-200 print:hidden">
              <h1 id={invoiceTitleId} className="text-xs font-black uppercase tracking-wider text-slate-600">
                Tax Invoice • {selectedInvoice.invoice.invoice_number}
              </h1>
              <div className="flex items-center space-x-2">
                <button type="button" onClick={() => window.print()} className="px-4 py-2 bg-[#FFBE00] text-[#0B0B0C] font-black rounded-xl text-xs flex items-center gap-1.5 hover:bg-[#E5A800]">
                  <Printer className="w-3.5 h-3.5" /> Print / Save PDF
                </button>
                <button type="button" onClick={() => invoiceDialogRef.current?.close()} aria-label="Close invoice" className="p-2 text-slate-400 hover:text-slate-800 rounded-lg">
                  <X className="w-5 h-5" />
                </button>
              </div>
            </div>

            <div className="flex justify-between text-xs border-b border-slate-200 pb-4">
              <div>
                <h2 className="text-lg font-black text-slate-900">{selectedInvoice.company.legal_name}</h2>
                <p className="text-slate-600">{selectedInvoice.company.address}</p>
                <p className="font-mono text-[11px] mt-1">GSTIN: {selectedInvoice.company.gstin}</p>
              </div>
              <div className="text-right">
                <p className="font-mono font-bold">Order: {selectedInvoice.invoice.order_number}</p>
                <p>Date: {selectedInvoice.invoice.invoice_date}</p>
                <p>Payment: {selectedInvoice.invoice.payment_method} ({selectedInvoice.invoice.payment_status})</p>
              </div>
            </div>

            <div className="text-xs">
              <p className="font-bold text-slate-800">Billed To: {selectedInvoice.customer.name}</p>
              <p className="text-slate-600">{selectedInvoice.customer.billing_address}</p>
            </div>

            <table className="w-full text-xs border-collapse">
              <thead>
                <tr className="bg-slate-50 border-y border-slate-200 text-left">
                  <th className="p-2">Item</th>
                  <th className="p-2">HSN</th>
                  <th className="p-2 text-center">Qty</th>
                  <th className="p-2 text-right">Rate</th>
                  <th className="p-2 text-right">Total</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {selectedInvoice.items.map((it) => (
                  <tr key={it.id}>
                    <td className="p-2 font-semibold">{it.name}</td>
                    <td className="p-2 font-mono">{it.hsn_code}</td>
                    <td className="p-2 text-center">{it.quantity}</td>
                    <td className="p-2 text-right">₹{Number(it.unit_price).toLocaleString('en-IN')}</td>
                    <td className="p-2 text-right font-bold">₹{Number(it.item_total).toLocaleString('en-IN')}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            <div className="flex justify-end text-xs">
              <div className="w-64 space-y-1 border-t border-slate-200 pt-3">
                <div className="flex justify-between"><span>Subtotal</span><span>₹{Number(selectedInvoice.financials.subtotal).toLocaleString('en-IN')}</span></div>
                {selectedInvoice.financials.discount_amount > 0 && (
                  <div className="flex justify-between text-emerald-700"><span>Discount</span><span>-₹{selectedInvoice.financials.discount_amount}</span></div>
                )}
                <div className="flex justify-between"><span>GST Included</span><span>₹{selectedInvoice.financials.gst_amount}</span></div>
                <div className="flex justify-between font-black text-base border-t border-slate-200 pt-2">
                  <span>Grand Total</span>
                  <span>₹{Number(selectedInvoice.financials.grand_total).toLocaleString('en-IN')}</span>
                </div>
              </div>
            </div>
          </div>
        )}
      </dialog>

      {/* Return Request Modal */}
      <dialog ref={returnDialogRef} aria-labelledby={returnTitleId} closedby="any" className="rounded-3xl max-w-md w-full p-6 bg-white border border-slate-200 shadow-2xl">
        {returnOrder && (
          <form onSubmit={handleReturnSubmit} className="space-y-4">
            <div className="flex justify-between items-center pb-2 border-b border-slate-100">
              <h1 id={returnTitleId} className="text-sm font-black text-slate-900">Return Order {returnOrder.order_number}</h1>
              <button type="button" onClick={() => returnDialogRef.current?.close()} aria-label="Close" className="p-1 text-slate-400 hover:text-slate-700"><X className="w-4 h-4" /></button>
            </div>
            <div>
              <label htmlFor="ret-reason" className="block text-xs font-semibold mb-1">Reason</label>
              <select id="ret-reason" value={returnReason} onChange={(e) => setReturnReason(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl">
                <option>Damaged or Defective Item</option>
                <option>Wrong Item Delivered</option>
                <option>Missing Accessories</option>
                <option>Performance Not As Expected</option>
              </select>
            </div>
            <div>
              <label htmlFor="ret-desc" className="block text-xs font-semibold mb-1">Details</label>
              <textarea id="ret-desc" rows="3" required value={returnDesc} onChange={(e) => setReturnDesc(e.target.value)} placeholder="Describe the issue..." className="w-full text-xs p-2.5 border border-slate-300 rounded-xl" />
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => returnDialogRef.current?.close()} className="px-4 py-2 bg-slate-100 rounded-xl text-xs font-bold">Cancel</button>
              <button type="submit" disabled={submittingReturn} className="px-5 py-2 bg-[#FFBE00] text-black font-black rounded-xl text-xs">
                {submittingReturn ? 'Submitting...' : 'Submit Return Request'}
              </button>
            </div>
          </form>
        )}
      </dialog>

      {/* Order Details Modal */}
      <dialog ref={detailDialogRef} aria-labelledby={detailTitleId} closedby="any" className="rounded-3xl max-w-2xl w-full p-0 bg-white border border-slate-200 shadow-2xl">
        {selectedOrderDetail && (
          <div className="p-6 space-y-5 text-xs">
            <div className="flex items-center justify-between pb-3 border-b border-slate-200">
              <div>
                <h1 id={detailTitleId} className="text-base font-black text-slate-900">
                  Order {selectedOrderDetail.order_number}
                </h1>
                <p className="text-[11px] text-slate-500">
                  Placed on {new Date(selectedOrderDetail.created_at).toLocaleString()} • Invoice: {selectedOrderDetail.invoice_number}
                </p>
              </div>
              <button type="button" onClick={() => detailDialogRef.current?.close()} aria-label="Close order details" className="p-1.5 bg-slate-100 rounded-lg">
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 bg-slate-50 p-4 rounded-2xl">
              <div className="space-y-1">
                <p className="font-bold text-slate-900">Shipping Address</p>
                <p>{selectedOrderDetail.shipping_full_name} ({selectedOrderDetail.shipping_phone})</p>
                <p className="text-slate-600">{selectedOrderDetail.shipping_street_address}, {selectedOrderDetail.shipping_city}, {selectedOrderDetail.shipping_state} - {selectedOrderDetail.shipping_postal_code}</p>
              </div>
              <div className="space-y-1">
                <p className="font-bold text-slate-900">Billing Address</p>
                <p>{selectedOrderDetail.billing_full_name || selectedOrderDetail.shipping_full_name}</p>
                <p className="text-slate-600">
                  {selectedOrderDetail.billing_street_address || selectedOrderDetail.shipping_street_address}, {selectedOrderDetail.billing_city || selectedOrderDetail.shipping_city}, {selectedOrderDetail.billing_state || selectedOrderDetail.shipping_state} - {selectedOrderDetail.billing_postal_code || selectedOrderDetail.shipping_postal_code}
                </p>
              </div>
            </div>

            <div className="space-y-2">
              <p className="font-bold text-slate-800">Items ({selectedOrderDetail.items?.length || 0})</p>
              {selectedOrderDetail.items?.map((it) => (
                <div key={it.id} className="flex items-center gap-3 p-2.5 border border-slate-100 rounded-xl">
                  <img src={resolveMediaUrl(it.product_image)} alt="" className="w-12 h-12 object-contain bg-slate-50 rounded-lg" />
                  <div className="flex-1 min-w-0">
                    <p className="font-bold text-slate-900 truncate">{it.product_name} {it.variant_name ? `(${it.variant_name})` : ''}</p>
                    <p className="text-[11px] text-slate-500">SKU: {it.product_sku || 'N/A'} • Qty: {it.quantity} × ₹{Number(it.unit_price).toLocaleString('en-IN')}</p>
                  </div>
                  <span className="font-black">₹{Number(it.item_total).toLocaleString('en-IN')}</span>
                </div>
              ))}
            </div>

            <div className="bg-slate-50 p-4 rounded-2xl space-y-1.5">
              <div className="flex justify-between"><span>Subtotal</span><span>₹{Number(selectedOrderDetail.subtotal).toLocaleString('en-IN')}</span></div>
              {Number(selectedOrderDetail.discount_amount) > 0 && (
                <div className="flex justify-between text-emerald-700"><span>Coupon Discount ({selectedOrderDetail.coupon_code})</span><span>-₹{Number(selectedOrderDetail.discount_amount).toLocaleString('en-IN')}</span></div>
              )}
              <div className="flex justify-between"><span>Shipping ({selectedOrderDetail.shipping_method})</span><span>{Number(selectedOrderDetail.delivery_charge) === 0 ? 'FREE' : `₹${selectedOrderDetail.delivery_charge}`}</span></div>
              <div className="flex justify-between text-slate-500"><span>GST Included</span><span>₹{selectedOrderDetail.gst_amount}</span></div>
              <div className="flex justify-between font-black text-sm pt-2 border-t border-slate-200"><span>Grand Total</span><span>₹{Number(selectedOrderDetail.grand_total).toLocaleString('en-IN')}</span></div>
            </div>

            {selectedOrderDetail.status_history?.length > 0 && (
              <div className="space-y-2">
                <p className="font-bold text-slate-800">Order Timeline</p>
                <div className="space-y-1.5 bg-slate-50 p-3 rounded-xl max-h-40 overflow-y-auto">
                  {selectedOrderDetail.status_history.map((h) => (
                    <div key={h.id} className="flex justify-between text-[11px]">
                      <span><strong className="capitalize">{h.to_status.replace(/_/g, ' ')}</strong> — {h.notes}</span>
                      <span className="text-slate-400">{new Date(h.created_at).toLocaleString()}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </dialog>
    </div>
  );
};

export default MyOrdersPage;
