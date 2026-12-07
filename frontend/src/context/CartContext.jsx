import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import api, { toArray } from '../api/axios';
import { useAuth } from './AuthContext';

const CartContext = createContext();

export const CartProvider = ({ children }) => {
  const { isAuthenticated } = useAuth();
  const [cart, setCart] = useState(null);
  const [items, setItems] = useState([]);
  const [totalItems, setTotalItems] = useState(0);
  const [subtotal, setSubtotal] = useState(0);
  const [originalSubtotal, setOriginalSubtotal] = useState(0);
  const [discountSavings, setDiscountSavings] = useState(0);
  const [deliveryCharge, setDeliveryCharge] = useState(0);
  const [grandTotal, setGrandTotal] = useState(0);
  const [loading, setLoading] = useState(false);

  const fetchCart = useCallback(async () => {
    if (!isAuthenticated) {
      setCart(null);
      setItems([]);
      setTotalItems(0);
      setSubtotal(0);
      setOriginalSubtotal(0);
      setDiscountSavings(0);
      setDeliveryCharge(0);
      setGrandTotal(0);
      return;
    }
    setLoading(true);
    try {
      const res = await api.get('cart/');
      setCart(res.data);
      setItems(toArray(res.data?.items));
      setTotalItems(Number(res.data?.total_items || 0));
      setSubtotal(Number(res.data?.subtotal || 0));
      setOriginalSubtotal(Number(res.data?.original_subtotal || 0));
      setDiscountSavings(Number(res.data?.discount_savings || 0));
      setDeliveryCharge(Number(res.data?.delivery_charge || 0));
      setGrandTotal(Number(res.data?.grand_total || 0));
    } catch {
      setItems([]);
    } finally {
      setLoading(false);
    }
  }, [isAuthenticated]);

  useEffect(() => {
    fetchCart();
  }, [fetchCart]);

  const addToCart = async (productId, quantity = 1, variantId = null) => {
    if (!isAuthenticated) {
      throw new Error('Please login to add products to your cart');
    }
    const payload = { product_id: productId, quantity };
    if (variantId) {
      payload.variant_id = variantId;
    }
    const res = await api.post('cart/add/', payload);
    await fetchCart();
    return res.data;
  };

  const updateQuantity = async (itemId, quantity) => {
    await api.put(`cart/item/${itemId}/`, { quantity });
    await fetchCart();
  };

  const removeItem = async (itemId) => {
    await api.delete(`cart/item/${itemId}/delete/`);
    await fetchCart();
  };

  const clearCart = async () => {
    await api.post('cart/clear/');
    await fetchCart();
  };

  return (
    <CartContext.Provider
      value={{
        cart,
        items,
        totalItems,
        subtotal,
        originalSubtotal,
        discountSavings,
        deliveryCharge,
        grandTotal,
        loading,
        fetchCart,
        addToCart,
        updateQuantity,
        removeItem,
        clearCart,
      }}
    >
      {children}
    </CartContext.Provider>
  );
};

export const useCart = () => useContext(CartContext);
