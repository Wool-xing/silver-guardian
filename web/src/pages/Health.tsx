import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { elders, medications } from "../api";

export default function Health() {
  const { t } = useTranslation();
  const [elderList, setElderList] = useState<any[]>([]);
  const [selectedElder, setSelectedElder] = useState("");
  const [medList, setMedList] = useState<any[]>([]);
  const [medLogs, setMedLogs] = useState<Record<string, any[]>>({});
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ drug_name: "", dosage: "", frequency: "daily_8am", reminder_times: "08:00" });

  useEffect(() => { elders.list().then(setElderList); }, []);

  const loadMeds = async (elderId: string) => {
    const m = await medications.list(elderId);
    setMedList(m);
    for (const med of m) {
      const logs = await medications.logs(med.id);
      setMedLogs((prev) => ({ ...prev, [med.id]: logs }));
    }
  };

  useEffect(() => { if (selectedElder) loadMeds(selectedElder); }, [selectedElder]);

  const create = async () => {
    if (!selectedElder) return;
    await medications.create({
      elder_id: selectedElder, drug_name: form.drug_name, dosage: form.dosage,
      frequency: form.frequency, reminder_times: form.reminder_times.split(",").map((s: string) => s.trim()),
    });
    setShowForm(false);
    setForm({ drug_name: "", dosage: "", frequency: "daily_8am", reminder_times: "08:00" });
    loadMeds(selectedElder);
  };

  const logTaken = async (medId: string) => { await medications.logTaken(medId); loadMeds(selectedElder); };
  const deleteMed = async (medId: string) => { if (!confirm(t("health.confirmDelete"))) return; await medications.delete(medId); loadMeds(selectedElder); };

  const todayStr = new Date().toISOString().slice(0, 10);

  const freqOptions = [
    { value: "daily_8am", label: t("health.freq.daily8am") },
    { value: "twice_daily", label: t("health.freq.twiceDaily") },
    { value: "three_daily", label: t("health.freq.threeDaily") },
    { value: "weekly", label: t("health.freq.weekly") },
  ];

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold text-gray-800">{t("nav.health")}</h2>
      </div>

      <div className="mb-4">
        <select value={selectedElder} onChange={(e) => setSelectedElder(e.target.value)} className="px-3 py-2 border border-gray-200 rounded-lg text-sm">
          <option value="">{t("health.selectElder")}</option>
          {elderList.map((e) => <option key={e.id} value={e.id}>{e.name}</option>)}
        </select>
      </div>

      {selectedElder && (
        <>
          <div className="flex justify-between items-center mb-4">
            <h3 className="font-medium text-gray-800">{t("health.medPlan")}</h3>
            <button onClick={() => setShowForm(!showForm)} className="px-3 py-1.5 bg-rose-600 text-white text-xs rounded-lg hover:bg-rose-700">
              {showForm ? t("common.cancel") : t("health.addMed")}
            </button>
          </div>

          {showForm && (
            <div className="bg-white rounded-xl border border-gray-100 p-4 mb-4 grid grid-cols-2 gap-3">
              <input value={form.drug_name} onChange={(e) => setForm({ ...form, drug_name: e.target.value })} className="col-span-2 px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("health.drugName")} />
              <input value={form.dosage} onChange={(e) => setForm({ ...form, dosage: e.target.value })} className="px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("health.dosage")} />
              <select value={form.frequency} onChange={(e) => setForm({ ...form, frequency: e.target.value })} className="px-3 py-2 border border-gray-200 rounded-lg text-sm">
                {freqOptions.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
              </select>
              <input value={form.reminder_times} onChange={(e) => setForm({ ...form, reminder_times: e.target.value })} className="col-span-2 px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("health.reminderTimes")} />
              <button onClick={create} className="px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">{t("common.save")}</button>
            </div>
          )}

          {medList.length === 0 && <p className="text-center py-8 text-gray-400">{t("health.empty")}</p>}

          <div className="space-y-3">
            {medList.map((m) => {
              const logs = medLogs[m.id] || [];
              const takenToday = logs.some((l: any) => l.taken_at?.startsWith(todayStr));
              return (
                <div key={m.id} className={`bg-white rounded-xl border border-gray-100 p-4 ${takenToday ? "border-l-4 border-l-green-400" : ""}`}>
                  <div className="flex justify-between items-start">
                    <div>
                      <h4 className="font-medium text-gray-800">{m.drug_name} <span className="text-xs text-gray-400">{m.dosage}</span></h4>
                      <p className="text-xs text-gray-400 mt-1">{m.frequency} · {t("health.reminder")}: {m.reminder_times?.join(", ")}</p>
                    </div>
                    <div className="flex gap-2">
                      {!takenToday && <button onClick={() => logTaken(m.id)} className="text-xs px-2 py-1 bg-green-100 text-green-700 rounded hover:bg-green-200">{t("health.markTaken")}</button>}
                      {takenToday && <span className="text-xs text-green-600">{t("health.takenToday")}</span>}
                      <button onClick={() => deleteMed(m.id)} className="text-xs text-gray-400 hover:text-red-500">{t("common.delete")}</button>
                    </div>
                  </div>
                  {logs.length > 0 && (
                    <div className="mt-2 flex gap-2 flex-wrap">
                      {logs.slice(0, 7).map((l: any, i: number) => (
                        <span key={i} className="text-xs bg-gray-50 rounded px-1.5 py-0.5 text-gray-500">
                          {new Date(l.taken_at).toLocaleDateString(navigator.language || "en")}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </>
      )}

      {!selectedElder && <p className="text-center py-12 text-gray-400">{t("health.selectElderHint")}</p>}
    </div>
  );
}
