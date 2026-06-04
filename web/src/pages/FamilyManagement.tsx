import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { elders, family } from "../api";

export default function FamilyManagement() {
  const { t } = useTranslation();
  const [elderList, setElderList] = useState<any[]>([]);
  const [selectedElder, setSelectedElder] = useState("");
  const [members, setMembers] = useState<any[]>([]);
  const [showAdd, setShowAdd] = useState(false);
  const [newPhone, setNewPhone] = useState("");
  const [relationship, setRelationship] = useState("child");

  useEffect(() => { elders.list().then(setElderList); }, []);

  const loadMembers = async (elderId: string) => { const m = await family.list(elderId); setMembers(m); };
  useEffect(() => { if (selectedElder) loadMembers(selectedElder); }, [selectedElder]);

  const addMember = async () => {
    if (!selectedElder || !newPhone) return;
    try {
      await family.add(selectedElder, { elder_id: selectedElder, guardian_phone: newPhone, relationship });
      setNewPhone(""); setShowAdd(false);
      loadMembers(selectedElder);
    } catch (e: any) { alert(e.message); }
  };

  const removeMember = async (guardianId: string) => {
    if (!confirm(t("family.confirmRemove"))) return;
    await family.remove(selectedElder, guardianId);
    loadMembers(selectedElder);
  };

  const relationships = [
    { value: "child", label: t("family.relations.child") },
    { value: "spouse", label: t("family.relations.spouse") },
    { value: "sibling", label: t("family.relations.sibling") },
    { value: "caregiver", label: t("family.relations.caregiver") },
    { value: "other", label: t("family.relations.other") },
  ];

  return (
    <div>
      <h2 className="text-2xl font-bold text-gray-800 mb-6">{t("nav.family")}</h2>

      <div className="mb-4">
        <select value={selectedElder} onChange={(e) => setSelectedElder(e.target.value)} className="px-3 py-2 border border-gray-200 rounded-lg text-sm">
          <option value="">{t("family.selectElder")}</option>
          {elderList.map((e) => <option key={e.id} value={e.id}>{e.name}</option>)}
        </select>
      </div>

      {selectedElder && (
        <>
          <div className="flex justify-between items-center mb-4">
            <h3 className="font-medium text-gray-800">{t("family.members")}</h3>
            <button onClick={() => setShowAdd(!showAdd)} className="px-3 py-1.5 bg-rose-600 text-white text-xs rounded-lg hover:bg-rose-700">
              {showAdd ? t("common.cancel") : t("family.addMember")}
            </button>
          </div>

          {showAdd && (
            <div className="bg-white rounded-xl border border-gray-100 p-4 mb-4 space-y-3">
              <input value={newPhone} onChange={(e) => setNewPhone(e.target.value)} className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm" placeholder={t("family.memberPhone")} />
              <select value={relationship} onChange={(e) => setRelationship(e.target.value)} className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm">
                {relationships.map((r) => <option key={r.value} value={r.value}>{r.label}</option>)}
              </select>
              <button onClick={addMember} className="px-4 py-2 bg-rose-600 text-white text-sm rounded-lg hover:bg-rose-700">{t("family.add")}</button>
            </div>
          )}

          <div className="space-y-2">
            {members.map((m) => (
              <div key={m.guardian_id} className="bg-white rounded-xl border border-gray-100 p-4 flex justify-between items-center">
                <div>
                  <p className="text-sm font-medium text-gray-800">{m.guardian_name}</p>
                  <p className="text-xs text-gray-400">{m.guardian_phone} · {m.relationship}</p>
                </div>
                <button onClick={() => removeMember(m.guardian_id)} className="text-xs text-gray-400 hover:text-red-500">{t("family.remove")}</button>
              </div>
            ))}
            {members.length === 0 && <p className="text-center py-8 text-gray-400">{t("family.empty")}</p>}
          </div>

          <div className="mt-6 bg-white rounded-xl border border-gray-100 p-4">
            <h3 className="font-medium text-gray-800 mb-2">{t("family.permissions")}</h3>
            <div className="text-xs text-gray-400 space-y-1">
              <p>{t("family.perms.child")}</p>
              <p>{t("family.perms.spouse")}</p>
              <p>{t("family.perms.caregiver")}</p>
              <p>{t("family.perms.audit")}</p>
            </div>
          </div>
        </>
      )}

      {!selectedElder && <p className="text-center py-12 text-gray-400">{t("family.selectElderHint")}</p>}
    </div>
  );
}
