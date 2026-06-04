import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { elders, activity, briefs, alerts } from "../api";

export default function ElderDetail() {
  const { t } = useTranslation();
  const { id } = useParams<{ id: string }>();
  const [elder, setElder] = useState<any>(null);
  const [activities, setActivities] = useState<any[]>([]);
  const [briefList, setBriefList] = useState<any[]>([]);
  const [alertList, setAlertList] = useState<any[]>([]);
  const [showSim, setShowSim] = useState(false);
  const [simSteps, setSimSteps] = useState("");
  const [simLocation, setSimLocation] = useState("");

  const anomalyLabel: Record<string, string> = {
    normal: t("dashboard.anomaly.normal"),
    warning: t("dashboard.anomaly.warning"),
    critical: t("dashboard.anomaly.critical"),
  };

  const activityLabel: Record<string, string> = {
    steps: t("elder.activitySteps"),
    location: t("elder.activityLocation"),
    call: t("elder.activityCall"),
    sms: t("elder.activitySms"),
    medication: t("elder.activityMed"),
  };

  const load = async () => {
    if (!id) return;
    const [e, a, b, al] = await Promise.all([
      elders.get(id), activity.list(id), briefs.list(id), alerts.list(id),
    ]);
    setElder(e); setActivities(a); setBriefList(b); setAlertList(al);
  };

  useEffect(() => { load(); }, [id]);

  const simActivity = async () => {
    if (!id) return;
    if (simSteps) await activity.log({ elder_id: id, record_type: "steps", data: { count: Number(simSteps), source: "simulated" } });
    if (simLocation) await activity.log({ elder_id: id, record_type: "location", data: { name: simLocation, timestamp: new Date().toISOString() } });
    setSimSteps(""); setSimLocation(""); setShowSim(false);
    load();
  };

  const generateBrief = async () => {
    if (!id) return;
    await briefs.generate(id);
    load();
  };

  if (!elder) return <div className="text-center py-12 text-gray-400">{t("common.loading")}</div>;

  return (
    <div>
      <div className="flex justify-between items-start mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-800">{elder.name}</h2>
          <p className="text-sm text-gray-400 mt-1">
            {elder.phone} · {elder.address || t("elder.noAddress")} · {t("elder.birthday")}: {elder.birthday || t("elder.noBirthday")}
          </p>
        </div>
        <div className="flex gap-2">
          <button onClick={() => setShowSim(!showSim)} className="px-3 py-1.5 bg-gray-100 text-gray-600 text-xs rounded-lg hover:bg-gray-200">{t("elder.simData")}</button>
          <button onClick={generateBrief} className="px-3 py-1.5 bg-rose-600 text-white text-xs rounded-lg hover:bg-rose-700">{t("elder.generateBrief")}</button>
        </div>
      </div>

      {showSim && (
        <div className="bg-white rounded-xl border border-gray-100 p-4 mb-4 space-y-2">
          <input value={simSteps} onChange={(e) => setSimSteps(e.target.value)} className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("elder.simSteps")} type="number" />
          <input value={simLocation} onChange={(e) => setSimLocation(e.target.value)} className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("elder.simLocation")} />
          <button onClick={simActivity} className="px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">{t("elder.sendSimData")}</button>
        </div>
      )}

      {briefList.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-100 p-4 mb-4">
          <h3 className="font-medium text-gray-800 mb-2">{t("elder.todayBrief")}</h3>
          <p className="text-sm text-gray-600">{briefList[0].ai_summary}</p>
          <span className={`inline-block mt-2 text-xs px-2 py-0.5 rounded-full ${briefList[0].anomaly_flag === "critical" ? "bg-red-100 text-red-600" : briefList[0].anomaly_flag === "warning" ? "bg-amber-100 text-amber-600" : "bg-green-100 text-green-600"}`}>
            {anomalyLabel[briefList[0].anomaly_flag]}
          </span>
        </div>
      )}

      {alertList.length > 0 && (
        <div className="mb-4">
          <h3 className="font-medium text-gray-800 mb-2">{t("elder.alertHistory")}</h3>
          <div className="space-y-2">
            {alertList.map((a) => (
              <div key={a.id} className={`rounded-lg p-3 ${a.is_resolved ? "bg-gray-50" : a.severity === "critical" ? "bg-red-50" : "bg-amber-50"}`}>
                <div className="flex justify-between">
                  <span className="text-sm font-medium">{a.title}</span>
                  <span className="text-xs text-gray-400">{new Date(a.created_at).toLocaleDateString(navigator.language || "en")}</span>
                </div>
                {a.description && <p className="text-xs text-gray-500 mt-1">{a.description}</p>}
              </div>
            ))}
          </div>
        </div>
      )}

      <div>
        <h3 className="font-medium text-gray-800 mb-2">{t("elder.recentActivity")}</h3>
        {activities.length === 0 && <p className="text-sm text-gray-400 py-4">{t("elder.noActivities")}</p>}
        <div className="space-y-2">
          {activities.slice(0, 20).map((a) => (
            <div key={a.id} className="bg-white rounded-lg border border-gray-100 p-3 flex justify-between">
              <div>
                <span className="text-sm font-medium text-gray-700">
                  {activityLabel[a.record_type] || activityLabel.medication}
                </span>
                <span className="text-sm text-gray-500 ml-2">
                  {a.record_type === "steps" ? t("elder.stepCount", { count: a.data?.count || 0 }) : a.record_type === "location" ? (a.data?.name || t("elder.unknown")) : (a.data?.content || "").slice(0, 30)}
                </span>
              </div>
              <span className="text-xs text-gray-400">{new Date(a.recorded_at).toLocaleTimeString(navigator.language || "en")}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
