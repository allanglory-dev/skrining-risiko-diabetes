import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Activity, ArrowDown, ChartColumn, Heart, ShieldCheck, ClipboardList } from 'lucide-react'
import { AlatGula } from '../komponen/Ilustrasi'
import { tombolUtama } from '../komponen/Kartu'
import { api } from '../api'
import { desimal, ribuan } from '../format'

export default function Beranda() {
  const [m, setM] = useState(null)
  useEffect(() => { api.model().then(setM).catch(() => {}) }, [])

  const fitur = [
    [ChartColumn, 'Model LightGBM', m ? `ROC-AUC ${desimal(m.uji.roc_auc)} di ${ribuan(m.jumlah_uji)} data uji` : 'Diuji pada data terpisah'],
    [ShieldCheck, 'Tanpa nama', 'Riwayat hanya terhubung ke browser ini'],
    [ClipboardList, 'Tiga langkah', 'Data diri, riwayat kesehatan, kebiasaan'],
    [Heart, 'Ada alasannya', 'Faktor paling berpengaruh dihitung dengan SHAP'],
  ]

  return (
    <div className="mx-auto max-w-6xl px-5 pb-16 pt-10 md:pt-14">
      <section className="grid items-center gap-8 md:grid-cols-[1.05fr_1fr]">
        <div className="muncul">
          <span className="inline-flex items-center gap-2 rounded-full bg-hijau-50 px-3 py-1.5 text-sm font-medium text-hijau-700 dark:bg-hijau-500/10 dark:text-hijau-300">
            <Heart className="size-4 fill-current" /> Deteksi dini, hidup lebih sehat
          </span>
          <h1 className="mt-5 text-[2.6rem] font-extrabold leading-[1.08] tracking-tight md:text-[3.4rem]">
            <span className="text-[#4A5A63] dark:text-slate-300">Kenali Risiko</span><br />
            Diabetes Anda<br />
            <span className="text-hijau-600 dark:text-hijau-300">Sekarang Juga</span>
          </h1>
          <p className="mt-5 max-w-md text-lg leading-relaxed text-abu dark:text-slate-300">
            Jawab pertanyaan singkat tentang diri, kesehatan, dan kebiasaan Anda. Model machine learning
            memperkirakan risiko diabetes atau pradiabetes dan memberi tahu apakah Anda perlu cek gula darah.
          </p>
          <div className="mt-8 flex flex-wrap items-center gap-6">
            <Link to="/skrining" className={tombolUtama}>
              <Activity className="size-5" /> Mulai Skrining
            </Link>
            <Link to="/edukasi" className="inline-flex items-center gap-1.5 font-semibold underline underline-offset-4 hover:text-hijau-700 dark:hover:text-hijau-300">
              Pelajari lebih lanjut <ArrowDown className="size-4" />
            </Link>
          </div>
          {m && (
            <p className="mt-6 text-sm text-abu dark:text-slate-400">
              Dilatih dari {ribuan(m.baris_data)} jawaban survei kesehatan CDC. Bukan alat diagnosis.
            </p>
          )}
        </div>
        <AlatGula className="muncul mx-auto w-full max-w-md [animation-delay:.1s]" />
      </section>

      <section className="mt-12 grid grid-cols-1 divide-y divide-garis rounded-2xl border border-garis bg-white sm:grid-cols-2 sm:divide-y-0 lg:grid-cols-4 lg:divide-x dark:divide-white/10 dark:border-white/10 dark:bg-[#13201B]">
        {fitur.map(([Ikon, judul, isi]) => (
          <div key={judul} className="flex items-center gap-4 p-5">
            <span className="grid size-11 shrink-0 place-items-center rounded-full bg-hijau-50 text-hijau-600 dark:bg-hijau-500/10 dark:text-hijau-300">
              <Ikon className="size-5" />
            </span>
            <div>
              <p className="font-semibold">{judul}</p>
              <p className="text-sm text-abu dark:text-slate-400">{isi}</p>
            </div>
          </div>
        ))}
      </section>
    </div>
  )
}
