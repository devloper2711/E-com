import React, { useState } from 'react';
import { Mail, Phone, MapPin, Clock, Send, CheckCircle2, MessageSquare } from 'lucide-react';

const ContactPage = () => {
  const [form, setForm] = useState({ name: '', email: '', phone: '', subject: 'Order Inquiry', message: '' });
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    setSubmitted(true);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-12">
      <div className="text-center max-w-2xl mx-auto space-y-3">
        <span className="text-[11px] font-black uppercase tracking-wider text-black bg-[#FFBE00] px-3 py-1 rounded-full">
          Get In Touch
        </span>
        <h1 className="text-3xl font-black text-slate-900 tracking-tight">
          We’re Here to Help You Hear Better
        </h1>
        <p className="text-xs sm:text-sm text-slate-500">
          Have questions about an order, product compatibility, or warranty claims? Our support engineers are ready to assist.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Contact Info Cards */}
        <div className="space-y-4">
          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex items-start gap-4">
            <div className="p-3 bg-[#FFBE00]/10 border border-[#FFBE00]/30 rounded-xl text-[#0B0B0C] flex-shrink-0">
              <Phone className="w-5 h-5 text-[#E5A800]" />
            </div>
            <div className="text-xs space-y-1">
              <h4 className="font-bold text-slate-900 text-sm">Customer Support Helpline</h4>
              <p className="text-slate-600 font-medium">+91 80 4912 7000</p>
              <p className="text-[11px] text-slate-400">Toll-free across India • Mon - Sat, 9 AM - 7 PM IST</p>
            </div>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex items-start gap-4">
            <div className="p-3 bg-[#FFBE00]/10 border border-[#FFBE00]/30 rounded-xl text-[#0B0B0C] flex-shrink-0">
              <Mail className="w-5 h-5 text-[#E5A800]" />
            </div>
            <div className="text-xs space-y-1">
              <h4 className="font-bold text-slate-900 text-sm">Email Inquiries</h4>
              <p className="text-slate-600 font-medium">support@techbazaar.in</p>
              <p className="text-slate-600 font-medium">orders@techbazaar.in</p>
              <p className="text-[11px] text-slate-400">Average response time: Under 4 business hours</p>
            </div>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex items-start gap-4">
            <div className="p-3 bg-[#FFBE00]/10 border border-[#FFBE00]/30 rounded-xl text-[#0B0B0C] flex-shrink-0">
              <MapPin className="w-5 h-5 text-[#E5A800]" />
            </div>
            <div className="text-xs space-y-1">
              <h4 className="font-bold text-slate-900 text-sm">Operational Headquarters</h4>
              <p className="text-slate-600">
                TechBazaar Retail Private Limited<br />
                TechBazaar Towers, Koramangala 5th Block<br />
                Bengaluru, Karnataka 560095, India
              </p>
            </div>
          </div>
        </div>

        {/* Contact Form */}
        <div className="lg:col-span-2 bg-white p-8 rounded-3xl border border-slate-200 shadow-sm">
          {submitted ? (
            <div className="text-center py-12 space-y-4">
              <CheckCircle2 className="w-16 h-16 text-emerald-500 mx-auto" />
              <h3 className="text-xl font-black text-slate-900">Message Received!</h3>
              <p className="text-xs text-slate-600 max-w-md mx-auto">
                Thank you for contacting TechBazaar. A support ticket has been created and our team will get back to you at <strong>{form.email}</strong> shortly.
              </p>
              <button
                onClick={() => { setSubmitted(false); setForm({ name: '', email: '', phone: '', subject: 'Order Inquiry', message: '' }); }}
                className="px-5 py-2 bg-slate-900 text-white rounded-xl text-xs font-bold"
              >
                Send Another Message
              </button>
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-4">
              <h3 className="text-base font-black text-slate-900 flex items-center gap-2">
                <MessageSquare className="w-4 h-4 text-[#FFBE00]" />
                <span>Send Us a Direct Message</span>
              </h3>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1">Your Full Name</label>
                  <input
                    type="text"
                    required
                    value={form.name}
                    onChange={(e) => setForm({ ...form, name: e.target.value })}
                    placeholder="e.g., Rajesh Kumar"
                    className="w-full text-xs p-3 border border-slate-200 rounded-xl outline-none focus:border-[#FFBE00]"
                  />
                </div>
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1">Email Address</label>
                  <input
                    type="email"
                    required
                    value={form.email}
                    onChange={(e) => setForm({ ...form, email: e.target.value })}
                    placeholder="rajesh@example.com"
                    className="w-full text-xs p-3 border border-slate-200 rounded-xl outline-none focus:border-[#FFBE00]"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1">Phone Number (Optional)</label>
                  <input
                    type="tel"
                    value={form.phone}
                    onChange={(e) => setForm({ ...form, phone: e.target.value })}
                    placeholder="+91 98765 43210"
                    className="w-full text-xs p-3 border border-slate-200 rounded-xl outline-none focus:border-[#FFBE00]"
                  />
                </div>
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1">Inquiry Category</label>
                  <select
                    value={form.subject}
                    onChange={(e) => setForm({ ...form, subject: e.target.value })}
                    className="w-full text-xs p-3 border border-slate-200 rounded-xl outline-none bg-white focus:border-[#FFBE00]"
                  >
                    <option value="Order Inquiry">Order Inquiry & Tracking</option>
                    <option value="Product Technical Support">Product Technical Support</option>
                    <option value="Warranty Claim">Brand Warranty Claim</option>
                    <option value="Return or Refund">Return or Refund Request</option>
                    <option value="Corporate Bulk Sourcing">Corporate Bulk Sourcing</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Your Message</label>
                <textarea
                  rows="4"
                  required
                  value={form.message}
                  onChange={(e) => setForm({ ...form, message: e.target.value })}
                  placeholder="Please describe your query in detail. Include your Order Number if applicable..."
                  className="w-full text-xs p-3 border border-slate-200 rounded-xl outline-none focus:border-[#FFBE00]"
                ></textarea>
              </div>

              <button
                type="submit"
                className="px-6 py-3 bg-[#FFBE00] hover:bg-[#E5A800] text-slate-900 rounded-xl text-xs font-black shadow-md flex items-center gap-2 transition"
              >
                <Send className="w-4 h-4" />
                <span>Submit Ticket</span>
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  );
};

export default ContactPage;
