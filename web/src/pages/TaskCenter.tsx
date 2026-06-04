import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { elders, tasks } from "../api";

export default function TaskCenter() {
  const { t } = useTranslation();
  const [elderList, setElderList] = useState<any[]>([]);
  const [taskList, setTaskList] = useState<any[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [taskType, setTaskType] = useState("hospital_reg");
  const [elderId, setElderId] = useState("");
  const [detail, setDetail] = useState("");

  const taskTypes = [
    { value: "hospital_reg", label: t("dashboard.taskType.registration"), placeholder: t("tasks.hospitalRegPlaceholder"), summary: t("tasks.hospitalRegSummary") },
    { value: "bill_pay", label: t("dashboard.taskType.bill_pay"), placeholder: t("tasks.billPayPlaceholder"), summary: t("tasks.billPaySummary") },
    { value: "ride", label: t("dashboard.taskType.ride"), placeholder: t("tasks.ridePlaceholder"), summary: t("tasks.rideSummary") },
    { value: "shopping", label: t("dashboard.taskType.shopping"), placeholder: t("tasks.shoppingPlaceholder"), summary: t("tasks.shoppingSummary") },
  ];

  const statusLabel: Record<string, string> = {
    completed: t("tasks.statusCompleted"),
    in_progress: t("tasks.statusInProgress"),
    pending: t("tasks.statusPending"),
  };

  const load = async () => {
    const [e, t] = await Promise.all([elders.list(), tasks.list()]);
    setElderList(e); setTaskList(t);
  };
  useEffect(() => { load(); }, []);

  const create = async () => {
    const elder = elderList.find((e) => e.id === elderId);
    const tpl = taskTypes.find((t) => t.value === taskType)!;
    const summary = tpl.summary.replace("{elder}", elder?.name || t("tasks.defaultElder")).replace("{detail}", detail);
    await tasks.create({ elder_id: elderId, task_type: taskType, task_data: { detail, summary } });
    setDetail(""); setShowForm(false);
    load();
  };

  const complete = async (id: string) => { await tasks.complete(id, t("tasks.completedText")); load(); };

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold text-gray-800">{t("nav.tasks")}</h2>
        <button onClick={() => setShowForm(!showForm)} className="px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">
          {showForm ? t("common.cancel") : t("tasks.newTask")}
        </button>
      </div>

      {showForm && (
        <div className="bg-white rounded-xl border border-gray-100 p-4 mb-4 space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <select value={elderId} onChange={(e) => setElderId(e.target.value)} className="px-3 py-2 border border-gray-200 rounded-lg text-sm">
              <option value="">{t("tasks.selectElder")}</option>
              {elderList.map((e) => <option key={e.id} value={e.id}>{e.name}</option>)}
            </select>
            <select value={taskType} onChange={(e) => setTaskType(e.target.value)} className="px-3 py-2 border border-gray-200 rounded-lg text-sm">
              {taskTypes.map((t) => <option key={t.value} value={t.value}>{t.label}</option>)}
            </select>
          </div>
          <input value={detail} onChange={(e) => setDetail(e.target.value)} className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={taskTypes.find((t) => t.value === taskType)?.placeholder} />
          <button onClick={create} className="px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">{t("tasks.createTask")}</button>
        </div>
      )}

      <div className="space-y-2">
        {taskList.map((t) => (
          <div key={t.id} className={`bg-white rounded-xl border border-gray-100 p-4 ${t.status === "completed" ? "opacity-60" : ""}`}>
            <div className="flex justify-between items-start">
              <div>
                <p className="text-sm font-medium text-gray-800">{t.task_data?.summary || t.task_type}</p>
                <p className="text-xs text-gray-400 mt-1">{new Date(t.created_at).toLocaleString(navigator.language || "en")}</p>
              </div>
              <div className="flex gap-2 items-center">
                <span className={`text-xs px-2 py-0.5 rounded-full ${t.status === "completed" ? "bg-green-100 text-green-600" : "bg-amber-100 text-amber-600"}`}>
                  {statusLabel[t.status] || t.status}
                </span>
                {t.status !== "completed" && <button onClick={() => complete(t.id)} className="text-xs px-2 py-1 bg-green-100 text-green-700 rounded hover:bg-green-200">{t("tasks.complete")}</button>}
              </div>
            </div>
            {t.result_summary && <p className="text-xs text-green-600 mt-2">{t.result_summary}</p>}
          </div>
        ))}
        {taskList.length === 0 && <div className="text-center py-12 text-gray-400">{t("tasks.empty")}</div>}
      </div>
    </div>
  );
}
