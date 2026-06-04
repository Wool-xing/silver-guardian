import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { auth } from "../api";
import ToastContainer, { showToast } from "../components/Toast";

export default function Settings() {
  const { t } = useTranslation();
  const nav = useNavigate();
  const [prefs, setPrefs] = useState({
    anomalyAlert: true,
    fraudAlert: true,
    medicationReminder: true,
    dailyBrief: false,
  });

  const toggle = (k: keyof typeof prefs) => setPrefs({ ...prefs, [k]: !prefs[k] });

  const savePrefs = () => {
    showToast("success", t("settings.prefsSaved"));
  };

  const logout = () => {
    auth.logout();
    nav("/login");
  };

  const alertItems = [
    { key: "anomalyAlert" as const, label: t("settings.alertItems.anomaly"), desc: t("settings.alertItems.anomalyDesc") },
    { key: "fraudAlert" as const, label: t("settings.alertItems.fraud"), desc: t("settings.alertItems.fraudDesc") },
    { key: "medicationReminder" as const, label: t("settings.alertItems.medication"), desc: t("settings.alertItems.medicationDesc") },
    { key: "dailyBrief" as const, label: t("settings.alertItems.dailyBrief"), desc: t("settings.alertItems.dailyBriefDesc") },
  ];

  return (
    <div>
      <ToastContainer />
      <h2 className="text-2xl font-bold text-gray-800 mb-6">{t("settings.title")}</h2>

      <div className="bg-white rounded-xl border border-gray-100 p-5 mb-4">
        <h3 className="font-medium text-gray-800 mb-3">{t("settings.alertNotifications")}</h3>
        <div className="space-y-3">
          {alertItems.map((item) => (
            <label key={item.key} className="flex items-center justify-between py-2 cursor-pointer">
              <div>
                <p className="text-sm font-medium text-gray-700">{item.label}</p>
                <p className="text-xs text-gray-500">{item.desc}</p>
              </div>
              <input
                type="checkbox"
                checked={prefs[item.key]}
                onChange={() => toggle(item.key)}
                className="w-4 h-4 rounded border-gray-300 text-rose-600 focus:ring-rose-500"
              />
            </label>
          ))}
        </div>
        <button onClick={savePrefs} className="mt-4 px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">
          {t("settings.savePrefs")}
        </button>
      </div>

      <div className="bg-white rounded-xl border border-gray-100 p-5 mb-4">
        <h3 className="font-medium text-gray-800 mb-3">{t("settings.emergencyContacts")}</h3>
        <p className="text-xs text-gray-500 mb-3">{t("settings.emergencyDesc")}</p>
        <div className="space-y-2">
          <input className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("settings.namePlaceholder")} />
          <input className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("settings.phonePlaceholder")} />
          <button className="px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">{t("settings.addContact")}</button>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-gray-100 p-5 mb-4">
        <h3 className="font-medium text-gray-800 mb-3">{t("settings.about")}</h3>
        <div className="text-sm text-gray-600 space-y-1">
          <p>{t("settings.appName")}</p>
          <p className="text-xs text-gray-500">{t("settings.appDesc")}</p>
        </div>
        <div className="flex gap-4 mt-3 pt-3 border-t border-gray-100">
          <a href="/privacy" className="text-xs text-rose-600 hover:underline">{t("legal.privacyTitle")}</a>
          <a href="/terms" className="text-xs text-rose-600 hover:underline">{t("legal.termsTitle")}</a>
        </div>
      </div>

      <button onClick={logout} className="w-full px-4 py-3 bg-white border border-red-200 rounded-xl text-red-600 text-sm hover:bg-red-50">
        {t("settings.logout")}
      </button>
    </div>
  );
}
