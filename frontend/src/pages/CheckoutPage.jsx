import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import {
  CreditCard,
  Truck,
  AlertCircle,
  Lock,
  ArrowRight,
  User,
  MapPin,
  PackageCheck,
  Info,
  CheckCircle2,
  X
} from 'lucide-react';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import api, { resolveMediaUrl, toArray } from '../api/axios';

const CheckoutPage = () => {
  const { items, totalItems, subtotal, deliveryCharge, fetchCart } = useCart();
  const { user, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const passedCoupon = location.state?.couponCode || '';
  const passedCouponDiscount = Number(location.state?.couponDiscount || 0);

  const [step, setStep] = useState(1);
  const [savedAddresses, setSavedAddresses] = useState([]);
  const [availableCoupons, setAvailableCoupons] = useState([]);
  const [gatewayStatus, setGatewayStatus] = useState({
    online_payments_active: false,
    cod_enabled: true,
    message: '',
  });

  // Customer & Shipping Form State
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [streetAddress, setStreetAddress] = useState('');
  const [city, setCity] = useState('');
  const [stateName, setStateName] = useState('Karnataka');
  const [postalCode, setPostalCode] = useState('');

  // Billing Address State
  const [sameAsShipping, setSameAsShipping] = useState(true);
  const [billingFullName, setBillingFullName] = useState('');
  const [billingStreetAddress, setBillingStreetAddress] = useState('');
  const [billingCity, setBillingCity] = useState('');
  const [billingState, setBillingState] = useState('Karnataka');
  const [billingPostalCode, setBillingPostalCode] = useState('');

  const [shippingMethod, setShippingMethod] = useState('standard');
  const [paymentMethod, setPaymentMethod] = useState('cod');
  const [couponCode, setCouponCode] = useState(passedCoupon);
  const [couponDiscount, setCouponDiscount] = useState(passedCouponDiscount);
  const [couponInput, setCouponInput] = useState(passedCoupon);
  const [couponMsg, setCouponMsg] = useState('');
  const [couponErr, setCouponErr] = useState('');
  const [applyingCoupon, setApplyingCoupon] = useState(false);

  // Server-validated Checkout Summary
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }

    api.get('payments/gateway-status/')
      .then((res) => {
        setGatewayStatus(res.data);
        if (!res.data.cod_enabled && res.data.online_payments_active) {
          setPaymentMethod('upi');
        }
      })
      .catch(() => {});

    api.get('coupons/available/')
      .then((res) => setAvailableCoupons(toArray(res.data)))
      .catch(() => {});

    api.get('accounts/addresses/')
      .then((res) => {
        const list = toArray(res.data);
        setSavedAddresses(list);
        if (list.length > 0) {
          const def = list.find((a) => a.is_default) || list[0];
          setFullName(def.full_name);
          setPhone(def.phone);
          setStreetAddress(def.street_address);
          setCity(def.city);
          setStateName(def.state);
          setPostalCode(def.postal_code);
        } else if (user) {
          setFullName(`${user.first_name || ''} ${user.last_name || ''}`.trim() || user.username);
          setPhone(user.phone || '');
        }
        if (user?.email) setEmail(user.email);
      })
      .catch(() => {});
  }, [isAuthenticated, user, navigate]);

  const refreshServerSummary = useCallback(async () => {
    if (!isAuthenticated || items.length === 0) {
      setSummary(null);
      return;
    }
    try {
      const res = await api.post('orders/checkout/summary/', {
        state: stateName,
        shipping_method: shippingMethod,
        coupon_code: couponCode,
      });
      setSummary(res.data);
      if (couponCode) {
        if (res.data.coupon_valid) {
          setCouponDiscount(Number(res.data.discount_amount || 0));
          setCouponMsg(res.data.coupon_message || '');
          setCouponErr('');
        } else if (res.data.coupon_error) {
          setCouponErr(res.data.coupon_error);
          setCouponDiscount(0);
          setCouponMsg('');
        }
      }
    } catch {
      // keep fallback display
    }
  }, [isAuthenticated, items.length, stateName, shippingMethod, couponCode]);

  useEffect(() => {
    refreshServerSummary();
  }, [refreshServerSummary]);

  const effectiveSubtotal = summary ? Number(summary.subtotal) : Number(subtotal);
  const effectiveDiscount = summary ? Number(summary.discount_amount) : couponDiscount;
  const effectiveShippingFee = summary
    ? Number(summary.delivery_charge)
    : shippingMethod === 'express'
    ? 99
    : Number(deliveryCharge || 0);
  const effectiveGst = summary
    ? Number(summary.gst_amount)
    : Number(((Math.max(0, subtotal - couponDiscount) * 0.18) / 1.18).toFixed(2));
  const estimatedPayable = summary
    ? Number(summary.grand_total)
    : Math.max(0, Number(subtotal) - couponDiscount + effectiveShippingFee);
  const stockIssues = summary?.stock_issues || [];

  const selectSavedAddress = (addr) => {
    setFullName(addr.full_name);
    setPhone(addr.phone);
    setStreetAddress(addr.street_address);
    setCity(addr.city);
    setStateName(addr.state);
    setPostalCode(addr.postal_code);
  };

  const applyCouponByCode = async (rawCode) => {
    const code = (rawCode || '').trim().toUpperCase();
    if (!code) return;
    setApplyingCoupon(true);
    setCouponMsg('');
    setCouponErr('');
    try {
      const res = await api.post('coupons/apply/', { code, subtotal });
      setCouponInput(res.data.code || code);
      setCouponCode(res.data.code || code);
      setCouponDiscount(Number(res.data.discount || 0));
      setCouponMsg(res.data.message || `Coupon ${code} applied!`);
    } catch (err) {
      setCouponErr(err.response?.data?.error || 'Invalid or inapplicable coupon code');
      setCouponCode('');
      setCouponDiscount(0);
    } finally {
      setApplyingCoupon(false);
    }
  };

  const handleApplyCoupon = async () => {
    await applyCouponByCode(couponInput);
  };

  const handleRemoveCoupon = async () => {
    try {
      await api.post('coupons/remove/');
    } catch {
      // ignore
    }
    setCouponCode('');
    setCouponInput('');
    setCouponDiscount(0);
    setCouponMsg('');
    setCouponErr('');
  };

  const handlePlaceOrder = async (e) => {
    e.preventDefault();
    if (!streetAddress || !city || !postalCode || !fullName || !phone) {
      setErrorMsg('Please complete customer contact and shipping address details.');
      setStep(1);
      return;
    }
    if (!sameAsShipping && (!billingFullName || !billingStreetAddress || !billingCity || !billingState || !billingPostalCode)) {
      setErrorMsg('Please complete all billing address fields or check "Same as shipping address".');
      setStep(1);
      return;
    }
    if (stockIssues.length > 0) {
      setErrorMsg(stockIssues[0]);
      return;
    }

    setErrorMsg('');
    setLoading(true);
    try {
      const orderPayload = {
        full_name: fullName,
        phone,
        street_address: streetAddress,
        city,
        state: stateName,
        postal_code: postalCode,
        billing_full_name: sameAsShipping ? fullName : billingFullName,
        billing_street_address: sameAsShipping ? streetAddress : billingStreetAddress,
        billing_city: sameAsShipping ? city : billingCity,
        billing_state: sameAsShipping ? stateName : billingState,
        billing_postal_code: sameAsShipping ? postalCode : billingPostalCode,
        shipping_method: shippingMethod,
        payment_method: paymentMethod,
        coupon_code: couponCode,
      };
      const res = await api.post('orders/checkout/', orderPayload);
      await fetchCart();
      navigate('/order-success', { state: { order: res.data.order, gateway_configured: res.data.gateway_configured } });
    } catch (err) {
      setErrorMsg(err.response?.data?.error || 'Order placement failed. Please verify your details.');
    } finally {
      setLoading(false);
    }
  };

  const stepsList = [
    '1. Customer Info',
    '2. Delivery Address',
    '3. Order Summary',
    '4. Shipping Method',
    '5. Payment Method',
    '6. Final Confirmation',
  ];

  const isOnlineSelected = ['credit_card', 'debit_card', 'upi', 'netbanking'].includes(paymentMethod);
  const onlineDisabled = isOnlineSelected && !gatewayStatus.online_payments_active;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div>
        <h1 className="text-2xl font-black text-slate-900">Secure Checkout</h1>
        <nav aria-label="Checkout progress" className="mt-4">
          <ol className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2 text-[11px] font-bold">
            {stepsList.map((label, idx) => {
              const active = (step === 1 && idx <= 1) || (step === 2 && idx >= 2 && idx <= 3) || (step === 3 && idx >= 4);
              return (
                <li
                  key={label}
                  aria-current={active ? 'step' : undefined}
                  className={`px-3 py-2 rounded-xl border text-center ${
                    active ? 'bg-[#FFFBEB] border-[#FFBE00] text-[#0B0B0C]' : 'bg-white border-slate-200 text-slate-500'
                  }`}
                >
                  {label}
                </li>
              );
            })}
          </ol>
        </nav>
      </div>

      {errorMsg && (
        <div role="alert" className="p-4 bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold rounded-2xl flex items-center gap-2">
          <AlertCircle className="w-5 h-5 text-rose-600 flex-shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {stockIssues.length > 0 && (
        <div role="alert" className="p-4 bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold rounded-2xl space-y-1">
          {stockIssues.map((issue, i) => (
            <p key={i} className="flex items-center gap-2">
              <AlertCircle className="w-4 h-4 text-rose-600 flex-shrink-0" />
              <span>{issue}</span>
            </p>
          ))}
        </div>
      )}

      {items.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-10 text-center space-y-3">
          <p className="text-sm font-bold text-slate-700">Your cart is empty.</p>
          <Link to="/products" className="inline-block px-5 py-2.5 bg-[#FFBE00] text-black font-black text-xs rounded-xl">
            Browse Products
          </Link>
        </div>
      ) : (
        <form onSubmit={handlePlaceOrder} className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          <div className="lg:col-span-7 space-y-6">
            {/* Step 1 & 2: Customer Information & Delivery / Billing Address */}
            <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-black text-slate-900 uppercase tracking-wider flex items-center gap-2">
                  <User className="w-4 h-4 text-[#B48200]" /> 1. Customer &amp; 2. Delivery Address
                </h2>
                {step !== 1 && (
                  <button type="button" onClick={() => setStep(1)} className="text-xs font-bold text-[#B48200] hover:underline">
                    Edit
                  </button>
                )}
              </div>

              {savedAddresses.length > 0 && (
                <div className="space-y-2">
                  <p className="text-xs font-bold text-slate-600 flex items-center gap-1"><MapPin className="w-3.5 h-3.5" /> Saved Addresses:</p>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                    {savedAddresses.map((addr) => (
                      <button
                        key={addr.id}
                        type="button"
                        onClick={() => selectSavedAddress(addr)}
                        className={`p-3 text-left rounded-xl border text-xs transition ${
                          streetAddress === addr.street_address && postalCode === addr.postal_code
                            ? 'border-[#FFBE00] bg-[#FFFBEB]'
                            : 'border-slate-200 hover:border-slate-300'
                        }`}
                      >
                        <p className="font-bold text-slate-900">{addr.full_name}</p>
                        <p className="text-slate-600 line-clamp-1">{addr.street_address}, {addr.city}</p>
                        <p className="text-slate-500">{addr.state} - {addr.postal_code}</p>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div>
                  <label htmlFor="chk-name" className="block text-xs font-semibold text-slate-700 mb-1">Full Name</label>
                  <input id="chk-name" type="text" autoComplete="name" required value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl" />
                </div>
                <div>
                  <label htmlFor="chk-email" className="block text-xs font-semibold text-slate-700 mb-1">Email</label>
                  <input id="chk-email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl" />
                </div>
                <div>
                  <label htmlFor="chk-phone" className="block text-xs font-semibold text-slate-700 mb-1">Mobile Phone</label>
                  <input id="chk-phone" type="tel" autoComplete="tel" required value={phone} onChange={(e) => setPhone(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl" />
                </div>
              </div>

              <div>
                <label htmlFor="chk-street" className="block text-xs font-semibold text-slate-700 mb-1">Street Address</label>
                <textarea id="chk-street" rows="2" autoComplete="street-address" required value={streetAddress} onChange={(e) => setStreetAddress(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl" />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div>
                  <label htmlFor="chk-city" className="block text-xs font-semibold text-slate-700 mb-1">City</label>
                  <input id="chk-city" type="text" autoComplete="address-level2" required value={city} onChange={(e) => setCity(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl" />
                </div>
                <div>
                  <label htmlFor="chk-state" className="block text-xs font-semibold text-slate-700 mb-1">State</label>
                  <input id="chk-state" type="text" autoComplete="address-level1" required value={stateName} onChange={(e) => setStateName(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl" />
                </div>
                <div>
                  <label htmlFor="chk-pin" className="block text-xs font-semibold text-slate-700 mb-1">PIN Code</label>
                  <input id="chk-pin" type="text" autoComplete="postal-code" inputMode="numeric" required value={postalCode} onChange={(e) => setPostalCode(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl" />
                </div>
              </div>

              <div className="pt-3 border-t border-slate-100 space-y-3">
                <label className="flex items-center gap-2 text-xs font-bold text-slate-800 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={sameAsShipping}
                    onChange={(e) => setSameAsShipping(e.target.checked)}
                  />
                  <span>Billing address same as shipping address</span>
                </label>

                {!sameAsShipping && (
                  <div className="p-4 bg-slate-50 rounded-xl border border-slate-200 space-y-3">
                    <p className="text-xs font-bold text-slate-800">Billing Address Details</p>
                    <input
                      type="text"
                      required
                      placeholder="Billing Full Name / Company Name"
                      value={billingFullName}
                      onChange={(e) => setBillingFullName(e.target.value)}
                      className="w-full text-xs p-2.5 border border-slate-300 rounded-xl bg-white"
                    />
                    <textarea
                      rows="2"
                      required
                      placeholder="Billing Street Address"
                      value={billingStreetAddress}
                      onChange={(e) => setBillingStreetAddress(e.target.value)}
                      className="w-full text-xs p-2.5 border border-slate-300 rounded-xl bg-white"
                    />
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                      <input
                        type="text"
                        required
                        placeholder="Billing City"
                        value={billingCity}
                        onChange={(e) => setBillingCity(e.target.value)}
                        className="text-xs p-2.5 border border-slate-300 rounded-xl bg-white"
                      />
                      <input
                        type="text"
                        required
                        placeholder="Billing State"
                        value={billingState}
                        onChange={(e) => setBillingState(e.target.value)}
                        className="text-xs p-2.5 border border-slate-300 rounded-xl bg-white"
                      />
                      <input
                        type="text"
                        required
                        placeholder="Billing PIN Code"
                        value={billingPostalCode}
                        onChange={(e) => setBillingPostalCode(e.target.value)}
                        className="text-xs p-2.5 border border-slate-300 rounded-xl bg-white"
                      />
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Step 4: Shipping Method */}
            <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-3" onFocus={() => setStep(2)}>
              <h2 className="text-sm font-black text-slate-900 uppercase tracking-wider flex items-center gap-2">
                <Truck className="w-4 h-4 text-[#B48200]" /> 4. Shipping Method
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className={`p-3.5 rounded-xl border-2 cursor-pointer flex items-start gap-3 ${shippingMethod === 'standard' ? 'border-[#FFBE00] bg-[#FFFBEB]' : 'border-slate-200'}`}>
                  <input type="radio" name="shipping_method" checked={shippingMethod === 'standard'} onChange={() => setShippingMethod('standard')} className="mt-1" />
                  <div className="text-xs">
                    <span className="font-bold text-slate-900 block">Standard Delivery (3–5 Days)</span>
                    <span className="text-slate-600">{deliveryCharge === 0 ? 'FREE over ₹499' : `₹${deliveryCharge}`}</span>
                  </div>
                </label>
                <label className={`p-3.5 rounded-xl border-2 cursor-pointer flex items-start gap-3 ${shippingMethod === 'express' ? 'border-[#FFBE00] bg-[#FFFBEB]' : 'border-slate-200'}`}>
                  <input type="radio" name="shipping_method" checked={shippingMethod === 'express'} onChange={() => setShippingMethod('express')} className="mt-1" />
                  <div className="text-xs">
                    <span className="font-bold text-slate-900 block">Express Air Dispatch (1–2 Days)</span>
                    <span className="text-slate-600">₹99 priority courier</span>
                  </div>
                </label>
              </div>
            </div>

            {/* Step 5: Payment Method Selection */}
            <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4" onFocus={() => setStep(3)}>
              <h2 className="text-sm font-black text-slate-900 uppercase tracking-wider flex items-center gap-2">
                <CreditCard className="w-4 h-4 text-[#B48200]" /> 5. Payment Method
              </h2>

              {!gatewayStatus.online_payments_active && (
                <div className="p-3.5 bg-amber-50 border border-amber-300 rounded-xl text-xs text-amber-900 flex items-start gap-2.5">
                  <Info className="w-4 h-4 text-amber-600 flex-shrink-0 mt-0.5" />
                  <div>
                    <p className="font-bold">Online Payment Gateway Not Connected</p>
                    <p className="mt-0.5 text-[11px]">
                      {gatewayStatus.message || 'Credit/Debit Cards, UPI, and Net Banking cannot process live charges until Razorpay or Stripe credentials are configured. Orders placed with online methods remain in Pending Payment status, or choose Cash on Delivery if enabled.'}
                    </p>
                  </div>
                </div>
              )}

              <div className="space-y-2.5">
                {[
                  { id: 'credit_card', title: 'Credit Card (Visa, Mastercard, RuPay)', desc: 'Processed via configured payment gateway (no card details stored locally)' },
                  { id: 'debit_card', title: 'Debit Card', desc: 'Secure gateway tokenization' },
                  { id: 'upi', title: 'UPI (GPay, PhonePe, Paytm, BHIM)', desc: 'Instant UPI verification via payment gateway' },
                  { id: 'netbanking', title: 'Net Banking', desc: 'Major Indian banks supported via gateway' },
                ].map((opt) => (
                  <label
                    key={opt.id}
                    className={`flex items-center p-3.5 rounded-xl border-2 cursor-pointer transition ${
                      paymentMethod === opt.id ? 'border-[#FFBE00] bg-[#FFFBEB]' : 'border-slate-200 hover:border-slate-300'
                    }`}
                  >
                    <input
                      type="radio"
                      name="payment_method"
                      checked={paymentMethod === opt.id}
                      onChange={() => { setPaymentMethod(opt.id); setStep(3); }}
                    />
                    <div className="ml-3 flex-1">
                      <span className="text-xs font-bold text-slate-900 block">{opt.title}</span>
                      <span className="text-[11px] text-slate-500">{opt.desc}</span>
                    </div>
                    {!gatewayStatus.online_payments_active && (
                      <span className="text-[10px] font-bold bg-slate-200 text-slate-700 px-2 py-0.5 rounded">Gateway Required</span>
                    )}
                  </label>
                ))}

                {gatewayStatus.cod_enabled ? (
                  <label
                    className={`flex items-center p-3.5 rounded-xl border-2 cursor-pointer transition ${
                      paymentMethod === 'cod' ? 'border-[#FFBE00] bg-[#FFFBEB]' : 'border-slate-200 hover:border-slate-300'
                    }`}
                  >
                    <input
                      type="radio"
                      name="payment_method"
                      checked={paymentMethod === 'cod'}
                      onChange={() => { setPaymentMethod('cod'); setStep(3); }}
                    />
                    <div className="ml-3 flex-1">
                      <span className="text-xs font-bold text-slate-900 block">Cash on Delivery (COD)</span>
                      <span className="text-[11px] text-slate-500">Pay at your doorstep when your order is delivered</span>
                    </div>
                    <span className="text-[10px] font-black bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded">Available</span>
                  </label>
                ) : (
                  <div className="p-3 bg-slate-100 rounded-xl text-xs text-slate-500">
                    Cash on Delivery (COD) is currently disabled by the store administrator.
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Right Column: Server-Validated Order Summary & Final Confirmation */}
          <div className="lg:col-span-5 space-y-6">
            <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4 sticky top-28">
              <h3 className="text-sm font-black text-slate-900 pb-3 border-b border-slate-100 flex items-center gap-2">
                <PackageCheck className="w-4 h-4 text-[#B48200]" /> 3. Order Summary ({totalItems} items)
              </h3>

              <div className="space-y-3 max-h-56 overflow-y-auto pr-1">
                {items.map((it) => {
                  const unit = Number(it.unit_price ?? it.product.effective_price ?? it.product.discounted_price ?? it.product.original_price);
                  return (
                    <div key={it.id} className="flex items-center space-x-3 text-xs">
                      <img
                        src={resolveMediaUrl(it.product.primary_image || it.product.images?.[0]?.url || it.product.images?.[0]?.image_url)}
                        alt=""
                        className="w-12 h-12 object-contain bg-slate-50 rounded-lg p-1 border border-slate-100 flex-shrink-0"
                      />
                      <div className="flex-1 min-w-0">
                        <p className="font-semibold text-slate-900 truncate">{it.product.name}</p>
                        <p className="text-[11px] text-slate-500">Qty: {it.quantity} {it.variant ? `• ${it.variant.name}` : ''}</p>
                      </div>
                      <span className="font-bold text-slate-900">₹{(unit * it.quantity).toLocaleString('en-IN')}</span>
                    </div>
                  );
                })}
              </div>

              <div className="pt-3 border-t border-slate-100 space-y-2 text-xs text-slate-600">
                <div className="pb-2 space-y-2">
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={couponInput}
                      onChange={(e) => setCouponInput(e.target.value.toUpperCase())}
                      placeholder="Promo coupon (e.g. WELCOME10)"
                      className="flex-1 text-xs px-3 py-2 border border-slate-300 rounded-xl uppercase outline-none focus:border-[#FFBE00]"
                    />
                    <button
                      type="button"
                      disabled={applyingCoupon || !couponInput.trim()}
                      onClick={handleApplyCoupon}
                      className="px-3.5 py-2 bg-slate-900 hover:bg-black text-white rounded-xl text-xs font-bold disabled:opacity-50"
                    >
                      {applyingCoupon ? '...' : 'Apply'}
                    </button>
                    {couponCode && (
                      <button
                        type="button"
                        onClick={handleRemoveCoupon}
                        className="px-2.5 py-2 bg-rose-50 hover:bg-rose-100 text-rose-700 rounded-xl text-xs font-bold"
                        aria-label="Remove coupon"
                      >
                        <X className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>
                  {couponMsg && <p className="text-[11px] font-semibold text-emerald-700">{couponMsg}</p>}
                  {couponErr && <p className="text-[11px] font-semibold text-rose-600">{couponErr}</p>}

                  {availableCoupons.length > 0 && !couponCode && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {availableCoupons.slice(0, 4).map((c) => (
                        <button
                          key={c.id}
                          type="button"
                          onClick={() => applyCouponByCode(c.code)}
                          className="text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-slate-100 hover:bg-[#FFFBEB] border border-slate-200 hover:border-[#FFBE00] text-slate-700"
                        >
                          {c.code}
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                <div className="flex justify-between">
                  <span>Items Subtotal</span>
                  <span>₹{effectiveSubtotal.toLocaleString('en-IN')}</span>
                </div>
                {effectiveDiscount > 0 && (
                  <div className="flex justify-between text-emerald-600 font-bold">
                    <span>Coupon ({couponCode})</span>
                    <span>-₹{effectiveDiscount.toLocaleString('en-IN')}</span>
                  </div>
                )}
                <div className="flex justify-between">
                  <span>Shipping ({shippingMethod === 'express' ? 'Express' : 'Standard'})</span>
                  <span>{effectiveShippingFee === 0 ? <span className="text-emerald-600 font-bold uppercase">FREE</span> : `₹${effectiveShippingFee}`}</span>
                </div>
                <div className="flex justify-between text-[11px] text-slate-500">
                  <span>
                    GST Included ({summary?.is_interstate ? `IGST ₹${summary.igst_amount}` : summary ? `CGST ₹${summary.cgst_amount} + SGST ₹${summary.sgst_amount}` : '18%'})
                  </span>
                  <span>₹{effectiveGst.toFixed(2)}</span>
                </div>
                <div className="pt-2 border-t border-slate-200 flex justify-between items-baseline">
                  <span className="text-sm font-black text-slate-900">Final Payable Amount</span>
                  <span className="text-2xl font-black text-slate-900">₹{estimatedPayable.toLocaleString('en-IN')}</span>
                </div>
              </div>

              {onlineDisabled && (
                <div className="p-3 bg-rose-50 border border-rose-200 text-rose-800 rounded-xl text-[11px] font-semibold">
                  Online payment processing is currently disabled until a payment gateway is configured. Select Cash on Delivery to confirm immediately, or place order as Pending Payment.
                </div>
              )}

              <button
                type="submit"
                disabled={loading || stockIssues.length > 0}
                className="w-full py-3.5 bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] rounded-xl text-xs font-black uppercase tracking-wider shadow-lg shadow-[#FFBE00]/25 transition flex items-center justify-center space-x-2 disabled:opacity-60"
              >
                <CheckCircle2 className="w-4 h-4" />
                <span>{loading ? 'Processing...' : onlineDisabled ? 'Place Order (Payment Pending)' : '6. Confirm & Place Order'}</span>
                <ArrowRight className="w-4 h-4" />
              </button>

              <div className="p-3 bg-slate-50 rounded-xl text-[11px] text-slate-500 space-y-1">
                <p className="flex items-center gap-1 font-semibold text-slate-700">
                  <Lock className="w-3.5 h-3.5 text-emerald-600" /> Server-Validated Totals
                </p>
                <p>No sensitive card, CVV, or UPI PIN data is collected or stored by our servers.</p>
              </div>
            </div>
          </div>
        </form>
      )}
    </div>
  );
};

export default CheckoutPage;
