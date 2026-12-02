import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, AlertCircle, Eye, EyeOff } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const RegisterPage = () => {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    phone: '',
    password: '',
  });
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setErrorMsg('');
    setLoading(true);
    try {
      await register(formData);
      navigate('/');
    } catch (err) {
      const errData = err.response?.data;
      if (errData && typeof errData === 'object') {
        const firstKey = Object.keys(errData)[0];
        const msg = Array.isArray(errData[firstKey]) ? errData[firstKey][0] : errData[firstKey];
        setErrorMsg(`${firstKey}: ${msg}`);
      } else {
        setErrorMsg('Registration failed. Please check your details.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto px-4 py-12">
      <div className="bg-white rounded-3xl border border-slate-200 p-8 shadow-xl space-y-6">
        <div className="text-center space-y-2">
          <Link to="/" className="inline-block">
            <img
              src="/logo.png"
              alt="TechBazaar"
              className="h-14 w-auto object-contain mx-auto"
              onError={(e) => { e.target.src = '/logo-transparent.png'; }}
            />
          </Link>
          <h1 className="text-2xl font-black text-slate-900">Create Account</h1>
          <p className="text-xs text-slate-500">Join TechBazaar for genuine electronics, express delivery, and order tracking</p>
        </div>

        {errorMsg && (
          <div role="alert" aria-live="polite" className="p-3 bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold rounded-xl flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-rose-600 flex-shrink-0" aria-hidden="true" />
            <span>{errorMsg}</span>
          </div>
        )}

        <form onSubmit={handleRegister} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label htmlFor="reg-fname" className="block text-xs font-semibold text-slate-700 mb-1">First Name <span aria-hidden="true">*</span></label>
              <input
                id="reg-fname"
                type="text"
                name="first_name"
                autoComplete="given-name"
                required
                value={formData.first_name}
                onChange={handleChange}
                placeholder="Aarav"
                className="w-full text-sm p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
              />
            </div>
            <div>
              <label htmlFor="reg-lname" className="block text-xs font-semibold text-slate-700 mb-1">Last Name</label>
              <input
                id="reg-lname"
                type="text"
                name="last_name"
                autoComplete="family-name"
                value={formData.last_name}
                onChange={handleChange}
                placeholder="Sharma"
                className="w-full text-sm p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
              />
            </div>
          </div>

          <div>
            <label htmlFor="reg-username" className="block text-xs font-semibold text-slate-700 mb-1">Username <span aria-hidden="true">*</span></label>
            <input
              id="reg-username"
              type="text"
              name="username"
              autoComplete="username"
              autoCorrect="off"
              autoCapitalize="none"
              spellCheck={false}
              required
              value={formData.username}
              onChange={handleChange}
              placeholder="aarav.sharma"
              className="w-full text-sm p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
            />
          </div>

          <div>
            <label htmlFor="reg-email" className="block text-xs font-semibold text-slate-700 mb-1">Email Address <span aria-hidden="true">*</span></label>
            <input
              id="reg-email"
              type="email"
              name="email"
              autoComplete="email"
              required
              value={formData.email}
              onChange={handleChange}
              placeholder="aarav@example.com"
              className="w-full text-sm p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
            />
          </div>

          <div>
            <label htmlFor="reg-phone" className="block text-xs font-semibold text-slate-700 mb-1">Mobile Phone</label>
            <input
              id="reg-phone"
              type="tel"
              name="phone"
              autoComplete="tel"
              value={formData.phone}
              onChange={handleChange}
              placeholder="+91 9876543210"
              className="w-full text-sm p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
            />
          </div>

          <div>
            <label htmlFor="reg-password" className="block text-xs font-semibold text-slate-700 mb-1">Password <span aria-hidden="true">*</span></label>
            <div className="relative">
              <input
                id="reg-password"
                type={showPassword ? 'text' : 'password'}
                name="password"
                autoComplete="new-password"
                required
                minLength={6}
                value={formData.password}
                onChange={handleChange}
                placeholder="Minimum 6 characters"
                className="w-full text-sm p-2.5 pr-10 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                aria-pressed={showPassword}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
                className="absolute right-2.5 top-2.5 p-1 text-slate-500 hover:text-slate-800"
              >
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3.5 bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] font-black rounded-xl text-xs uppercase tracking-wider shadow-lg shadow-[#FFBE00]/25 transition flex items-center justify-center space-x-2 mt-3"
          >
            <span>{loading ? 'Creating Account...' : 'Create Account'}</span>
            <ArrowRight className="w-4 h-4" aria-hidden="true" />
          </button>
        </form>

        <div className="text-center text-xs text-slate-500">
          Already have an account?{' '}
          <Link to="/login" className="font-bold text-[#B48200] hover:underline">
            Sign in here
          </Link>
        </div>
      </div>
    </div>
  );
};

export default RegisterPage;
