import React, { useState, useEffect, useRef } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { ArrowRight, AlertCircle, Eye, EyeOff, ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import api from '../api/axios';

const LoginPage = () => {
  const { login, googleLogin, completeGoogleProfile } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const googleBtnRef = useRef(null);

  const from = location.state?.from?.pathname || '/';
  const noticeMsg = location.state?.notice || '';

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  // Google OAuth state
  const [googleConfig, setGoogleConfig] = useState({ enabled: false, google_client_id: '' });
  const [onboardingState, setOnboardingState] = useState(null);
  const [onboardingForm, setOnboardingForm] = useState({
    first_name: '',
    last_name: '',
    username: '',
    phone: '',
    password: '',
  });
  const [showOnboardingPassword, setShowOnboardingPassword] = useState(false);

  useEffect(() => {
    let cancelled = false;
    const initGoogle = async () => {
      try {
        const res = await api.get('accounts/google/config/');
        if (cancelled) return;
        setGoogleConfig(res.data);
        if (res.data.enabled && res.data.google_client_id) {
          const loadScript = () => {
            if (window.google?.accounts?.id) {
              renderGoogleBtn(res.data.google_client_id);
              return;
            }
            const script = document.createElement('script');
            script.src = 'https://accounts.google.com/gsi/client';
            script.async = true;
            script.defer = true;
            script.onload = () => renderGoogleBtn(res.data.google_client_id);
            document.head.appendChild(script);
          };
          loadScript();
        }
      } catch {
        // Google config unavailable
      }
    };

    const renderGoogleBtn = (clientId) => {
      if (!window.google?.accounts?.id || !googleBtnRef.current) return;
      window.google.accounts.id.initialize({
        client_id: clientId,
        callback: async (response) => {
          setErrorMsg('');
          setLoading(true);
          try {
            const data = await googleLogin(response.credential);
            if (data.needs_profile_completion) {
              setOnboardingState(data);
              setOnboardingForm({
                first_name: data.google_profile?.first_name || '',
                last_name: data.google_profile?.last_name || '',
                username: data.google_profile?.username || '',
                phone: '',
                password: '',
              });
            } else {
              navigate(data.user?.is_staff ? '/admin' : from, { replace: true });
            }
          } catch (err) {
            setErrorMsg(err.response?.data?.error || 'Google authentication failed.');
          } finally {
            setLoading(false);
          }
        },
      });
      googleBtnRef.current.innerHTML = '';
      window.google.accounts.id.renderButton(googleBtnRef.current, {
        theme: 'outline',
        size: 'large',
        width: '100%',
        text: 'continue_with',
      });
    };

    initGoogle();
    return () => { cancelled = true; };
  }, [from, googleLogin, navigate]);

  const handleLogin = async (e) => {
    e.preventDefault();
    setErrorMsg('');
    setLoading(true);
    try {
      const userData = await login(username, password);
      if (userData?.must_change_password) {
        navigate(userData.is_staff ? '/admin' : '/profile', { replace: true });
      } else {
        navigate(userData?.is_staff && from === '/' ? '/admin' : from, { replace: true });
      }
    } catch (err) {
      setErrorMsg(err.response?.data?.detail || 'Invalid username or password. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleCompleteOnboarding = async (e) => {
    e.preventDefault();
    setErrorMsg('');
    setLoading(true);
    try {
      await completeGoogleProfile({
        onboarding_token: onboardingState.onboarding_token,
        ...onboardingForm,
      });
      navigate(from, { replace: true });
    } catch (err) {
      setErrorMsg(err.response?.data?.error || 'Failed to complete your profile.');
    } finally {
      setLoading(false);
    }
  };

  if (onboardingState) {
    return (
      <div className="max-w-md mx-auto px-4 py-12">
        <div className="bg-white rounded-3xl border border-slate-200 p-8 shadow-xl space-y-5">
          <div className="text-center space-y-2">
            <div className="w-12 h-12 rounded-full bg-[#FFFBEB] text-[#B48200] border border-[#FFBE00] flex items-center justify-center mx-auto">
              <ShieldCheck className="w-6 h-6" aria-hidden="true" />
            </div>
            <h1 className="text-xl font-black text-slate-900">Complete Your TechBazaar Profile</h1>
            <p className="text-xs text-slate-600">
              Signed in via Google as <strong>{onboardingState.google_profile?.email}</strong>. Create an application password for TechBazaar and add your phone number to finish setup.
            </p>
          </div>

          {noticeMsg && (
          <div role="status" aria-live="polite" className="p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold rounded-xl flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-600 flex-shrink-0" aria-hidden="true" />
            <span>{noticeMsg}</span>
          </div>
        )}

        {errorMsg && (
            <div role="alert" aria-live="polite" className="p-3 bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold rounded-xl flex items-center gap-2">
              <AlertCircle className="w-4 h-4 text-rose-600 flex-shrink-0" aria-hidden="true" />
              <span>{errorMsg}</span>
            </div>
          )}

          <form onSubmit={handleCompleteOnboarding} className="space-y-3.5">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label htmlFor="onboard-fname" className="block text-xs font-semibold text-slate-700 mb-1">First Name</label>
                <input
                  id="onboard-fname"
                  name="first_name"
                  type="text"
                  required
                  value={onboardingForm.first_name}
                  onChange={(e) => setOnboardingForm({ ...onboardingForm, first_name: e.target.value })}
                  className="w-full text-sm p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
                />
              </div>
              <div>
                <label htmlFor="onboard-lname" className="block text-xs font-semibold text-slate-700 mb-1">Last Name</label>
                <input
                  id="onboard-lname"
                  name="last_name"
                  type="text"
                  value={onboardingForm.last_name}
                  onChange={(e) => setOnboardingForm({ ...onboardingForm, last_name: e.target.value })}
                  className="w-full text-sm p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
                />
              </div>
            </div>

            <div>
              <label htmlFor="onboard-phone" className="block text-xs font-semibold text-slate-700 mb-1">Mobile Phone Number <span aria-hidden="true">*</span></label>
              <input
                id="onboard-phone"
                name="phone"
                type="tel"
                autoComplete="tel"
                required
                value={onboardingForm.phone}
                onChange={(e) => setOnboardingForm({ ...onboardingForm, phone: e.target.value })}
                placeholder="+91 9876543210"
                className="w-full text-sm p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
              />
            </div>

            <div>
              <label htmlFor="onboard-password" className="block text-xs font-semibold text-slate-700 mb-1">
                Create TechBazaar App Password <span aria-hidden="true">*</span>
              </label>
              <div className="relative">
                <input
                  id="onboard-password"
                  name="password"
                  type={showOnboardingPassword ? 'text' : 'password'}
                  autoComplete="new-password"
                  minLength={6}
                  required
                  value={onboardingForm.password}
                  onChange={(e) => setOnboardingForm({ ...onboardingForm, password: e.target.value })}
                  placeholder="At least 6 characters"
                  className="w-full text-sm p-2.5 pr-10 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
                />
                <button
                  type="button"
                  onClick={() => setShowOnboardingPassword(!showOnboardingPassword)}
                  aria-pressed={showOnboardingPassword}
                  aria-label={showOnboardingPassword ? 'Hide password' : 'Show password'}
                  className="absolute right-2.5 top-2.5 p-1 text-slate-500 hover:text-slate-800"
                >
                  {showOnboardingPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
              <p className="text-[11px] text-slate-500 mt-1">Choose a new password for TechBazaar (never enter your Google password).</p>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] font-black rounded-xl text-xs uppercase tracking-wider shadow-md"
            >
              {loading ? 'Saving Profile...' : 'Complete Setup & Continue'}
            </button>
          </form>
        </div>
      </div>
    );
  }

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
          <h1 className="text-2xl font-black text-slate-900">Sign In</h1>
          <p className="text-xs text-slate-500">Access your TechBazaar orders, wishlist, and saved cart</p>
        </div>

        {noticeMsg && (
          <div role="status" aria-live="polite" className="p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold rounded-xl flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-600 flex-shrink-0" aria-hidden="true" />
            <span>{noticeMsg}</span>
          </div>
        )}

        {errorMsg && (
          <div role="alert" aria-live="polite" className="p-3 bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold rounded-xl flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-rose-600 flex-shrink-0" aria-hidden="true" />
            <span>{errorMsg}</span>
          </div>
        )}

        {/* Google Sign-In */}
        <div className="space-y-2">
          {googleConfig.enabled ? (
            <div ref={googleBtnRef} className="w-full flex justify-center min-h-[42px]" />
          ) : (
            <div className="p-3 bg-slate-50 border border-slate-200 rounded-xl text-center space-y-1">
              <p className="text-xs font-bold text-slate-700">Continue with Google</p>
              <p className="text-[11px] text-slate-500">
                Google Identity OAuth is ready—configure <code className="font-mono bg-slate-200 px-1 rounded">GOOGLE_OAUTH_CLIENT_ID</code> to enable 1-click Google Sign-In.
              </p>
            </div>
          )}
        </div>

        <div className="relative flex items-center py-1">
          <div className="flex-grow border-t border-slate-200"></div>
          <span className="flex-shrink mx-3 text-[11px] font-bold uppercase text-slate-400">or sign in with password</span>
          <div className="flex-grow border-t border-slate-200"></div>
        </div>

        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label htmlFor="login-username" className="block text-xs font-semibold text-slate-700 mb-1">Username or Email</label>
            <input
              id="login-username"
              name="username"
              type="text"
              autoComplete="username"
              autoCorrect="off"
              autoCapitalize="none"
              spellCheck={false}
              enterKeyHint="next"
              required
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Enter your username"
              className="w-full text-sm p-3 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00] focus:ring-1 focus:ring-[#FFBE00]"
            />
          </div>

          <div>
            <div className="flex justify-between items-center mb-1">
              <label htmlFor="login-password" className="block text-xs font-semibold text-slate-700">Password</label>
              <Link to="/forgot-password" className="text-[11px] font-bold text-[#B48200] hover:underline">
                Forgot password?
              </Link>
            </div>
            <div className="relative">
              <input
                id="login-password"
                name="password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="current-password"
                enterKeyHint="done"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full text-sm p-3 pr-10 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00] focus:ring-1 focus:ring-[#FFBE00]"
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                aria-pressed={showPassword}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
                className="absolute right-2.5 top-3 p-1 text-slate-500 hover:text-slate-800"
              >
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3.5 bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] font-black rounded-xl text-xs uppercase tracking-wider shadow-lg shadow-[#FFBE00]/25 transition flex items-center justify-center space-x-2 disabled:opacity-60"
          >
            <span>{loading ? 'Signing in...' : 'Sign In'}</span>
            <ArrowRight className="w-4 h-4" aria-hidden="true" />
          </button>
        </form>

        <div className="text-center text-xs text-slate-500">
          Don&apos;t have an account yet?{' '}
          <Link to="/register" className="font-bold text-[#B48200] hover:underline">
            Register here
          </Link>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
