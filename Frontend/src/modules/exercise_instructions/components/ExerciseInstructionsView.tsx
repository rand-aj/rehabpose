"use client";

import Image from "next/image";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { ROUTES } from "@/core/routes";

interface CameraSetupGuide {
  distance_m: string;
  angle_deg: string;
  lighting_lux: string;
  framing_notes: string;
}

interface ExerciseDefinition {
  id: string;
  name: string;
  description: string;
  standing_posture: string;
  execution_steps: string[];
  camera_setup: CameraSetupGuide;
  illustration_url?: string;
}

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000/api";

export function ExerciseInstructionsView() {
  const params = useSearchParams();
  const exerciseId = params.get("exercise") ?? "elbow_flexion";
  const sessionUrl = `${ROUTES.SESSION}?exercise=${exerciseId}`;

  const [exercise, setExercise] = useState<ExerciseDefinition | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    fetch(`${API_URL}/exercises/${exerciseId}`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data: ExerciseDefinition | null) => {
        if (active) {
          setExercise(data);
          setLoading(false);
        }
      })
      .catch(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [exerciseId]);

  const setupCards = [
    {
      title: "Pozisyon",
      image: "/images/instructions/position.svg",
      badge: null as string | null,
      text:
        exercise?.standing_posture ??
        "Dik durun ve vücudunuzun ve kolunuzun net bir şekilde görünür olmasını sağlayın.",
    },
    {
      title: "Aydınlatma",
      image: "/images/instructions/lighting.svg",
      badge: "Normal Oda Işığı",
      text: "Odanın iyi aydınlatıldığından emin olun ve vücudunuzun net görünmesi için güçlü gölgelerden kaçının.",
    },
    {
      title: "Kamera",
      image: "/images/instructions/camera.svg",
      badge: exercise
        ? `${exercise.camera_setup.distance_m} · ${exercise.camera_setup.angle_deg}`
        : "1.5 - 2.8 m · 0 - 45 derece",
      text:
        exercise?.camera_setup.framing_notes ??
        "Kamerayı sabit bir yüzeye uygun yüksekliğe yerleştirin; üst vücudunuz ve kolunuz kadrajın içinde olsun.",
    },
  ];

  return (
    <main className="rehab-grid-bg min-h-screen flex items-center justify-center px-6 py-10">
      <div className="w-full max-w-4xl">
        {/* Stepper */}
        <div className="flex items-center justify-center gap-2 text-xs font-semibold mb-7">
          <span className="px-3 py-1 rounded-full bg-white/80 text-slate-500 border border-slate-200">
            1. Egzersiz Seçimi
          </span>
          <span className="text-slate-300">—</span>
          <span className="px-3 py-1 rounded-full bg-blue-600 text-white shadow-xs">
            2. Hazırlık
          </span>
          <span className="text-slate-300">—</span>
          <span className="px-3 py-1 rounded-full bg-white/80 text-slate-400 border border-slate-200">
            3. Canlı Seans
          </span>
        </div>

        <div className="text-center mb-8">
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900">
            Başlamadan Önce
          </h1>
          {exercise && (
            <p className="text-sm font-medium text-blue-600 mt-1.5">
              {exercise.name}
            </p>
          )}
          {loading && (
            <p className="text-xs text-slate-400 mt-1.5">
              Egzersiz bilgileri yükleniyor…
            </p>
          )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-5 mb-6">
          {setupCards.map((card) => (
            <div
              key={card.title}
              className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm flex flex-col items-center text-center"
            >
              <Image
                src={card.image}
                alt={card.title}
                width={160}
                height={120}
                className="w-36 h-28 object-contain mb-4"
              />
              <h2 className="text-base font-bold text-slate-900 mb-1.5">
                {card.title}
              </h2>
              {card.badge && (
                <span className="inline-block px-2.5 py-0.5 mb-2 rounded-full bg-blue-50 text-blue-700 border border-blue-100 text-[11px] font-semibold">
                  {card.badge}
                </span>
              )}
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                {card.text}
              </p>
            </div>
          ))}
        </div>

        <p className="text-center text-sm text-slate-500 mb-6">
          Başlangıç pozisyonunda durun ve kamera algılaması ile kalibrasyonu bekleyin. Sağ veya sol kolunuzla serbestçe başlayabilirsiniz.
        </p>

        <div className="flex items-center justify-center gap-4">
          <Link
            href={ROUTES.EXERCISES}
            className="px-6 py-3 rounded-xl border border-slate-300 bg-white text-slate-700 text-sm font-semibold hover:bg-slate-100 transition-colors"
          >
            Geri
          </Link>
          <Link
            href={sessionUrl}
            className="px-8 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold shadow-md shadow-blue-200 transition-colors"
          >
            Egzersize Başla
          </Link>
        </div>
      </div>
    </main>
  );
}
