import { useEffect, useState } from "react";
type ToastType = "success" | "error" | "info";
interface ToastItem { id: number; type: ToastType; message: string; }
let toastId = 0; const listeners = new Set<(t: ToastItem) => void>();
export function showToast(type: ToastType, message: string) { const item = { id: ++toastId, type, message }; listeners.forEach(fn => fn(item)); }
export default function ToastContainer() { const [toasts, setToasts] = useState<ToastItem[]>([]); useEffect(() => { const fn = (t: ToastItem) => { setToasts(prev => [...prev, t]); setTimeout(() => setToasts(prev => prev.filter(x => x.id !== t.id)), 3000); }; listeners.add(fn); return () => { listeners.delete(fn); }; }, []); if (toasts.length === 0) return null; const colors: Record<ToastType, string> = { success: "bg-green-600", error: "bg-red-600", info: "bg-blue-600" }; return <div className="fixed top-4 right-4 z-50 flex flex-col gap-2" role="status" aria-live="polite">{toasts.map(t => (<div key={t.id} role="alert" className={`${colors[t.type]} text-white px-4 py-2 rounded-lg shadow-lg text-sm max-w-xs`}>{t.message}</div>))}</div>; }
