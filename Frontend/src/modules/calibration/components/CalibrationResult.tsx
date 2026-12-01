import React, { useState } from "react";
import { PersonalizedCalibrationProfile } from "../types/calibration.types";

interface CalibrationResultProps {
  profile: PersonalizedCalibrationProfile;
  onApprove: (approvedTargetROM: number, notes?: string) => void;
  onRecalibrate: () => void;
}

export function CalibrationResult({
  profile,
  onApprove,
  onRecalibrate,
}: CalibrationResultProps) {
  const [targetROM, setTargetROM] = useState<number>(profile.measuredMaxROM);
  const [notes, setNotes] = useState<string>("");
  const [isApproved, setIsApproved] = useState<boolean>(true);

  const percentageOfStandard = Math.round(
    (profile.measuredMaxROM / profile.standardTargetROM) * 100
  );

  const handleSubmit = () => {
    if (!isApproved) {
      alert("Lütfen devam etmeden önce fizyoterapist onay kutusunu işaretleyin.");
      return;
    }
    onApprove(targetROM, notes);
  };

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 md:p-8 shadow-sm max-w-2xl mx-auto">
      {/* Header */}
      <div className="text-center mb-6">
        <span className="inline-block px-3 py-1 bg-emerald-50 text-emerald-700 text-xs font-bold rounded-full mb-2">
          Ölçüm Başarıyla Tamamlandı
        </span>
        <h2 className="text-2xl font-extrabold text-slate-900">
          Kişiselleştirilmiş ROM Kalibrasyon Raporu
        </h2>
        <p className="text-xs text-slate-500 mt-1">
          Egzersiz: <span className="font-semibold text-slate-700">{profile.exerciseName}</span>
        </p>
      </div>

      {/* Comparison Metrics Cards */}
      <div className="grid grid-cols-2 gap-4 mb-6">
        <div className="p-4 rounded-xl bg-blue-50/70 border border-blue-100 text-center">
          <span className="text-xs text-blue-600 font-semibold block mb-1">
            Ölçülen Maksimum Ağrısız ROM
          </span>
          <span className="text-3xl font-black text-blue-700">
            {profile.measuredMaxROM}°
          </span>
          <span className="text-[11px] text-blue-500 block mt-1">
            (Standart hedefin %{percentageOfStandard}'i)
          </span>
        </div>

        <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-center">
          <span className="text-xs text-slate-500 font-semibold block mb-1">
            Standart Sağlıklı Hedef ROM
          </span>
          <span className="text-3xl font-black text-slate-700">
            {profile.standardTargetROM}°
          </span>
          <span className="text-[11px] text-slate-400 block mt-1">
            (Sabit Biyomekanik Eşik)
          </span>
        </div>
      </div>

      {/* Visual Progress Bar */}
      <div className="mb-6 p-4 bg-slate-50 rounded-xl border border-slate-100">
        <div className="flex justify-between text-xs font-semibold text-slate-600 mb-2">
          <span>0°</span>
          <span>Kişisel Kapasite: {profile.measuredMaxROM}°</span>
          <span>Standart: {profile.standardTargetROM}°</span>
        </div>
        <div className="w-full bg-slate-200 h-3 rounded-full overflow-hidden relative">
          <div
            className="bg-blue-600 h-full rounded-full transition-all"
            style={{
              width: `${Math.min(100, (profile.measuredMaxROM / profile.standardTargetROM) * 100)}%`,
            }}
          />
        </div>
      </div>

      {/* Physiotherapist Approval Section */}
      <div className="border-t border-slate-200 pt-6 mb-6">
        <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-600"></span>
          Fizyoterapist İnceleme & Onay Alanı
        </h3>

        {/* Target ROM adjustment */}
        <div className="mb-4">
          <label className="block text-xs font-semibold text-slate-700 mb-1.5">
            Hedef Kabul Edilen Kişisel ROM Eşiği (Derece):
          </label>
          <div className="flex items-center gap-3">
            <input
              type="range"
              min={Math.max(20, profile.measuredMaxROM - 30)}
              max={profile.standardTargetROM}
              value={targetROM}
              onChange={(e) => setTargetROM(Number(e.target.value))}
              className="flex-1 accent-blue-600"
            />
            <span className="text-base font-bold text-blue-700 w-12 text-right">
              {targetROM}°
            </span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">
            Canlı egzersiz oturumunda tekrarların başarılı sayılması için bu açı referans alınacaktır.
          </p>
        </div>

        {/* Notes */}
        <div className="mb-4">
          <label className="block text-xs font-semibold text-slate-700 mb-1.5">
            Klinik Notlar / Kısıtlılık Gözlemi (Opsiyonel):
          </label>
          <textarea
            rows={2}
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="Örn: Sağ omuz hareketinde hafif kompanzasyon mevcut, ağrısız eşik 95° olarak onaylandı."
            className="w-full text-xs p-3 border border-slate-300 rounded-xl bg-slate-50 focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {/* Approval Checkbox */}
        <label className="flex items-start gap-3 p-3 bg-emerald-50/60 border border-emerald-200 rounded-xl cursor-pointer">
          <input
            type="checkbox"
            checked={isApproved}
            onChange={(e) => setIsApproved(e.target.checked)}
            className="mt-0.5 rounded text-emerald-600 focus:ring-emerald-500"
          />
          <span className="text-xs text-emerald-900 font-medium leading-relaxed">
            Bu kişiselleştirilmiş hareket açıklığını (ROM) hastanın ağrısız kapasitesine uygun buluyor ve egzersiz referansı olarak onaylıyorum.
          </span>
        </label>
      </div>

      {/* Action Buttons */}
      <div className="flex items-center justify-between gap-4">
        <button
          onClick={onRecalibrate}
          className="px-5 py-2.5 border border-slate-300 text-slate-700 hover:bg-slate-50 rounded-xl text-xs font-semibold transition-colors cursor-pointer"
        >
          Ölçümü Tekrarla
        </button>

        <button
          onClick={handleSubmit}
          className="flex-1 px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold shadow-md shadow-blue-200 transition-colors cursor-pointer"
        >
          Onayla ve Canlı Seansa Başla →
        </button>
      </div>
    </div>
  );
}
