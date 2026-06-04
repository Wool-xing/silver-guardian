import { useState, useEffect, useCallback } from 'react';

let _currency = 'CNY';
let _fetched = false;

export function useCurrency() {
  const [currency, setCurrency] = useState(_currency);

  useEffect(() => {
    if (_fetched) return;
    _fetched = true;
    const token = localStorage.getItem('token') || localStorage.getItem('access_token');
    if (!token) return;
    fetch('/api/auth/me/currency', {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((r) => r.json())
      .then((d) => {
        if (d.preferred) {
          _currency = d.preferred;
          setCurrency(d.preferred);
        }
      })
      .catch(() => {});
  }, []);

  const format = useCallback(
    (amount: number, compact?: boolean) => {
      try {
        if (compact && amount >= 10000) {
          return new Intl.NumberFormat(navigator.language, {
            style: 'currency',
            currency,
            notation: 'compact',
            maximumFractionDigits: 1,
          }).format(amount);
        }
        return new Intl.NumberFormat(navigator.language, {
          style: 'currency',
          currency,
          minimumFractionDigits: 0,
          maximumFractionDigits: 2,
        }).format(amount);
      } catch {
        return `${currency} ${amount.toFixed(2)}`;
      }
    },
    [currency],
  );

  return { currency, format };
}
