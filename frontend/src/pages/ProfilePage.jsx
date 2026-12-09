import React, { useState, useEffect, useCallback } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { User, MapPin, Plus, Trash2, Edit2, Check, ShieldCheck, Lock, Clock, Heart, ShoppingBag, Package, AlertTriangle } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import api, { resolveMediaUrl, handleImageError, toArray } from '../api/axios';
import ProductCard from '../components/ProductCard';

const ProfilePage = () => {
  const { user, updateProfile, changePassword, mustChangePassword } = useAuth();
  const navigate = useNavigate();

  const [firstName, setFirstName] = useState(user?.first_name || '');
  const [lastName, setLastName] = useState(user?.last_name || '');
  const [email, setEmail] = useState(user?.email || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [avatar, setAvatar] = useState(user?.avatar || '');
  const [profileSaved, setProfileSaved] = useState(false);

  // Security / Change password
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [pwdMsg, setPwdMsg] = useState('');
  const [pwdErr, setPwdErr] = useState('');

  // Addresses
  const [addresses, setAddresses] = useState([]);
  const [showAddAddr, setShowAddAddr] = useState(false);
  const [editingAddrId, setEditingAddrId] = useState(null);
  const [addrMsg, setAddrMsg] = useState('');
  const [addrErr, setAddrErr] = useState('');
  const [newAddr, setNewAddr] = useState({
    full_name: '',
    phone: '',
    street_address: '',
    city: '',
    state: '',
    postal_code: '',
    is_default: true,
  });

  // Recently viewed
  const [recentlyViewed, setRecentlyViewed] = useState([]);

  useEffect(() => {
    if (!user) return;
    setFirstName(user.first_name || '');
    setLastName(user.last_name || '');
    setEmail(user.email || '');
    setPhone(user.phone || '');
    setAvatar(user.avatar || '');
  }, [user]);

  const fetchAddresses = useCallback(async () => {
    try {
      const res = await api.get('accounts/addresses/');
      setAddresses(toArray(res.data));
    } catch {
      setAddresses([]);
    }
  }, []);

  useEffect(() => {
    fetchAddresses();
    api.get('accounts/recently-viewed/')
      .then((res) => setRecentlyViewed(toArray(res.data)))
      .catch(() => {});
  }, [fetchAddresses]);

  const handleProfileSave = async (e) => {
    e.preventDefault();
    try {
      await updateProfile({
        first_name: firstName,
        last_name: lastName,
        email,
        phone,
        avatar,
      });
      setProfileSaved(true);
      setTimeout(() => setProfileSaved(false), 3000);
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to update profile');
    }
  };

  const handlePasswordChange = async (e) => {
    e.preventDefault();
    setPwdMsg('');
    setPwdErr('');
    if (newPassword !== confirmPassword) {
      setPwdErr('New password and confirm password do not match.');
      return;
    }
    try {
      const res = await changePassword(currentPassword, newPassword, confirmPassword);
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
      if (res.reauth_required) {
        navigate('/login', {
          replace: true,
          state: { notice: res.message || 'Password updated. Please sign in again with your new password.' },
        });
        return;
      }
      setPwdMsg(res.message || 'Password updated successfully.');
    } catch (err) {
      setPwdErr(err.response?.data?.error || 'Failed to update password.');
    }
  };

  const handleSaveAddress = async (e) => {
    e.preventDefault();
    setAddrMsg('');
    setAddrErr('');
    try {
      if (editingAddrId) {
        await api.put(`accounts/addresses/${editingAddrId}/`, newAddr);
        setAddrMsg('Address updated successfully.');
      } else {
        await api.post('accounts/addresses/', newAddr);
        setAddrMsg('Address added successfully.');
      }
      setShowAddAddr(false);
      setEditingAddrId(null);
      setNewAddr({
        full_name: '',
        phone: '',
        street_address: '',
        city: '',
        state: '',
        postal_code: '',
        is_default: true,
      });
      fetchAddresses();
    } catch (err) {
      setAddrErr(err.response?.data?.error || 'Failed to save address.');
    }
  };

  const handleEditAddress = (addr) => {
    setEditingAddrId(addr.id);
    setNewAddr({
      full_name: addr.full_name,
      phone: addr.phone,
      street_address: addr.street_address,
      city: addr.city,
      state: addr.state,
      postal_code: addr.postal_code,
      is_default: !!addr.is_default,
    });
    setShowAddAddr(true);
    setAddrMsg('');
    setAddrErr('');
  };

  const handleSetDefaultAddress = async (id) => {
    setAddrMsg('');
    setAddrErr('');
    try {
      await api.put(`accounts/addresses/${id}/`, { is_default: true });
      setAddrMsg('Default delivery address updated.');
      fetchAddresses();
    } catch {
      setAddrErr('Failed to update default address.');
    }
  };

  const handleDeleteAddress = async (id) => {
    if (!window.confirm('Delete this saved address?')) return;
    setAddrMsg('');
    setAddrErr('');
    try {
      await api.delete(`accounts/addresses/${id}/`);
      setAddrMsg('Address deleted.');
      fetchAddresses();
    } catch {
      setAddrErr('Failed to delete address.');
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8 space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-black text-slate-900">My Account</h1>
          <p className="text-xs text-slate-500">Manage your profile, saved addresses, security, and shopping activity</p>
        </div>
        <div className="flex flex-wrap gap-2 text-xs font-bold">
          <Link to="/orders" className="px-3.5 py-2 bg-white border border-slate-200 hover:border-[#FFBE00] rounded-xl flex items-center gap-1.5">
            <Package className="w-4 h-4 text-[#B48200]" /> My Orders
          </Link>
          <Link to="/wishlist" className="px-3.5 py-2 bg-white border border-slate-200 hover:border-[#FFBE00] rounded-xl flex items-center gap-1.5">
            <Heart className="w-4 h-4 text-rose-500" /> Wishlist
          </Link>
          <Link to="/cart" className="px-3.5 py-2 bg-white border border-slate-200 hover:border-[#FFBE00] rounded-xl flex items-center gap-1.5">
            <ShoppingBag className="w-4 h-4 text-[#B48200]" /> My Cart
          </Link>
        </div>
      </div>

      {mustChangePassword && (
        <div role="alert" className="p-4 bg-amber-50 border border-amber-300 rounded-2xl flex items-center gap-3 text-xs font-bold text-amber-900">
          <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0" />
          <span>You are using a temporary password. Please update your password in the Account Security section below.</span>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Profile Info Card */}
        <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
          <div className="flex items-center space-x-3 pb-3 border-b border-slate-100">
            {avatar ? (
              <img src={resolveMediaUrl(avatar)} alt="Profile" onError={handleImageError} className="w-12 h-12 rounded-full object-cover border border-[#FFBE00]" />
            ) : (
              <div className="w-12 h-12 rounded-full bg-[#FFFBEB] text-[#B48200] border border-[#FFBE00] flex items-center justify-center font-bold">
                <User className="w-6 h-6" />
              </div>
            )}
            <div>
              <h2 className="text-sm font-bold text-slate-900">Personal Information</h2>
              <p className="text-xs text-slate-500">Username: <span className="font-mono font-bold">{user?.username}</span></p>
            </div>
          </div>

          {profileSaved && (
            <div role="status" className="p-2.5 bg-emerald-100 text-emerald-800 text-xs font-bold rounded-xl flex items-center gap-1.5">
              <Check className="w-4 h-4" /> Profile updated successfully!
            </div>
          )}

          <form onSubmit={handleProfileSave} className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label htmlFor="prof-fname" className="block text-xs font-semibold text-slate-700 mb-1">First Name</label>
                <input id="prof-fname" type="text" autoComplete="given-name" value={firstName} onChange={(e) => setFirstName(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]" />
              </div>
              <div>
                <label htmlFor="prof-lname" className="block text-xs font-semibold text-slate-700 mb-1">Last Name</label>
                <input id="prof-lname" type="text" autoComplete="family-name" value={lastName} onChange={(e) => setLastName(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]" />
              </div>
            </div>

            <div>
              <label htmlFor="prof-email" className="block text-xs font-semibold text-slate-700 mb-1">Email Address</label>
              <input id="prof-email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]" />
            </div>

            <div>
              <label htmlFor="prof-phone" className="block text-xs font-semibold text-slate-700 mb-1">Phone Number</label>
              <input id="prof-phone" type="tel" autoComplete="tel" value={phone} onChange={(e) => setPhone(e.target.value)} className="w-full text-xs p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]" />
            </div>

            <div>
              <label htmlFor="prof-avatar" className="block text-xs font-semibold text-slate-700 mb-1">Profile Photo URL</label>
              <input id="prof-avatar" type="url" value={avatar} onChange={(e) => setAvatar(e.target.value)} placeholder="https://..." className="w-full text-xs p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]" />
            </div>

            <button type="submit" className="px-6 py-2.5 bg-[#FFBE00] hover:bg-[#E5A800] text-[#0B0B0C] font-black rounded-xl text-xs shadow-md transition">
              Save Profile Changes
            </button>
          </form>
        </div>

        {/* Account Security & Change Password */}
        <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
          <div className="flex items-center space-x-3 pb-3 border-b border-slate-100">
            <div className="w-10 h-10 rounded-full bg-slate-900 text-[#FFBE00] flex items-center justify-center">
              <Lock className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-sm font-bold text-slate-900">Account Security &amp; Password</h2>
              <p className="text-xs text-slate-500">
                Google Sign-In: <strong className={user?.google_linked ? 'text-emerald-600' : 'text-slate-600'}>{user?.google_linked ? 'Linked' : 'Not Linked'}</strong>
              </p>
            </div>
          </div>

          {pwdMsg && <div role="status" className="p-2.5 bg-emerald-100 text-emerald-800 text-xs font-bold rounded-xl">{pwdMsg}</div>}
          {pwdErr && <div role="alert" className="p-2.5 bg-rose-50 text-rose-800 border border-rose-200 text-xs font-bold rounded-xl">{pwdErr}</div>}

          <form onSubmit={handlePasswordChange} className="space-y-3">
            <div>
              <label htmlFor="sec-cur-pwd" className="block text-xs font-semibold text-slate-700 mb-1">Current Password</label>
              <input
                id="sec-cur-pwd"
                type="password"
                autoComplete="current-password"
                required
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                className="w-full text-xs p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
              />
            </div>
            <div>
              <label htmlFor="sec-new-pwd" className="block text-xs font-semibold text-slate-700 mb-1">New Password</label>
              <input
                id="sec-new-pwd"
                type="password"
                autoComplete="new-password"
                minLength={8}
                required
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                className="w-full text-xs p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
              />
            </div>
            <div>
              <label htmlFor="sec-confirm-pwd" className="block text-xs font-semibold text-slate-700 mb-1">Confirm New Password</label>
              <input
                id="sec-confirm-pwd"
                type="password"
                autoComplete="new-password"
                minLength={8}
                required
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className="w-full text-xs p-2.5 border border-slate-300 rounded-xl outline-none focus:border-[#FFBE00]"
              />
            </div>
            <button type="submit" className="px-6 py-2.5 bg-slate-900 hover:bg-black text-white font-bold rounded-xl text-xs transition flex items-center gap-1.5">
              <ShieldCheck className="w-4 h-4 text-[#FFBE00]" />
              <span>Update Password</span>
            </button>
          </form>
        </div>
      </div>

      {/* Saved Addresses Card */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-slate-100">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-full bg-[#FFFBEB] text-[#B48200] border border-[#FFBE00]/30 flex items-center justify-center font-bold">
              <MapPin className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-sm font-bold text-slate-900">Saved Delivery Addresses</h2>
              <p className="text-xs text-slate-500">Stored securely in PostgreSQL for 1-click checkout</p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => {
              setEditingAddrId(null);
              setNewAddr({ full_name: '', phone: '', street_address: '', city: '', state: '', postal_code: '', is_default: true });
              setShowAddAddr(!showAddAddr);
            }}
            className="text-xs font-bold text-[#B48200] hover:text-amber-800 flex items-center gap-1"
          >
            <Plus className="w-3.5 h-3.5" /> Add New Address
          </button>
        </div>

        {addrMsg && <div role="status" className="p-2.5 bg-emerald-100 text-emerald-800 text-xs font-bold rounded-xl">{addrMsg}</div>}
        {addrErr && <div role="alert" className="p-2.5 bg-rose-50 text-rose-800 border border-rose-200 text-xs font-bold rounded-xl">{addrErr}</div>}

        {showAddAddr && (
          <form onSubmit={handleSaveAddress} className="p-4 bg-slate-50 rounded-xl border border-slate-200 space-y-3">
            <p className="text-xs font-bold text-slate-800">{editingAddrId ? 'Edit Shipping Address' : 'Add New Shipping Address'}</p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <input type="text" placeholder="Full Name" autoComplete="name" required value={newAddr.full_name} onChange={(e) => setNewAddr({ ...newAddr, full_name: e.target.value })} className="text-xs p-2 border border-slate-300 rounded-lg bg-white" />
              <input type="tel" placeholder="Mobile Phone" autoComplete="tel" required value={newAddr.phone} onChange={(e) => setNewAddr({ ...newAddr, phone: e.target.value })} className="text-xs p-2 border border-slate-300 rounded-lg bg-white" />
            </div>
            <textarea rows="2" placeholder="Street address, Flat, Area" autoComplete="street-address" required value={newAddr.street_address} onChange={(e) => setNewAddr({ ...newAddr, street_address: e.target.value })} className="w-full text-xs p-2 border border-slate-300 rounded-lg bg-white" />
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
              <input type="text" placeholder="City" autoComplete="address-level2" required value={newAddr.city} onChange={(e) => setNewAddr({ ...newAddr, city: e.target.value })} className="text-xs p-2 border border-slate-300 rounded-lg bg-white" />
              <input type="text" placeholder="State" autoComplete="address-level1" required value={newAddr.state} onChange={(e) => setNewAddr({ ...newAddr, state: e.target.value })} className="text-xs p-2 border border-slate-300 rounded-lg bg-white" />
              <input type="text" placeholder="PIN Code" autoComplete="postal-code" inputMode="numeric" required value={newAddr.postal_code} onChange={(e) => setNewAddr({ ...newAddr, postal_code: e.target.value })} className="text-xs p-2 border border-slate-300 rounded-lg bg-white" />
            </div>
            <label className="flex items-center gap-2 text-xs font-semibold text-slate-700 cursor-pointer">
              <input type="checkbox" checked={!!newAddr.is_default} onChange={(e) => setNewAddr({ ...newAddr, is_default: e.target.checked })} />
              <span>Set as default delivery address</span>
            </label>
            <div className="flex gap-2">
              <button type="submit" className="px-4 py-1.5 bg-[#FFBE00] text-black rounded-lg text-xs font-black">{editingAddrId ? 'Update Address' : 'Save Address'}</button>
              <button type="button" onClick={() => { setShowAddAddr(false); setEditingAddrId(null); }} className="px-4 py-1.5 bg-slate-200 text-slate-700 rounded-lg text-xs font-bold">Cancel</button>
            </div>
          </form>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {addresses.length === 0 ? (
            <p className="text-xs text-slate-500 py-4">No addresses added yet.</p>
          ) : (
            addresses.map((a) => (
              <div key={a.id} className="p-3.5 bg-slate-50 rounded-xl border border-slate-200 text-xs space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-900">{a.full_name}</span>
                  {a.is_default && <span className="text-[10px] font-bold bg-amber-100 text-amber-900 px-2 py-0.5 rounded">Default</span>}
                </div>
                <p className="text-slate-600">{a.street_address}, {a.city}, {a.state} - {a.postal_code}</p>
                <p className="text-slate-500">Phone: {a.phone}</p>
                <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-200/70">
                  {!a.is_default && (
                    <button type="button" onClick={() => handleSetDefaultAddress(a.id)} className="text-[11px] font-bold text-[#B48200] hover:underline">
                      Set Default
                    </button>
                  )}
                  <button type="button" onClick={() => handleEditAddress(a)} className="text-slate-600 hover:text-blue-600 inline-flex items-center gap-1 font-semibold" aria-label="Edit address">
                    <Edit2 className="w-3.5 h-3.5" /> Edit
                  </button>
                  <button type="button" onClick={() => handleDeleteAddress(a.id)} className="text-slate-400 hover:text-rose-600 inline-flex items-center gap-1 font-semibold" aria-label="Delete address">
                    <Trash2 className="w-3.5 h-3.5" /> Delete
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Recently Viewed */}
      {recentlyViewed.length > 0 && (
        <div className="space-y-4">
          <h2 className="text-lg font-black text-slate-900 flex items-center gap-2">
            <Clock className="w-5 h-5 text-[#B48200]" /> Recently Viewed Products
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {recentlyViewed.slice(0, 4).map((p) => (
              <ProductCard key={`prof-rv-${p.id}`} product={p} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default ProfilePage;
