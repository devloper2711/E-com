import React from 'react';
import { RefreshCw, CheckCircle2, AlertCircle } from 'lucide-react';

const ReturnsPolicyPage = () => {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8">
      <div className="border-b border-slate-200 pb-6 space-y-2">
        <span className="text-[11px] font-black uppercase tracking-wider text-black bg-[#FFBE00] px-3 py-1 rounded-full">
          Customer Protection
        </span>
        <h1 className="text-3xl font-black text-slate-900 tracking-tight">Returns & Refund Policy</h1>
        <p className="text-xs text-slate-500">Hassle-free 7-day replacement & refund window for verified orders</p>
      </div>

      <div className="bg-amber-50 border border-amber-200 p-5 rounded-2xl flex items-start gap-3 text-xs text-amber-900">
        <AlertCircle className="w-5 h-5 text-amber-700 flex-shrink-0 mt-0.5" />
        <div>
          <h4 className="font-bold text-sm text-amber-900">7-Day Replacement Guarantee</h4>
          <p className="mt-1 leading-relaxed">
            If you receive an electronic item that is physically damaged in transit, defective, dead-on-arrival (DOA), or significantly different from description, you are eligible for an instant free replacement or 100% refund within 7 days of delivery.
          </p>
        </div>
      </div>

      <div className="prose prose-slate max-w-none text-xs sm:text-sm text-slate-700 leading-relaxed space-y-6">
        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">1. How to Initiate a Return</h2>
          <ol className="list-decimal pl-5 space-y-1">
            <li>Log in to your TechBazaar account and navigate to <strong>My Orders</strong>.</li>
            <li>Locate your delivered order and click the <strong>Request Return</strong> button.</li>
            <li>Select the reason for return (e.g., sound distortion, charging issue, damaged box) and upload a short description or photo if requested.</li>
            <li>Our operations team will review and approve the return request within 24 hours.</li>
          </ol>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">2. Free Doorstep Reverse Pickup</h2>
          <p>
            Once approved, a reverse pickup will be scheduled automatically via BlueDart or Delhivery. The pickup courier executive will verify the product in its original brand box with all bundled accessories (charging cable, ear tips, warranty cards) and issue a physical acknowledgement receipt.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">3. Refund Processing Timelines</h2>
          <p>
            Refunds are credited immediately upon package arrival at our warehouse inspection facility:
          </p>
          <ul className="list-disc pl-5 space-y-1">
            <li><strong>Prepaid Orders (UPI / NetBanking / Cards):</strong> Refund is returned to the original source bank account within 2-4 business days via Razorpay.</li>
            <li><strong>Cash on Delivery (COD) Orders:</strong> Refund is initiated via instant UPI transfer or direct NEFT bank transfer as preferred by the customer.</li>
          </ul>
        </section>
      </div>
    </div>
  );
};

export default ReturnsPolicyPage;
