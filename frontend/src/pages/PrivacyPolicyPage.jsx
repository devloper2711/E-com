import React from 'react';
import { ShieldCheck, Lock, Eye, FileText } from 'lucide-react';

const PrivacyPolicyPage = () => {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8">
      <div className="border-b border-slate-200 pb-6 space-y-2">
        <span className="text-[11px] font-black uppercase tracking-wider text-black bg-[#FFBE00] px-3 py-1 rounded-full">
          Legal & Compliance
        </span>
        <h1 className="text-3xl font-black text-slate-900 tracking-tight">Privacy Policy</h1>
        <p className="text-xs text-slate-500">Effective Date: January 1, 2026 | Last Updated: November 2026</p>
      </div>

      <div className="prose prose-slate max-w-none text-xs sm:text-sm text-slate-700 leading-relaxed space-y-6">
        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">1. Overview and Commitment</h2>
          <p>
            TechBazaar Retail Private Limited ("TechBazaar", "we", "us", or "our") respects your personal privacy and is committed to protecting your personal data in full compliance with the Information Technology Act, 2000, and the Digital Personal Data Protection Act, 2023 of India.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">2. Information We Collect</h2>
          <p>When you visit, register, or place an order on TechBazaar, we collect:</p>
          <ul className="list-disc pl-5 space-y-1">
            <li><strong>Identity & Contact Details:</strong> Full name, phone number, email address, shipping and billing addresses.</li>
            <li><strong>Transaction & Invoicing Data:</strong> Products ordered, payment status, GST details (if corporate purchase), and delivery notes.</li>
            <li><strong>Device & Usage Data:</strong> IP address, browser type, cookies, and page navigation history to optimize our storefront performance.</li>
          </ul>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">3. Payment Information Security</h2>
          <p>
            TechBazaar does <strong>never store or capture</strong> sensitive financial information such as credit card numbers, CVV, or UPI PINs. All payment transactions are securely handled through PCI-DSS Level 1 compliant gateway partners (such as Razorpay) via end-to-end 256-bit SSL encryption.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">4. How We Use Your Information</h2>
          <p>We process your data strictly for legitimate commercial purposes:</p>
          <ul className="list-disc pl-5 space-y-1">
            <li>Processing, packing, and dispatching your orders through trusted logistics partners (BlueDart, Delhivery).</li>
            <li>Issuing statutory GST tax invoices and accounting records.</li>
            <li>Delivering real-time SMS and email updates regarding tracking and fulfillment.</li>
            <li>Facilitating authorized brand warranty claims and return requests.</li>
          </ul>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">5. Contact Grievance Officer</h2>
          <p>
            In accordance with Indian Information Technology rules, if you have any questions or complaints regarding data privacy, please write to our designated Grievance Officer at:
          </p>
          <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 font-mono text-xs text-slate-800">
            Email: grievance@techbazaar.in<br />
            Attn: Grievance Officer, TechBazaar Retail Private Limited<br />
            TechBazaar Towers, Koramangala 5th Block, Bengaluru, Karnataka 560095
          </div>
        </section>
      </div>
    </div>
  );
};

export default PrivacyPolicyPage;
