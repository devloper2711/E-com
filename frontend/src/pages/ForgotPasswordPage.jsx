import React, { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Mail, ArrowLeft, CheckCircle2, AlertCircle } from 'lucide-react';
import api from '../api/axios';

const ForgotPasswordPage = () => {
  const [searchParams] = useSearchParams();
  const uid = searchParams.get('uid');
  const token = searchParams.get('token');

  const [email, setEmail] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [statusMsg, setStatusMsg] = useState('');
  const [errorMsg, setErrorMsg] = useState('');
  const [loading, setLoading] = useState(false);

  const handleRequestReset = async (e) => {
    e.preventDefault();
    setLoading(true);
    setErrorMsg('');
    setStatusMsg('');
    try {
      const res = await api.post('accounts/password-reset/', { email });
      setStatusMsg(res.data.message);
    } catch (err) {
      setErrorMsg(err.response?.data?.error || 'Unable to process password reset request.');
    } finally {
      setLoading(false);
    }
  };

  const handleConfirmReset = async (e) => {
    e.preventDefault();
    setLoading(true);
    setErrorMsg('');
    setStatusMsg('');
    try {
      const res = await api.post('accounts/password-reset/confirm/', {
        uid,
        token,
        new_password: newPassword,
      });
      setStatusMsg(res.data.message);
    } catch (err) {
      setErrorMsg(err.response?.data?.error || 'Reset failed or link expired.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto px-4 py-16">
      <div className="bg-white rounded-3xl border border-slate-200 p-8 shadow-xl space-y-6">
        <div className="text-center space-y-2">
          <Link to="/" className="inline-block">
            <img src="/logo.png" alt="TechBazaar" className="h-12 w-auto object-contain mx-auto" />
          </Link>
          <h1 className="text-2xl font-black text-slate-900">Reset Password</h1>
          <p className="text-xs text-slate-500">
            {uid && token
              ? 'Choose a new password for your TechBazaar account.'
              : 'Enter your registered email address to receive password reset instructions.'}
          </p>
        </div>

        {errorMsg && (
          <div role="alert" className="p-3 bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold rounded-xl flex items-start gap-2">
            <AlertCircle className="w-4 h-4 text-rose-600 flex-shrink-0 mt-0.5" aria-hidden="true" />
            <span>{errorMsg}</span>
          </div>
        )}

        {statusMsg ? (
          <div className="text-center space-y-4 py-4">
            <CheckCircle2 className="w-12 h-12 text-emerald-500 mx-auto" aria-hidden="true" />
            <p className="text-xs font-semibold text-slate-700">{statusMsg}</p>
            <Link to="/login" className="inline-flex items-center gap-1.5 text-xs font-bold text-[#B48200] hover:underline pt-2">
              <ArrowLeft className="w-3.5 h-3.5" /> Back to Sign In
            </Link>
          </div>
        ) : uid && token ? (
          <form onSubmit={handleConfirmReset} className="space-y-4">
            <div>
              <label htmlFor="reset-new-password" className="block text-xs font-bold text-slate-700 mb-1">New Password</label>
              <input
                id="reset-new-password"
                type="password"
                name="new_password"
                autoComplete="new-password"
                minLength={6}
                required
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="Enter new password"
                className="w-full text-sm p-3 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 bg-[#FFBE00] hover:bg-[#E5A800] text-black font-black text-xs rounded-xl shadow-md transition"
            >
              {loading ? 'Updating Password...' : 'Save New Password'}
            </button>
          </form>
        ) : (
          <form onSubmit={handleRequestReset} className="space-y-4">
            <div>
              <label htmlFor="reset-email" className="block text-xs font-bold text-slate-700 mb-1">Registered Email</label>
              <div className="relative">
                <input
                  id="reset-email"
                  type="email"
                  name="email"
                  autoComplete="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="name@example.com"
                  className="w-full text-sm p-3 pl-9 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
                />
                <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-3.5" aria-hidden="true" />
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 bg-[#FFBE00] hover:bg-[#E5A800] text-black font-black text-xs rounded-xl shadow-md transition disabled:opacity-60"
            >
              {loading ? 'Sending...' : 'Send Password Reset Link'}
            </button>

            <div className="text-center pt-2">
              <Link to="/login" className="text-xs font-bold text-slate-500 hover:text-slate-800 inline-flex items-center gap-1">
                <ArrowLeft className="w-3.5 h-3.5" /> Return to Sign In
              </Link>
            </div>
          </form>
        )}
      </div>
    </div>
  );
};

export default ForgotPasswordPage;
