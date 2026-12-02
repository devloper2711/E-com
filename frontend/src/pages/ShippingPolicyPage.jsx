import React from 'react';
import { Truck, Clock, ShieldCheck, MapPin } from 'lucide-react';

const ShippingPolicyPage = () => {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8">
      <div className="border-b border-slate-200 pb-6 space-y-2">
        <span className="text-[11px] font-black uppercase tracking-wider text-black bg-[#FFBE00] px-3 py-1 rounded-full">
          Fulfillment Logistics
        </span>
        <h1 className="text-3xl font-black text-slate-900 tracking-tight">Shipping & Delivery Policy</h1>
        <p className="text-xs text-slate-500">Fast, insured express shipping across 20,000+ PIN codes in India</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2">
          <Truck className="w-6 h-6 text-[#E5A800]" />
          <h4 className="font-bold text-slate-900 text-sm">Free Express Shipping</h4>
          <p className="text-xs text-slate-500">Complimentary on all orders over ₹499 across all serviceable Indian pincodes.</p>
        </div>
        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2">
          <Clock className="w-6 h-6 text-[#E5A800]" />
          <h4 className="font-bold text-slate-900 text-sm">2-5 Business Days</h4>
          <p className="text-xs text-slate-500">Metro hubs: 2-3 days. Tier-2 & Tier-3 cities: 3-5 business days.</p>
        </div>
        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2">
          <ShieldCheck className="w-6 h-6 text-[#E5A800]" />
          <h4 className="font-bold text-slate-900 text-sm">Tamper-Proof Packaging</h4>
          <p className="text-xs text-slate-500">Reinforced packaging with security holographic seal and transit insurance.</p>
        </div>
      </div>

      <div className="prose prose-slate max-w-none text-xs sm:text-sm text-slate-700 leading-relaxed space-y-6">
        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">1. Order Processing Time</h2>
          <p>
            All verified orders placed Monday through Saturday before 3:00 PM IST are packed and handed over to our primary logistics partners (BlueDart Express and Delhivery) on the same business day. Orders placed after 3:00 PM or on Sundays/Public Holidays are dispatched on the next operational business day.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">2. Shipment Tracking & Notifications</h2>
          <p>
            Upon courier pickup, a unique Airway Bill (AWB) tracking number is generated. You will immediately receive a confirmation SMS and email containing your live tracking link. You can also monitor your delivery journey in real time from your <strong>My Orders</strong> portal.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">3. Cash on Delivery (COD)</h2>
          <p>
            COD is available on thousands of electronics items up to ₹20,000 per order across major Indian PIN codes. Please have the exact invoice amount ready at the time of delivery. A standard nominal handling fee of ₹49 applies to COD orders below ₹999.
          </p>
        </section>
      </div>
    </div>
  );
};

export default ShippingPolicyPage;
