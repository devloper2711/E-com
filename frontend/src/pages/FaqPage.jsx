import React, { useState } from 'react';
import { ChevronDown, HelpCircle, ShieldCheck, Truck, CreditCard, RotateCcw } from 'lucide-react';

const FaqPage = () => {
  const [openIndex, setOpenIndex] = useState(0);

  const faqs = [
    {
      q: "Are all products sold on TechBazaar 100% genuine and original?",
      a: "Yes, absolutely. TechBazaar partners directly with authorized brand distributors and manufacturers (boAt, Sony, JBL, OnePlus, realme, Noise, Samsung). Every product is brand new, sealed in original manufacturer packaging, and comes with an official warranty valid across all authorized service centers in India.",
      category: "Authenticity & Warranty"
    },
    {
      q: "How can I claim warranty on my audio or electronics purchase?",
      a: "You can visit any authorized brand service center across India with the official TechBazaar GST Tax Invoice that you can download directly from your 'My Orders' portal. The invoice contains the legal HSN codes, serial references, and company GSTIN accepted nationwide.",
      category: "Authenticity & Warranty"
    },
    {
      q: "What payment methods do you support?",
      a: "We support all major Indian digital payment methods via Razorpay: Google Pay, PhonePe, Paytm, BHIM UPI, Visa, MasterCard, RuPay debit & credit cards, Net Banking across 50+ banks, and Cash on Delivery (COD) for eligible PIN codes.",
      category: "Payments"
    },
    {
      q: "How long will it take for my order to be delivered?",
      a: "Standard delivery times are 2-3 business days for major metro hubs (Bengaluru, Delhi NCR, Mumbai, Hyderabad, Chennai, Kolkata) and 3-5 business days for other tier-2 and tier-3 cities across India. You can enter your specific PIN code on any product page to see the exact delivery estimate.",
      category: "Shipping & Delivery"
    },
    {
      q: "What is your return and refund policy?",
      a: "We offer a 7-day hassle-free replacement or refund guarantee on all products that arrive physically damaged, defective, or dead-on-arrival. Simply submit a return request from your 'My Orders' portal, and our courier will pick up the item from your doorstep for free.",
      category: "Returns & Refunds"
    },
    {
      q: "Can I cancel my order if I change my mind?",
      a: "Yes! You can cancel your order directly with one click from 'My Orders' anytime before the package is handed over to our courier partner. If prepaid, your payment will be refunded immediately to your original payment method.",
      category: "Orders & Cancellation"
    }
  ];

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-10">
      <div className="text-center max-w-2xl mx-auto space-y-3">
        <span className="text-[11px] font-black uppercase tracking-wider text-black bg-[#FFBE00] px-3 py-1 rounded-full">
          Customer Help Center
        </span>
        <h1 className="text-3xl font-black text-slate-900 tracking-tight">Frequently Asked Questions</h1>
        <p className="text-xs sm:text-sm text-slate-500">
          Everything you need to know about shopping, warranties, delivery, and payments on TechBazaar.
        </p>
      </div>

      <div className="space-y-3">
        {faqs.map((faq, idx) => (
          <div
            key={idx}
            className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm transition"
          >
            <button
              onClick={() => setOpenIndex(openIndex === idx ? -1 : idx)}
              className="w-full text-left p-5 flex justify-between items-center gap-4 hover:bg-slate-50"
            >
              <div className="flex items-center gap-3">
                <span className="text-xs font-bold text-slate-400 font-mono">0{idx + 1}</span>
                <span className="text-sm font-bold text-slate-900">{faq.q}</span>
              </div>
              <ChevronDown
                className={`w-5 h-5 text-slate-400 transition-transform ${openIndex === idx ? 'rotate-180 text-[#FFBE00]' : ''}`}
              />
            </button>
            {openIndex === idx && (
              <div className="px-5 pb-5 pt-1 text-xs text-slate-600 leading-relaxed border-t border-slate-100 bg-slate-50/50">
                {faq.a}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

export default FaqPage;
