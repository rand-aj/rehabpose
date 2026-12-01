import React from "react";

interface MovementFeedbackProps {
  message: string;
  type?: "info" | "success" | "warning" | "error";
  compensations?: string[];
}

export function MovementFeedback({
  message,
  type = "info",
  compensations = [],
}: MovementFeedbackProps) {
  const getStyle = () => {
    switch (type) {
      case "success":
        return "bg-emerald-50 border-emerald-200 text-emerald-800";
      case "warning":
        return "bg-amber-50 border-amber-200 text-amber-800";
      case "error":
        return "bg-red-50 border-red-200 text-red-800";
      default:
        return "bg-blue-50 border-blue-200 text-blue-800";
    }
  };

  return (
    <div className={`p-4 rounded-2xl border ${getStyle()} shadow-sm`}>
      <div className="flex items-start gap-3">
        <div className="w-5 h-5 mt-0.5 shrink-0 flex items-center justify-center">
          {type === "success" && (
            <svg className="w-5 h-5 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          )}
          {type === "warning" && (
            <svg className="w-5 h-5 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          )}
          {type === "error" && (
            <svg className="w-5 h-5 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          )}
          {type === "info" && (
            <svg className="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          )}
        </div>

        <div className="flex-1">
          <span className="block text-xs font-bold uppercase tracking-wider mb-0.5 opacity-80">
            Canlı Biyomekanik Geri Bildirim
          </span>
          <p className="text-xs md:text-sm font-semibold leading-relaxed">
            {message}
          </p>

          {compensations.length > 0 && (
            <div className="mt-2 pt-2 border-t border-current/20">
              <span className="text-[11px] font-bold block mb-1">
                Tespit Edilen Kompanzasyonlar:
              </span>
              <ul className="list-disc list-inside text-xs space-y-0.5">
                {compensations.map((c, i) => (
                  <li key={i}>{c}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
