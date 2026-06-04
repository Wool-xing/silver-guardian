import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { elders, alerts } from "../api";

export default function SafetyCenter() {
  const { t } = useTranslation();
  const [elderList, setElderList] = useState<any[]>([]);
  const [selectedElder, setSelectedElder] = useState("");
  const [alertList, setAlertList] = useState<any[]>([]);
  const [blacklist, setBlacklist] = useState<string[]>([]);
  const [whitelist, setWhitelist] = useState<string[]>([]);
  const [newBlack, setNewBlack] = useState("");
  const [newWhite, setNewWhite] = useState("");
  const [geoAlert, setGeoAlert] = useState(false);
  const [fraudPhone, setFraudPhone] = useState("");
  const [fraudSms, setFraudSms] = useState("");
  const [fraudResult, setFraudResult] = useState<any>(null);

  useEffect(() => { elders.list().then(setElderList); }, []);
  useEffect(() => { if (selectedElder) alerts.list(selectedElder).then(setAlertList); }, [selectedElder]);

  const checkFraudCall = async () => {
    if (!selectedElder || !fraudPhone) return;
    const r = await alerts.fraudCheck({ elder_id: selectedElder, check_type: "call", content: fraudPhone });
    setFraudResult(r); setFraudPhone("");
  };

  const checkFraudSms = async () => {
    if (!selectedElder || !fraudSms) return;
    const r = await alerts.fraudCheck({ elder_id: selectedElder, check_type: "sms", content: fraudSms });
    setFraudResult(r); setFraudSms("");
  };

  const resolveAlert = async (id: string) => {
    await alerts.resolve(id);
    if (selectedElder) alerts.list(selectedElder).then(setAlertList);
  };

  return (
    <div>
      <h2 className="text-2xl font-bold text-gray-800 mb-6">{t("nav.safety")}</h2>

      <div className="mb-4">
        <select value={selectedElder} onChange={(e) => setSelectedElder(e.target.value)} className="px-3 py-2 border border-gray-200 rounded-lg text-sm">
          <option value="">{t("safety.selectElder")}</option>
          {elderList.map((e) => <option key={e.id} value={e.id}>{e.name}</option>)}
        </select>
      </div>

      {selectedElder && (
        <>
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div className="bg-white rounded-xl border border-gray-100 p-4">
              <h3 className="font-medium text-gray-800 mb-3">{t("safety.fraudCallCheck")}</h3>
              <div className="flex gap-2">
                <input value={fraudPhone} onChange={(e) => setFraudPhone(e.target.value)} className="flex-1 px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("safety.enterPhone")} />
                <button onClick={checkFraudCall} className="px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">{t("safety.check")}</button>
              </div>
            </div>
            <div className="bg-white rounded-xl border border-gray-100 p-4">
              <h3 className="font-medium text-gray-800 mb-3">{t("safety.fraudSmsCheck")}</h3>
              <div className="flex gap-2">
                <input value={fraudSms} onChange={(e) => setFraudSms(e.target.value)} className="flex-1 px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("safety.pasteSms")} />
                <button onClick={checkFraudSms} className="px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">{t("safety.analyze")}</button>
              </div>
            </div>
          </div>

          {fraudResult && (
            <div className={`rounded-lg p-3 mb-4 ${fraudResult.is_suspicious ? "bg-red-50 text-red-700" : "bg-green-50 text-green-700"}`}>
              <p className="text-sm font-medium">
                {fraudResult.risk_level === "high" || fraudResult.risk_level === "critical" ? t("safety.scamDetected", { type: fraudResult.risk_level, score: fraudResult.signal_count }) :
                 fraudResult.is_suspicious ? t("safety.suspicious", { reason: fraudResult.reason, score: fraudResult.signal_count }) : t("safety.noRisk")}
              </p>
              <button onClick={() => setFraudResult(null)} className="text-xs underline mt-1">{t("common.close")}</button>
            </div>
          )}

          <div className="grid grid-cols-2 gap-4 mb-6">
            <div className="bg-white rounded-xl border border-gray-100 p-4">
              <h3 className="font-medium text-gray-800 mb-3">{t("safety.blacklist")}</h3>
              <div className="flex gap-2 mb-3">
                <input value={newBlack} onChange={(e) => setNewBlack(e.target.value)} className="flex-1 px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("safety.addPhone")} />
                <button onClick={() => { if (newBlack) { setBlacklist([...blacklist, newBlack]); setNewBlack(""); } }} className="px-3 py-2 bg-gray-100 text-gray-600 text-sm rounded-lg">{t("safety.add")}</button>
              </div>
              {blacklist.map((n, i) => <p key={i} className="text-xs text-gray-500 py-1">{n} <button onClick={() => setBlacklist(blacklist.filter((_, j) => j !== i))} className="text-red-400 ml-2">{t("safety.remove")}</button></p>)}
            </div>
            <div className="bg-white rounded-xl border border-gray-100 p-4">
              <h3 className="font-medium text-gray-800 mb-3">{t("safety.whitelist")}</h3>
              <div className="flex gap-2 mb-3">
                <input value={newWhite} onChange={(e) => setNewWhite(e.target.value)} className="flex-1 px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("safety.addSafePhone")} />
                <button onClick={() => { if (newWhite) { setWhitelist([...whitelist, newWhite]); setNewWhite(""); } }} className="px-3 py-2 bg-gray-100 text-gray-600 text-sm rounded-lg">{t("safety.add")}</button>
              </div>
              {whitelist.map((n, i) => <p key={i} className="text-xs text-gray-500 py-1">{n} <button onClick={() => setWhitelist(whitelist.filter((_, j) => j !== i))} className="text-red-400 ml-2">{t("safety.remove")}</button></p>)}
            </div>
          </div>

          <div className="bg-white rounded-xl border border-gray-100 p-4 mb-6">
            <h3 className="font-medium text-gray-800 mb-3">{t("safety.geoFence")}</h3>
            <label className="flex items-center gap-2 text-sm text-gray-600">
              <input type="checkbox" checked={geoAlert} onChange={(e) => setGeoAlert(e.target.checked)} />
              {t("safety.geoFenceDesc")}
            </label>
            <p className="text-xs text-gray-400 mt-2">{t("safety.geoFenceHint")}</p>
          </div>

          {alertList.length > 0 && (
            <div>
              <h3 className="font-medium text-gray-800 mb-3">{t("safety.alertHistory")}</h3>
              <div className="space-y-2">
                {alertList.map((a) => (
                  <div key={a.id} className={`rounded-lg p-3 flex justify-between items-center ${a.is_resolved ? "bg-gray-50" : a.severity === "critical" ? "bg-red-50" : "bg-amber-50"}`}>
                    <div>
                      <span className="text-sm">{a.title}</span>
                      <span className="text-xs text-gray-400 ml-2">{new Date(a.created_at).toLocaleDateString(navigator.language || "en")}</span>
                    </div>
                    {!a.is_resolved && <button onClick={() => resolveAlert(a.id)} className="text-xs px-2 py-1 bg-white rounded border border-gray-200 hover:bg-gray-100">{t("safety.resolved")}</button>}
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}

      {!selectedElder && <p className="text-center py-12 text-gray-400">{t("safety.selectElderHint")}</p>}
    </div>
  );
}
