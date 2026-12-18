import { useEffect, useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import { ChartColumn, CircleCheck, History, Lightbulb, LoaderCircle, Pencil, RotateCcw, TriangleAlert } from 'lucide-react'
import Gauge from '../komponen/Gauge'
import { Apel } from '../komponen/Ilustrasi'
import { Kartu, Lencana, tombolGaris, tombolUtama } from '../komponen/Kartu'
import { api } from '../api'
import { jam, persen, tanggal } from '../format'

// saran umum pencegahan diabetes tipe 2 dari WHO (lihat halaman Edukasi untuk sumbernya)
const TIPS = [
  'Aktif bergerak dengan intensitas sedang minimal 150 menit per minggu.',
  'Makan sayur dan buah setiap hari, minimal 400 gram sehari.',
  'Batasi gula tambahan, termasuk minuman manis.',
  'Jaga berat badan di rentang sehat.',
  'Tidak merokok.',
]

function Faktor({ faktor }) {
  const maks = Math.max(...faktor.map((f) => Math.abs(f.shap)))
  return (
    <ul className="space-y-3">
      {faktor.map((f) => {
        const naik = f.arah === 'naik'
        return (
          <li key={f.fitur}>
            <div className="flex items-baseline justify-between gap-3 text-[15px]">
              <span>{f.teks}</span>
              <span className={`shrink-0 text-xs font-semibold ${naik ? 'text-amber-700 dark:text-amber-300' : 'text-hijau-700 dark:text-hijau-300'}`}>
                {naik ? 'menaikkan' : 'menurunkan'}
              </span>
            </div>
            <div className="mt-1.5 h-2 rounded-full bg-slate-100 dark:bg-white/10">
              <div className={`h-full rounded-full ${naik ? 'bg-amber-500' : 'bg-hijau-500'}`}
                style={{ width: `${Math.max(6, (Math.abs(f.shap) / maks) * 100)}%` }} />
            </div>
          </li>
        )
      })}
    </ul>
  )
}

export default function Hasil() {
  const { id } = useParams()
  const lokasi = useLocation()
  const pindah = useNavigate()
  const [h, setH] = useState(lokasi.state?.hasil ?? null)
  const [galatMuat, setGalat] = useState(null)
  const idSah = /^\d+$/.test(id)
  const galat = idSah ? galatMuat : 'Hasil skrining tidak ditemukan'

  useEffect(() => {
    if (!idSah || (h && String(h.id) === id)) return
    api.detail(id).then(setH).catch((e) => setGalat(e.message))
  }, [id]) // eslint-disable-line react-hooks/exhaustive-deps

  if (galat) return (
    <div className="mx-auto max-w-xl px-5 py-20 text-center">
      <p className="text-lg font-semibold">{galat}</p>
      <Link to="/riwayat" className={`${tombolGaris} mt-6`}>Ke riwayat</Link>
    </div>
  )
  if (!h) return <div className="grid place-items-center py-32"><LoaderCircle className="size-8 animate-spin text-hijau-600" /></div>

  const batas = persen(h.ambang_risiko)
  const orang = h.orang_per_100 >= 1 ? `sekitar ${h.orang_per_100} orang` : 'kurang dari 1 orang'
  const naik = h.faktor.filter((f) => f.arah === 'naik').length

  return (
    <div className="mx-auto max-w-6xl px-5 py-8 md:py-10">
      <div className="grid gap-6 lg:grid-cols-[1fr_300px]">
        <div className="space-y-6">
          <Kartu className="muncul p-6 md:p-8">
            <div className="flex flex-col items-center gap-8 md:flex-row md:items-center">
              <Gauge risiko={h.risiko} ambang={h.ambang_risiko} waspada={h.waspada} />
              <div>
                <p className="text-sm text-abu dark:text-slate-400">
                  Hasil skrining {tanggal(h.dibuat)}, pukul {jam(h.dibuat)}
                </p>
                <h1 className="mt-1 flex items-start gap-3 text-2xl font-bold tracking-tight md:text-[1.75rem]">
                  {h.waspada
                    ? <TriangleAlert className="mt-1 size-7 shrink-0 text-amber-600" />
                    : <CircleCheck className="mt-1 size-7 shrink-0 fill-hijau-600 text-white dark:text-[#13201B]" />}
                  {h.waspada ? 'Anda disarankan cek gula darah' : 'Risiko Anda di bawah batas skrining'}
                </h1>
                <p className="mt-3 leading-relaxed text-abu dark:text-slate-300">
                  Perkiraan risiko Anda <b className="text-tinta dark:text-white">{persen(h.risiko)}</b>,{' '}
                  {h.waspada ? 'di atas' : 'di bawah'} batas skrining aplikasi ini ({batas}). Artinya, dari 100 orang
                  di data dengan jawaban mirip Anda, {orang} punya diabetes atau pradiabetes. Rata-rata seluruh
                  data: {persen(h.rata_data)}.
                </p>
                <p className="mt-2 text-sm text-abu dark:text-slate-400">
                  Hasil ini bukan diagnosis. Diabetes hanya bisa dipastikan lewat tes gula darah.
                </p>
              </div>
            </div>
          </Kartu>

          <Kartu className="muncul bg-slate-50/60 p-6 [animation-delay:.05s] dark:bg-[#13201B]">
            <h2 className="flex items-center gap-2 text-lg font-bold"><ChartColumn className="size-5 text-hijau-600" /> Detail hasil</h2>
            <dl className="mt-4 grid gap-5 sm:grid-cols-3">
              <div>
                <dt className="text-sm text-abu dark:text-slate-400">Status</dt>
                <dd className="mt-1.5"><Lencana waspada={h.waspada} /></dd>
              </div>
              <div>
                <dt className="text-sm text-abu dark:text-slate-400">Batas skrining</dt>
                <dd className="mt-1.5 font-semibold">Risiko {batas}</dd>
              </div>
              <div>
                <dt className="text-sm text-abu dark:text-slate-400">BMI</dt>
                <dd className="mt-1.5 font-semibold">{h.bmi.toFixed(1).replace('.', ',')} ({h.kategori_bmi})</dd>
              </div>
            </dl>
            <h3 className="mt-6 font-semibold">Yang perlu Anda lakukan</h3>
            <ul className="mt-2 list-disc space-y-1 pl-5 text-abu dark:text-slate-300">
              {h.waspada ? (<>
                <li>Periksa gula darah di puskesmas, klinik, atau laboratorium. Hanya tes ini yang bisa memastikan.</li>
                <li>Sebutkan hasil skrining ini saat periksa, termasuk jawaban yang Anda isi.</li>
              </>) : (<>
                <li>Tetap cek gula darah secara berkala.</li>
                <li>Kalau ada keluarga kandung dengan diabetes, periksa lebih awal. Riwayat keluarga tidak ditanyakan di sini, padahal ikut menaikkan risiko.</li>
              </>)}
            </ul>
            {h.catatan_bmi_asia && (
              <p className="mt-4 rounded-xl bg-amber-50 p-3 text-sm text-amber-900 dark:bg-amber-400/10 dark:text-amber-200">
                BMI Anda {h.bmi.toFixed(1).replace('.', ',')}. Untuk orang Asia, WHO menyarankan waspada mulai BMI 23,
                karena risiko diabetes sudah meningkat sebelum BMI 25.
              </p>
            )}
          </Kartu>

          <Kartu className="muncul p-6 [animation-delay:.1s]">
            <h2 className="text-lg font-bold">Kenapa hasilnya begini</h2>
            <p className="mt-1 text-sm text-abu dark:text-slate-400">
              Enam jawaban yang paling memengaruhi hasil Anda, diurutkan dari pengaruh terbesar.
              {naik > 0 && ` ${naik} di antaranya membuat risiko lebih tinggi dari rata-rata.`}
            </p>
            <div className="mt-5"><Faktor faktor={h.faktor} /></div>
            <p className="mt-5 text-xs text-abu dark:text-slate-400">
              Pengaruh tiap jawaban dihitung dengan SHAP. Ini pola di data survei, bukan bukti sebab-akibat.
            </p>
          </Kartu>

          <div className="flex flex-col gap-3 sm:flex-row">
            <Link to="/skrining" className={`${tombolUtama} flex-1`}><RotateCcw className="size-5" /> Skrining Lagi</Link>
            <button type="button" className={`${tombolGaris} flex-1`} onClick={() => pindah('/skrining', { state: { jawaban: h.jawaban } })}>
              <Pencil className="size-4" /> Ubah Jawaban
            </button>
            <Link to="/riwayat" className={`${tombolGaris} flex-1`}><History className="size-5" /> Lihat Riwayat</Link>
          </div>
        </div>

        <aside className="muncul relative h-fit overflow-hidden rounded-2xl bg-hijau-50 p-6 pb-28 [animation-delay:.15s] dark:bg-hijau-500/10">
          <h2 className="flex items-center gap-2 font-bold"><Lightbulb className="size-5 text-hijau-600" /> Tips menjaga kesehatan</h2>
          <ul className="mt-4 space-y-3">
            {TIPS.map((t) => (
              <li key={t} className="flex gap-3 text-[15px] leading-snug">
                <CircleCheck className="mt-0.5 size-5 shrink-0 text-hijau-600" /> {t}
              </li>
            ))}
          </ul>
          <p className="mt-4 text-xs text-abu dark:text-slate-400">Sumber: WHO. Rinciannya di halaman Edukasi.</p>
          <Apel className="absolute -bottom-3 right-3 w-24" />
        </aside>
      </div>
    </div>
  )
}
