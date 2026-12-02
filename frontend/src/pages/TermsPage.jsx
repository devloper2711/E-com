import React from 'react';

const TermsPage = () => {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8">
      <div className="border-b border-slate-200 pb-6 space-y-2">
        <span className="text-[11px] font-black uppercase tracking-wider text-black bg-[#FFBE00] px-3 py-1 rounded-full">
          Terms of Service
        </span>
        <h1 className="text-3xl font-black text-slate-900 tracking-tight">Terms and Conditions</h1>
        <p className="text-xs text-slate-500">Effective Date: January 1, 2026 | TechBazaar Retail Private Limited</p>
      </div>

      <div className="prose prose-slate max-w-none text-xs sm:text-sm text-slate-700 leading-relaxed space-y-6">
        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">1. Acceptance of Terms</h2>
          <p>
            By accessing, browsing, or making a purchase on the TechBazaar website (techbazaar.in), you acknowledge that you have read, understood, and agree to be bound by these Terms and Conditions and our Privacy Policy.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">2. Authenticity & Warranty</h2>
          <p>
            All consumer electronic products, headphones, earbuds, and accessories sold on TechBazaar are brand new, 100% original, and backed by their respective manufacturer warranties in India. Customers can claim warranty service directly at authorized brand service centers across India using the official TechBazaar GST Tax Invoice provided with every order.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">3. Pricing & Taxes</h2>
          <p>
            All listed prices on TechBazaar are quoted in Indian Rupees (INR) and are inclusive of statutory Goods and Services Tax (GST) as applicable under Indian laws. While we strive for accuracy, in the rare event of a typographical pricing error, TechBazaar reserves the right to cancel affected orders prior to dispatch with an immediate 100% refund.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">4. Orders, Cancellations & Delivery</h2>
          <p>
            Orders placed on the platform are subject to product availability. Customers may cancel an order directly from their account dashboard at any time before courier dispatch. Once an order is handed to the courier partner, cancellation can be requested via our 7-day return process.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="text-base font-black text-slate-900">5. Governing Law and Jurisdiction</h2>
          <p>
            These Terms of Service are governed by and construed in accordance with the laws of the Republic of India. Any disputes arising out of or in connection with transactions on this platform shall be subject to the exclusive jurisdiction of the competent courts in Bengaluru, Karnataka.
          </p>
        </section>
      </div>
    </div>
  );
};

export default TermsPage;
