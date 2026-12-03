import React from 'react';
import { Link } from 'react-router-dom';
import { ShieldCheck, Award, Truck, Headphones, Users, Building, ArrowRight, CheckCircle2 } from 'lucide-react';

const AboutPage = () => {
  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-16">
      {/* Hero Section */}
      <div className="text-center max-w-3xl mx-auto space-y-4">
        <span className="text-[11px] font-black uppercase tracking-wider text-black bg-[#FFBE00] px-3 py-1 rounded-full">
          About TechBazaar
        </span>
        <h1 className="text-3xl sm:text-4xl font-black text-slate-900 tracking-tight">
          India's Premier Destination for Premium Audio & Electronics
        </h1>
        <p className="text-sm sm:text-base text-slate-600 leading-relaxed">
          Founded with a passion for high-fidelity acoustics and cutting-edge mobile tech, TechBazaar brings genuine electronics from world-renowned brands right to your doorstep.
        </p>
      </div>

      {/* Brand Values Banner */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-8 rounded-3xl border border-slate-200 shadow-sm space-y-3">
          <div className="w-12 h-12 rounded-2xl bg-[#FFBE00]/10 border border-[#FFBE00]/30 text-slate-900 flex items-center justify-center">
            <Award className="w-6 h-6 text-[#E5A800]" />
          </div>
          <h3 className="text-lg font-bold text-slate-900">100% Genuine Products</h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Every product in our catalog is procured directly from authorized brand distributors and manufacturers with verifiable serial numbers and official warranties.
          </p>
        </div>

        <div className="bg-white p-8 rounded-3xl border border-slate-200 shadow-sm space-y-3">
          <div className="w-12 h-12 rounded-2xl bg-[#FFBE00]/10 border border-[#FFBE00]/30 text-slate-900 flex items-center justify-center">
            <Truck className="w-6 h-6 text-[#E5A800]" />
          </div>
          <h3 className="text-lg font-bold text-slate-900">Express Pan-India Logistics</h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Partnered with top-tier courier networks including BlueDart and Delhivery to ensure guaranteed next-day dispatch and safe delivery across 20,000+ PIN codes.
          </p>
        </div>

        <div className="bg-white p-8 rounded-3xl border border-slate-200 shadow-sm space-y-3">
          <div className="w-12 h-12 rounded-2xl bg-[#FFBE00]/10 border border-[#FFBE00]/30 text-slate-900 flex items-center justify-center">
            <ShieldCheck className="w-6 h-6 text-[#E5A800]" />
          </div>
          <h3 className="text-lg font-bold text-slate-900">Compliant & Secure Commerce</h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Full compliance with Indian GST regulations, automated tax invoicing with HSN breakdowns, and Cash on Delivery support with server-validated order totals.
          </p>
        </div>
      </div>

      {/* Company Mission & Milestones */}
      <div className="bg-slate-900 text-white rounded-3xl p-8 sm:p-12 grid grid-cols-1 lg:grid-cols-2 gap-8 items-center">
        <div className="space-y-4">
          <span className="text-xs font-bold text-[#FFBE00] uppercase tracking-wider">Our Commitment</span>
          <h2 className="text-2xl sm:text-3xl font-black">Empowering Indian Consumers with Authentic Technology</h2>
          <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
            In an online market flooded with counterfeits and grey-market electronics, TechBazaar stands as a beacon of authenticity. We believe that whether you're buying a pair of budget daily earbuds or reference-grade studio monitors, you deserve genuine hardware, uncompromised battery life, and complete manufacturer support.
          </p>
          <div className="grid grid-cols-2 gap-4 pt-4">
            <div className="bg-white/5 border border-white/10 p-4 rounded-2xl">
              <span className="text-2xl sm:text-3xl font-black text-[#FFBE00]">50K+</span>
              <p className="text-xs text-slate-400 mt-1">Satisfied Sound Lovers</p>
            </div>
            <div className="bg-white/5 border border-white/10 p-4 rounded-2xl">
              <span className="text-2xl sm:text-3xl font-black text-[#FFBE00]">100%</span>
              <p className="text-xs text-slate-400 mt-1">Authorized Brand Sourcing</p>
            </div>
          </div>
        </div>

        <div className="bg-white/5 border border-white/10 rounded-2xl p-6 sm:p-8 space-y-4">
          <h3 className="text-lg font-bold text-white flex items-center gap-2">
            <Building className="w-5 h-5 text-[#FFBE00]" />
            <span>Corporate Headquarters</span>
          </h3>
          <div className="text-xs text-slate-300 space-y-2">
            <p><strong>Entity:</strong> TechBazaar Retail Private Limited</p>
            <p><strong>Corporate Identity (CIN):</strong> U72900KA2026PTC188200</p>
            <p><strong>GSTIN:</strong> 29AABCT1337M1Z5</p>
            <p><strong>Registered Address:</strong> TechBazaar Towers, 4th Floor, Koramangala 5th Block, Bengaluru, Karnataka 560095</p>
            <p><strong>Contact Desk:</strong> support@techbazaar.in | +91 80 4912 7000</p>
          </div>
          <div className="pt-2">
            <Link
              to="/products"
              className="inline-flex items-center gap-2 px-5 py-2.5 bg-[#FFBE00] hover:bg-[#E5A800] text-slate-900 rounded-xl text-xs font-black shadow-md transition"
            >
              <span>Explore Our Product Catalog</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AboutPage;
