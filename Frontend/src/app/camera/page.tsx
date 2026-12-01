import Link from "next/link";
import { ROUTES } from "@/core/routes";
import { CameraView } from "@/modules/camera";

export default function CameraPage() {
  return (
    <main className="min-h-screen bg-slate-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <Link
            href={ROUTES.HOME}
            className="inline-flex items-center text-sm font-semibold text-slate-500 hover:text-slate-800 transition-colors gap-2"
          >
            ← Ana Sayfaya Dön
          </Link>
          <span className="text-xs font-semibold tracking-wider text-slate-400 uppercase">
            Kamera ve Takip Önizlemesi
          </span>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
          <h1 className="text-xl font-bold text-slate-900 mb-2">
            Kamera Önizleme ve Pozisyon Doğrulama
          </h1>
          <p className="text-xs text-slate-500 mb-6">
            Egzersiz öncesinde kameranızın üst gövdenizi ve kollarınızı net bir şekilde gördüğünden emin olun.
          </p>

          <CameraView autoStart={true} showControls={true} />
        </div>
      </div>
    </main>
  );
}
