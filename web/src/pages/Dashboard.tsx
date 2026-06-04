import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, ResponsiveContainer, Tooltip } from "recharts";
import { DashboardSkeleton } from "../components/Skeleton";
import { elders, briefs, alerts, tasks, seed, medications } from "../api";
import { showToast } from "../components/Toast";

const anomalyColor: Record<string, string> = { normal: "text-green-600 bg-green-50", warning: "text-amber-600 bg-amber-50", critical: "text-red-600 bg-red-50", suspicious: "text-orange-600 bg-orange-50" };

const taskIcons: Record<string, string> = {
  registration: "🏥",
  bill_pay: "💰",
  ride: "🚗",
  shopping: "🛒",
};

export default function Dashboard() {
  const { t } = useTranslation();
  const [elderList, setElderList] = useState<any[]>([]);
  const [elderBriefs, setElderBriefs] = useState<Record<string, any[]>>({});
  const [elderAlerts, setElderAlerts] = useState<Record<string, any[]>>({});
  const [elderMeds, setElderMeds] = useState<Record<string, any[]>>({});
  const [taskList, setTaskList] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ name: "", phone: "" });

  const load = async () => {
    try {
      const list = await elders.list();
      setElderList(list);
      const briefsMap: Record<string, any[]> = {};
      const alertsMap: Record<string, any[]> = {};
      const medsMap: Record<string, any[]> = {};
      for (const e of list) {
        try { briefsMap[e.id] = await briefs.list(e.id); } catch {}
        try { const a = await alerts.list(e.id); alertsMap[e.id] = a.filter((x: any) => !x.is_resolved); } catch {}
        try { medsMap[e.id] = await medications.list(e.id); } catch {}
      }
      setElderBriefs(briefsMap);
      setElderAlerts(alertsMap);
      setElderMeds(medsMap);
      try { setTaskList(await tasks.list()); } catch {}
    } catch (e: any) {
      showToast("error", t("dashboard.loadFailed") + e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const createElder = async () => {
    try {
      await elders.create(form);
      setShowForm(false);
      setForm({ name: "", phone: "" });
      showToast("success", t("dashboard.elderCreated"));
      load();
    } catch (e: any) {
      showToast("error", t("dashboard.createFailed") + e.message);
    }
  };

  const totalActiveAlerts = Object.values(elderAlerts).reduce((s, a) => s + a.length, 0);
  const pendingTasks = taskList.filter((t: any) => t.status === "pending").length;

  if (loading) return <DashboardSkeleton />;

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-800">{t("dashboard.title")}</h2>
          <p className="text-sm text-gray-400 mt-0.5">{t("dashboard.subtitle")}</p>
        </div>
        <div className="flex gap-2">
          <button onClick={async () => {
            try {
              let count = 0;
              for (const e of elderList) { await briefs.generate(e.id); count++; }
              if (count > 0) { showToast("success", t("dashboard.briefsRefreshed", { count })); load(); }
              else showToast("info", t("dashboard.noEldersHint"));
            } catch { showToast("error", t("dashboard.aiFailed")); }
          }} className="px-4 py-2 bg-violet-600 text-white text-sm rounded-lg hover:bg-violet-700">
            {t("dashboard.aiBriefAll")}
          </button>
          <button onClick={() => setShowForm(!showForm)} className="px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">
            {showForm ? t("common.cancel") : t("dashboard.addElder")}
          </button>
        </div>
      </div>

      {showForm && (
        <div className="bg-white rounded-xl border border-gray-100 p-4 mb-4 space-y-3">
          <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("dashboard.elderName")} />
          <input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("dashboard.elderPhone")} />
          <button onClick={createElder} className="px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">{t("common.save")}</button>
        </div>
      )}

      <div className="grid grid-cols-4 gap-3 mb-6">
        <div className="bg-white rounded-xl border border-gray-100 p-4">
          <p className="text-xs text-gray-400">{t("dashboard.guardedElders")}</p>
          <p className="text-2xl font-bold text-rose-600">{elderList.length}</p>
        </div>
        <div className="bg-white rounded-xl border border-gray-100 p-4">
          <p className="text-xs text-gray-400">{t("dashboard.pendingAlerts")}</p>
          <p className={`text-2xl font-bold ${totalActiveAlerts > 0 ? "text-red-600" : "text-green-600"}`}>{totalActiveAlerts}</p>
        </div>
        <div className="bg-white rounded-xl border border-gray-100 p-4">
          <p className="text-xs text-gray-400">{t("dashboard.pendingTasks")}</p>
          <p className={`text-2xl font-bold ${pendingTasks > 0 ? "text-amber-600" : "text-green-600"}`}>{pendingTasks}</p>
        </div>
        <div className="bg-white rounded-xl border border-gray-100 p-4">
          <p className="text-xs text-gray-400">{t("dashboard.familyMembers")}</p>
          <p className="text-2xl font-bold text-blue-600">{elderList.length > 0 ? "≥1" : "0"}</p>
        </div>
      </div>

      {elderList.map((elder) => {
        const briefList = elderBriefs[elder.id] || [];
        const activeAlerts = elderAlerts[elder.id] || [];
        const latestBrief = briefList[0];
        const anomalyStatus = latestBrief?.anomaly_flag || "normal";
        const stepsData = briefList
          .filter((b: any) => b.steps)
          .slice(0, 7)
          .reverse()
          .map((b: any) => ({ day: b.brief_date?.slice(5) || "", steps: b.steps }));

        return (
          <div key={elder.id} className="bg-white rounded-xl border border-gray-100 p-5 mb-4">
            <div className="flex justify-between items-start mb-3">
              <div>
                <Link to={`/elders/${elder.id}`} className="font-medium text-lg text-gray-800 hover:text-rose-600">
                  {elder.name}
                </Link>
                <p className="text-xs text-gray-400">{elder.phone} · {elder.address?.slice(0, 10)}...</p>
              </div>
              <span className={`text-xs px-2 py-1 rounded-full ${anomalyColor[anomalyStatus]}`}>
                {t(`dashboard.anomaly.${anomalyStatus}`)}
              </span>
            </div>

            {stepsData.length > 0 && (
              <div className="mb-3">
                <p className="text-xs text-gray-400 mb-1">{t("dashboard.recentSteps")}</p>
                <ResponsiveContainer width="100%" height={100}>
                  <LineChart data={stepsData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f5f5f5" />
                    <XAxis dataKey="day" tick={{ fontSize: 10 }} />
                    <YAxis tick={{ fontSize: 10 }} width={40} />
                    <Tooltip formatter={(v) => [`${v}${t("dashboard.stepsUnit")}`, t("dashboard.steps")]} />
                    <Line type="monotone" dataKey="steps" stroke="#f43f5e" strokeWidth={2} dot={{ r: 3 }} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}

            {latestBrief?.ai_summary ? (
              <p className="text-sm text-gray-600 mb-2">{latestBrief.ai_summary}</p>
            ) : (
              <p className="text-sm text-gray-400 mb-2">{t("dashboard.noBrief")}</p>
            )}

            {elderMeds[elder.id]?.length > 0 && (
              <div className="mb-2 flex flex-wrap gap-1.5">
                {elderMeds[elder.id].slice(0, 3).map((med: any) => (
                  <span key={med.id} className="inline-flex items-center gap-1 text-xs bg-blue-50 text-blue-700 px-2 py-0.5 rounded-full">
                    💊 {med.drug_name} {med.dosage}
                  </span>
                ))}
              </div>
            )}

            {activeAlerts.length > 0 && (
              <div className="mt-2 space-y-1">
                {activeAlerts.slice(0, 3).map((a: any) => (
                  <div key={a.id} className={`text-xs rounded px-2 py-1 ${a.severity === "high" || a.severity === "critical" ? "text-red-600 bg-red-50" : "text-amber-600 bg-amber-50"}`}>
                    {a.title}
                  </div>
                ))}
              </div>
            )}
          </div>
        );
      })}

      {pendingTasks > 0 && (
        <div className="mt-6">
          <div className="flex justify-between items-center mb-3">
            <h3 className="font-medium text-gray-800">{t("dashboard.todoSection")}</h3>
            <Link to="/tasks" className="text-xs text-rose-600">{t("dashboard.viewAll")}</Link>
          </div>
          <div className="space-y-2">
            {taskList.filter((t: any) => t.status === "pending").map((t: any) => (
              <div key={t.id} className="bg-white rounded-lg border border-gray-100 p-3 flex justify-between items-center">
                <div>
                  <span className="text-sm font-medium text-gray-700">
                    {taskIcons[t.task_type] || "📋"} {t(`dashboard.taskType.${t.task_type}`, t.task_type)}
                  </span>
                  <span className="text-xs text-gray-400 ml-2">
                    {t.task_data?.hospital || t.task_data?.summary || t.task_type}
                  </span>
                </div>
                <button
                  onClick={async () => {
                    try {
                      await tasks.complete(t.id, "completed");
                      showToast("success", t("dashboard.taskDone"));
                      load();
                    } catch (e: any) { showToast("error", e.message); }
                  }}
                  className="text-xs px-3 py-1 bg-emerald-100 text-emerald-700 rounded-full hover:bg-emerald-200"
                >
                  {t("dashboard.markComplete")}
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {elderList.length === 0 && (
        <div className="text-center py-16 text-gray-400">
          <p className="text-5xl mb-4">👴</p>
          <p className="mb-2 text-lg font-medium">{t("dashboard.emptyTitle")}</p>
          <p className="mb-6 text-sm">{t("dashboard.emptyDesc")}</p>
          <div className="flex gap-2 justify-center">
            <button onClick={async () => {
              try { await seed.create(); showToast("success", t("dashboard.demoGenerated")); load(); } catch (e: any) { showToast("error", e.message); }
            }} className="px-4 py-2 bg-emerald-600 text-white text-sm rounded-lg hover:bg-emerald-700">
              {t("dashboard.generateDemo")}
            </button>
            <button onClick={() => setShowForm(true)} className="px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">
              {t("dashboard.addManually")}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
