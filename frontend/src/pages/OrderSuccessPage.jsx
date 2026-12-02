import React from 'react';
import { useLocation, Link, Navigate } from 'react-router-dom';
import { CheckCircle, Clock, Package, Home, AlertTriangle } from 'lucide-react';

const OrderSuccessPage = () => {
  const location = useLocation();
  const order = location.state?.order;

  if (!order) {
    return <Navigate to="/" replace />;
  }

  const isPaid = order.payment_status === 'paid';
  const isOnlinePending = !isPaid && order.payment_method !== 'cod';

  return (
    <div className="max-w-3xl mx-auto px-4 py-16 text-center space-y-8">
      <div className={`w-20 h-20 rounded-full flex items-center justify-center mx-auto shadow-inner ${
        isPaid || order.payment_method === 'cod' ? 'bg-emerald-100 text-emerald-600' : 'bg-amber-100 text-amber-600'
      }`}>
        {isOnlinePending ? <Clock className="w-12 h-12" /> : <CheckCircle className="w-12 h-12" />}
      </div>

      <div className="space-y-2">
        <span className="text-xs font-black uppercase tracking-widest text-slate-600">
          Order Recorded • TechBazaar
        </span>
        <h1 className="text-3xl font-black text-slate-900">
          {isOnlinePending ? 'Order Placed — Payment Pending' : 'Order Confirmed!'}
        </h1>
        <p className="text-xs sm:text-sm text-slate-600 max-w-md mx-auto">
          {isOnlinePending
            ? 'Your order has been saved in our system with status PENDING because no live online payment gateway is currently connected.'
            : 'Thank you for shopping with TechBazaar! Your order and GST invoice have been saved to your account.'}
        </p>
      </div>

      {isOnlinePending && (
        <div className="p-4 bg-amber-50 border border-amber-300 rounded-2xl text-xs text-amber-900 flex items-start gap-2.5 text-left">
          <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0" />
          <div>
            <p className="font-bold">Payment Status: {order.payment_status?.toUpperCase()}</p>
            <p className="mt-0.5">Online payment processing requires an active Razorpay or Stripe gateway configuration. We never mark unpaid online orders as paid.</p>
          </div>
        </div>
      )}

      <div className="bg-white rounded-2xl border border-slate-200 p-6 text-left shadow-sm space-y-4">
        <div className="flex flex-wrap justify-between items-center pb-3 border-b border-slate-100 gap-2">
          <div>
            <p className="text-xs text-slate-500">Order Number</p>
            <p className="text-base font-black text-[#B48200] font-mono">{order.order_number}</p>
          </div>
          <div>
            <p className="text-xs text-slate-500">Invoice Number</p>
            <p className="text-sm font-bold text-slate-800 font-mono">{order.invoice_number}</p>
          </div>
          <div>
            <p className="text-xs text-slate-500">Payment Status</p>
            <span className={`text-xs font-bold px-2.5 py-0.5 rounded-full uppercase ${
              isPaid ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'
            }`}>
              {order.payment_status}
            </span>
          </div>
          <div>
            <p className="text-xs text-slate-500">Total Amount</p>
            <p className="text-base font-black text-slate-900">₹{Number(order.grand_total).toLocaleString('en-IN')}</p>
          </div>
        </div>

        <div className="text-xs text-slate-600">
          <p className="font-bold text-slate-800 mb-1">Delivering to:</p>
          <p>{order.shipping_full_name} • {order.shipping_phone}</p>
          <p>{order.shipping_street_address}, {order.shipping_city}, {order.shipping_state} - {order.shipping_postal_code}</p>
        </div>

        {order.items && order.items.length > 0 && (
          <div className="pt-3 border-t border-slate-100 space-y-2">
            <p className="text-xs font-bold text-slate-800">Items Ordered:</p>
            {order.items.map((it) => (
              <div key={it.id} className="flex justify-between text-xs py-1">
                <span>{it.quantity}x {it.product_name}</span>
                <span className="font-bold">₹{Number(it.item_total).toLocaleString('en-IN')}</span>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="flex flex-wrap gap-4 justify-center">
        <Link to="/orders" className="px-6 py-3 bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] font-black rounded-xl text-xs flex items-center gap-2 shadow-md transition">
          <Package className="w-4 h-4" />
          <span>View My Orders &amp; Invoices</span>
        </Link>
        <Link to="/" className="px-6 py-3 bg-slate-900 hover:bg-black text-white font-bold rounded-xl text-xs flex items-center gap-2 transition">
          <Home className="w-4 h-4" />
          <span>Back to TechBazaar Store</span>
        </Link>
      </div>
    </div>
  );
};

export default OrderSuccessPage;
