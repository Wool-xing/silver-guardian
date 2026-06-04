import { NavLink, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { auth } from "../api";
import ToastContainer from "./Toast";

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-colors ${isActive ? "bg-rose-50 text-rose-700 font-medium" : "text-gray-600 hover:bg-gray-50"}`;

export default function Layout({ children }: { children: React.ReactNode }) {
  const nav = useNavigate();
  const { t } = useTranslation();
  const logout = () => { auth.logout(); nav("/login"); };

  return (
    <div className="min-h-screen bg-gray-50">
      <ToastContainer />
      <div className="flex">
        <aside className="w-56 min-h-screen bg-white border-r border-gray-100 p-4 flex flex-col">
          <h1 className="text-lg font-bold text-gray-800 mb-6 px-2">Elder Care</h1>
          <nav className="flex flex-col gap-1 flex-1" role="navigation" aria-label="Main navigation">
            <NavLink to="/" end className={linkClass}>{t("nav.dashboard")}</NavLink>
            <NavLink to="/safety" className={linkClass}>{t("nav.safety")}</NavLink>
            <NavLink to="/tasks" className={linkClass}>{t("nav.tasks")}</NavLink>
            <NavLink to="/health" className={linkClass}>{t("nav.health")}</NavLink>
            <NavLink to="/family" className={linkClass}>{t("nav.family")}</NavLink>
            <NavLink to="/settings" className={linkClass}>{t("nav.settings")}</NavLink>
          </nav>
          <button onClick={logout} className="text-sm text-gray-400 hover:text-gray-600 text-left px-2 py-2 mt-4">{t("common.logout")}</button>
        </aside>
        <main className="flex-1 p-6 max-w-4xl">{children}</main>
      </div>
    </div>
  );
}
