import Link from "next/link";
import { ROUTES } from "@/core/routes";

export default function HomePage() {
  return (
    <main className="rehab-grid-bg relative min-h-screen flex items-center justify-center px-6 py-12 overflow-hidden">
      {/* Decorative Biomechanical Skeleton / Pose Motif in Background */}
      <svg
        aria-hidden="true"
        viewBox="0 0 800 600"
        className="pointer-events-none absolute inset-0 w-full h-full opacity-[0.07]"
        preserveAspectRatio="xMidYMid slice"
      >
        <g stroke="#1d4ed8" strokeWidth="2" fill="none">
          <circle cx="660" cy="140" r="24" />
          <line x1="660" y1="164" x2="660" y2="300" />
          <line x1="620" y1="190" x2="700" y2="190" />
          <line x1="620" y1="190" x2="585" y2="270" />
          <line x1="700" y1="190" x2="745" y2="125" />
          <path d="M 700 250 A 60 60 0 0 0 742 158" strokeDasharray="5 5" />
          <line x1="635" y1="300" x2="685" y2="300" />
          <line x1="635" y1="300" x2="625" y2="430" />
          <line x1="685" y1="300" x2="695" y2="430" />
        </g>
        <g fill="#2563eb">
          <circle cx="660" cy="190" r="5" />
          <circle cx="620" cy="190" r="5" />
          <circle cx="700" cy="190" r="6" />
          <circle cx="745" cy="125" r="5" />
          <circle cx="660" cy="300" r="5" />
        </g>
      </svg>

      <div className="relative z-10 w-full max-w-3xl">
        {/* Top Engineering Brand Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/90 border border-blue-200/80 shadow-xs text-xs font-semibold text-blue-700 mb-5">
            <span className="w-2 h-2 rounded-full bg-blue-600" />
            Gerçek Zamanlı Biyomekanik Hareket Analizi
          </div>

          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-slate-900 mb-2">
            REHAB<span className="text-blue-600">POSE</span>
          </h1>

          <p className="text-xs md:text-sm font-semibold tracking-widest uppercase text-slate-500">
            Rehabilitasyon Egzersizi Değerlendirme Sistemi
          </p>
        </div>

        {/* Main Card */}
        <section className="bg-white/95 backdrop-blur-md border border-slate-200/90 rounded-3xl p-8 md:p-11 shadow-xl shadow-slate-200/70">
          <div className="text-center max-w-xl mx-auto">
            <h2 className="text-2xl md:text-3xl font-bold text-slate-900 mb-3">
              Hareketlerinizi Bilimsel Hassasiyetle Takip Edin
            </h2>

            <p className="text-slate-600 text-base leading-relaxed mb-8">
              Standart web kameranız üzerinden eklem açılarınızı, hareket açıklığınızı (ROM) ve duruş dengenizi gerçek zamanlı analiz edin.
            </p>
          </div>

          {/* 3 Engineering Feature Pillars */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3.5 mb-8">
            <div className="bg-slate-50/90 border border-slate-200/70 rounded-2xl p-4 text-center">
              <div className="text-xs font-bold uppercase tracking-wider text-blue-600 mb-1">
                Eklem &amp; ROM
              </div>
              <div className="text-xs text-slate-600">
                Anlık açı, hız, süre ve tekrar sayımı
              </div>
            </div>

            <div className="bg-slate-50/90 border border-slate-200/70 rounded-2xl p-4 text-center">
              <div className="text-xs font-bold uppercase tracking-wider text-blue-600 mb-1">
                Kalibrasyon
              </div>
              <div className="text-xs text-slate-600">
                Kişiye özel başlangıç duruşu referansı
              </div>
            </div>

            <div className="bg-slate-50/90 border border-slate-200/70 rounded-2xl p-4 text-center">
              <div className="text-xs font-bold uppercase tracking-wider text-blue-600 mb-1">
                Canlı Uyarılar
              </div>
              <div className="text-xs text-slate-600">
                Kamera kalitesi ve duruş geri bildirimi
              </div>
            </div>
          </div>

          {/* Primary CTA */}
          <div className="text-center">
            <Link
              href={ROUTES.EXERCISES}
              className="inline-flex items-center justify-center gap-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold px-10 py-3.5 rounded-xl shadow-lg shadow-blue-600/20 transition-all hover:-translate-y-0.5"
            >
              Egzersize Başla
              <span aria-hidden="true">→</span>
            </Link>
          </div>
        </section>
      </div>
    </main>
  );
}
