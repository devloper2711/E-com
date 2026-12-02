import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { ShieldCheck, Truck, RefreshCw, Lock, Mail, Phone, MapPin, CheckCircle2, AlertCircle } from 'lucide-react';
import api from '../api/axios';

const Footer = () => {
  const [subscribed, setSubscribed] = useState(false);
  const [subError, setSubError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [email, setEmail] = useState('');
  const [settings, setSettings] = useState(null);

  useEffect(() => {
    api.get('dashboard/settings/')
      .then((res) => setSettings(res.data))
      .catch(() => {});
  }, []);

  const handleSubscribe = async (e) => {
    e.preventDefault();
    if (!email.trim()) return;
    setSubmitting(true);
    setSubError('');
    try {
      await api.post('dashboard/newsletter/', { email: email.trim() });
      setSubscribed(true);
      setEmail('');
    } catch (err) {
      setSubError(err.response?.data?.error || 'Could not subscribe right now.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <footer className="bg-[#0B0B0C] text-slate-300 pt-12 pb-8 border-t border-slate-800">
      {/* Trust features row */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-10 border-b border-slate-800">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6 text-center md:text-left">
          <div className="flex items-center space-x-3">
            <div className="p-3 rounded-xl bg-[#FFBE00]/10 text-[#FFBE00] border border-[#FFBE00]/20">
              <Truck className="w-6 h-6" aria-hidden="true" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">Free Express Shipping</h4>
              <p className="text-xs text-slate-400">On orders over ₹{settings?.free_shipping_threshold ? Number(settings.free_shipping_threshold).toLocaleString('en-IN') : '499'}</p>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            <div className="p-3 rounded-xl bg-[#FFBE00]/10 text-[#FFBE00] border border-[#FFBE00]/20">
              <ShieldCheck className="w-6 h-6" aria-hidden="true" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">100% Genuine Brand Warranty</h4>
              <p className="text-xs text-slate-400">Official manufacturer warranty included</p>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            <div className="p-3 rounded-xl bg-[#FFBE00]/10 text-[#FFBE00] border border-[#FFBE00]/20">
              <RefreshCw className="w-6 h-6" aria-hidden="true" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">{settings?.return_window_days || 7} Days Easy Returns</h4>
              <p className="text-xs text-slate-400">Hassle-free replacement &amp; refund policy</p>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            <div className="p-3 rounded-xl bg-[#FFBE00]/10 text-[#FFBE00] border border-[#FFBE00]/20">
              <Lock className="w-6 h-6" aria-hidden="true" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">Protected Checkout</h4>
              <p className="text-xs text-slate-400">Server-validated totals &amp; GST billing</p>
            </div>
          </div>
        </div>
      </div>

      {/* Main footer links & newsletter */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 grid grid-cols-1 md:grid-cols-6 gap-8">
        <div className="md:col-span-2 space-y-4">
          <Link to="/" className="inline-block">
            <img
              src="/logo-transparent.png"
              alt={settings?.site_name || 'TechBazaar'}
              loading="lazy"
              className="h-11 w-auto object-contain bg-white/5 p-1 rounded"
              onError={(e) => {
                e.target.onerror = null;
                e.target.src = '/logo.png';
              }}
            />
          </Link>
          <p className="text-xs text-slate-400 leading-relaxed max-w-sm">
            {settings?.site_name || 'TechBazaar'} is India&apos;s destination for genuine consumer electronics, wireless earbuds, neckbands, noise-cancelling headphones, Bluetooth speakers, and smart audio accessories.
          </p>
          <div className="text-xs text-slate-400 space-y-1.5 pt-1">
            <p className="flex items-center gap-2 text-slate-300">
              <MapPin className="w-4 h-4 text-[#FFBE00] flex-shrink-0" aria-hidden="true" />
              <span>{settings?.business_address || 'TechBazaar Towers, Koramangala 5th Block, Bengaluru, Karnataka 560095'}</span>
            </p>
            <p className="flex items-center gap-2 text-slate-300">
              <Mail className="w-4 h-4 text-[#FFBE00] flex-shrink-0" aria-hidden="true" />
              <span>{settings?.contact_email || 'support@techbazaar.in'}</span>
            </p>
            <p className="flex items-center gap-2 text-slate-300">
              <Phone className="w-4 h-4 text-[#FFBE00] flex-shrink-0" aria-hidden="true" />
              <span>{settings?.contact_phone || '+91 80 4912 7000'}</span>
            </p>
            <p className="text-[11px] text-slate-400 pt-1 font-mono">
              GSTIN: {settings?.gstin || '29AABCT1337M1Z5'}
            </p>
          </div>
          <div className="flex items-center space-x-3 pt-1 text-xs">
            {settings?.social_facebook && <a href={settings.social_facebook} target="_blank" rel="noreferrer" className="text-slate-400 hover:text-[#FFBE00]">Facebook</a>}
            {settings?.social_instagram && <a href={settings.social_instagram} target="_blank" rel="noreferrer" className="text-slate-400 hover:text-[#FFBE00]">Instagram</a>}
            {settings?.social_twitter && <a href={settings.social_twitter} target="_blank" rel="noreferrer" className="text-slate-400 hover:text-[#FFBE00]">X / Twitter</a>}
            {settings?.social_youtube && <a href={settings.social_youtube} target="_blank" rel="noreferrer" className="text-slate-400 hover:text-[#FFBE00]">YouTube</a>}
          </div>
        </div>

        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-[#FFBE00] mb-3">Categories</h4>
          <ul className="space-y-2 text-xs">
            <li><Link to="/products?category=tws-earbuds" className="hover:text-[#FFBE00] transition-colors">TWS Earbuds</Link></li>
            <li><Link to="/products?category=bluetooth-neckbands" className="hover:text-[#FFBE00] transition-colors">Bluetooth Neckbands</Link></li>
            <li><Link to="/products?category=wireless-headphones" className="hover:text-[#FFBE00] transition-colors">Wireless Headphones</Link></li>
            <li><Link to="/products?category=bluetooth-speakers" className="hover:text-[#FFBE00] transition-colors">Bluetooth Speakers</Link></li>
            <li><Link to="/products?category=charging-accessories" className="hover:text-[#FFBE00] transition-colors">Power &amp; Charging</Link></li>
            <li><Link to="/products?category=audio-accessories" className="hover:text-[#FFBE00] transition-colors">Audio Accessories</Link></li>
            <li className="pt-1"><Link to="/categories" className="text-[#FFBE00] hover:underline font-bold">All Categories →</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-[#FFBE00] mb-3">Top Brands</h4>
          <ul className="space-y-2 text-xs">
            <li><Link to="/products?brand=boat" className="hover:text-[#FFBE00] transition-colors">boAt</Link></li>
            <li><Link to="/products?brand=sony" className="hover:text-[#FFBE00] transition-colors">Sony</Link></li>
            <li><Link to="/products?brand=jbl" className="hover:text-[#FFBE00] transition-colors">JBL</Link></li>
            <li><Link to="/products?brand=oneplus" className="hover:text-[#FFBE00] transition-colors">OnePlus</Link></li>
            <li><Link to="/products?brand=realme" className="hover:text-[#FFBE00] transition-colors">realme</Link></li>
            <li><Link to="/products?brand=noise" className="hover:text-[#FFBE00] transition-colors">Noise</Link></li>
            <li className="pt-1"><Link to="/brands" className="text-[#FFBE00] hover:underline font-bold">All Brands →</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-[#FFBE00] mb-3">Help &amp; Policies</h4>
          <ul className="space-y-2 text-xs">
            <li><Link to="/about" className="hover:text-[#FFBE00] transition-colors">About Us</Link></li>
            <li><Link to="/contact" className="hover:text-[#FFBE00] transition-colors">Contact Support</Link></li>
            <li><Link to="/faq" className="hover:text-[#FFBE00] transition-colors">FAQs &amp; Help</Link></li>
            <li><Link to="/shipping-policy" className="hover:text-[#FFBE00] transition-colors">Shipping Policy</Link></li>
            <li><Link to="/returns-policy" className="hover:text-[#FFBE00] transition-colors">Returns &amp; Refunds</Link></li>
            <li><Link to="/privacy-policy" className="hover:text-[#FFBE00] transition-colors">Privacy Policy</Link></li>
            <li><Link to="/terms" className="hover:text-[#FFBE00] transition-colors">Terms of Service</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-[#FFBE00] mb-3">Stay Updated</h4>
          <p className="text-xs text-slate-400 mb-3">Subscribe for exclusive flash sales, new product drops &amp; coupons.</p>
          {subscribed ? (
            <div role="status" className="bg-emerald-900/40 border border-emerald-600/40 text-emerald-300 p-2.5 rounded-lg text-xs flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0" aria-hidden="true" />
              <span>Subscribed! We&apos;ll notify you about upcoming deals.</span>
            </div>
          ) : (
            <form onSubmit={handleSubscribe} className="space-y-2">
              <label htmlFor="newsletter-email" className="sr-only">Email address for newsletter</label>
              <div className="flex">
                <input
                  id="newsletter-email"
                  type="email"
                  name="email"
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="Enter your email"
                  required
                  className="bg-slate-800 text-xs text-white px-3 py-2 rounded-l-lg outline-none focus:ring-1 focus:ring-[#FFBE00] w-full border border-slate-700"
                />
                <button
                  type="submit"
                  disabled={submitting}
                  className="bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] px-3.5 py-2 rounded-r-lg text-xs font-bold transition-colors disabled:opacity-60"
                >
                  {submitting ? '...' : 'Join'}
                </button>
              </div>
              {subError && (
                <p role="alert" className="text-[11px] text-rose-400 flex items-center gap-1">
                  <AlertCircle className="w-3 h-3" aria-hidden="true" /> {subError}
                </p>
              )}
            </form>
          )}
          <div className="mt-4 pt-3 border-t border-slate-800 text-[11px] text-slate-400 space-x-2">
            <Link to="/login" className="hover:text-white">Sign In</Link> •
            <Link to="/orders" className="hover:text-white">Track Order</Link> •
            <Link to="/profile" className="hover:text-white">My Account</Link>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-6 border-t border-slate-800 flex flex-col md:flex-row items-center justify-between text-xs text-slate-400 gap-4">
        <p>© 2026 {settings?.company_legal_name || 'TechBazaar Retail Private Limited'}. All rights reserved.</p>
        <div className="flex items-center space-x-4 text-xs text-slate-400">
          <Link to="/products" className="hover:text-white">All Products</Link>
          <span>•</span>
          <span>Verified GST Billing</span>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
