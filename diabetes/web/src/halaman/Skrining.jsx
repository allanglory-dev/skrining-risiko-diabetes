import { useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { Check, ChevronLeft, ClipboardList, LoaderCircle, Pencil, Play, ArrowRight } from 'lucide-react'
import { Kartu, tombolGaris, tombolUtama } from '../komponen/Kartu'
import { Papan } from '../komponen/Ilustrasi'
import { api } from '../api'

const YA_TIDAK = [[1, 'Ya'], [0, 'Tidak']]
const KESEHATAN = [[1, 'Istimewa'], [2, 'Sangat baik'], [3, 'Baik'], [4, 'Sedang'], [5, 'Buruk']]
const DOKTER = 'Dinyatakan oleh dokter atau tenaga kesehatan.'

const LANGKAH = [
  {
    judul: 'Data diri',
    keterangan: 'Untuk orang dewasa, 18 tahun ke atas. Kalau tidak tahu pasti, isi perkiraan terdekat.',
    medan: [
      { k: 'umur', jenis: 'angka', label: 'Usia', satuan: 'tahun', min: 18, max: 100, contoh: 'Contoh: 45' },
      { k: 'Sex', jenis: 'pilih', label: 'Jenis kelamin', opsi: [[1, 'Laki-laki'], [0, 'Perempuan']] },
      { k: 'tinggi', jenis: 'angka', label: 'Tinggi badan', satuan: 'cm', min: 120, max: 220, contoh: 'Contoh: 160' },
      { k: 'berat', jenis: 'angka', label: 'Berat badan', satuan: 'kg', min: 30, max: 250, contoh: 'Contoh: 60' },
    ],
  },
  {
    judul: 'Riwayat kesehatan',
    keterangan: 'Jawab Ya hanya kalau pernah dinyatakan oleh dokter atau tenaga kesehatan.',
    medan: [
      { k: 'HighBP', jenis: 'pilih', label: 'Punya tekanan darah tinggi?', petunjuk: DOKTER },
      { k: 'HighChol', jenis: 'pilih', label: 'Punya kolesterol tinggi?', petunjuk: DOKTER },
      { k: 'CholCheck', jenis: 'pilih', label: 'Cek kolesterol dalam 5 tahun terakhir?' },
      { k: 'Stroke', jenis: 'pilih', label: 'Pernah mengalami stroke?' },
      { k: 'HeartDiseaseorAttack', jenis: 'pilih', label: 'Punya penyakit jantung koroner atau pernah serangan jantung?' },
      { k: 'DiffWalk', jenis: 'pilih', label: 'Sangat sulit berjalan atau naik tangga?' },
      { k: 'GenHlth', jenis: 'pilih', label: 'Secara umum, bagaimana kesehatan Anda?', opsi: KESEHATAN, lebar: true },
      { k: 'PhysHlth', jenis: 'angka', label: 'Hari kurang sehat secara fisik', satuan: 'hari', min: 0, max: 30,
        contoh: '0 sampai 30', petunjuk: 'Dalam 30 hari terakhir (sakit atau cedera). Isi 0 kalau tidak ada.' },
      { k: 'MentHlth', jenis: 'angka', label: 'Hari kurang sehat secara mental', satuan: 'hari', min: 0, max: 30,
        contoh: '0 sampai 30', petunjuk: 'Dalam 30 hari terakhir (stres, depresi, masalah emosi).' },
    ],
  },
  {
    judul: 'Kebiasaan',
    keterangan: 'Tentang kebiasaan Anda sehari-hari.',
    medan: [
      { k: 'PhysActivity', jenis: 'pilih', label: 'Berolahraga atau aktif bergerak dalam 30 hari terakhir?', petunjuk: 'Di luar pekerjaan.' },
      { k: 'Fruits', jenis: 'pilih', label: 'Makan buah setiap hari?', petunjuk: 'Minimal sekali sehari.' },
      { k: 'Veggies', jenis: 'pilih', label: 'Makan sayur setiap hari?', petunjuk: 'Minimal sekali sehari.' },
      { k: 'Smoker', jenis: 'pilih', label: 'Pernah merokok minimal 100 batang seumur hidup?', petunjuk: '100 batang kira-kira 5 bungkus.' },
      { k: 'HvyAlcoholConsump', jenis: 'pilih', label: 'Peminum alkohol berat?',
        petunjuk: 'Laki-laki lebih dari 14 minuman per minggu, perempuan lebih dari 7.' },
    ],
  },
  { judul: 'Periksa jawaban', keterangan: 'Pastikan semua benar. Pilih Ubah kalau ada yang salah.', medan: [] },
]
const PERIKSA = LANGKAH.length - 1
const SEMUA = LANGKAH.flatMap((l) => l.medan)

function cekMedan(m, v) {
  if (m.jenis === 'angka') {
    const t = String(v ?? '').trim()
    const n = Number(t)
    if (!/^\d+$/.test(t) || n < m.min || n > m.max)
      return `${m.label}: isi angka bulat dari ${m.min} sampai ${m.max} ${m.satuan}.`
    return null
  }
  return v == null ? `${m.label.replace('?', '')}: pilih salah satu.` : null
}

const hitungBmi = (j) => {
  const t = Number(j.tinggi), b = Number(j.berat)
  return t >= 120 && t <= 220 && b >= 30 && b <= 250 ? b / (t / 100) ** 2 : null
}

function MedanAngka({ m, nilai, ubah, galat }) {
  return (
    <div>
      <label htmlFor={m.k} className="block font-semibold">{m.label}</label>
      {m.petunjuk && <p id={`${m.k}-p`} className="mt-0.5 text-sm text-abu dark:text-slate-400">{m.petunjuk}</p>}
      <div className={`mt-2 flex items-center rounded-xl border bg-white transition focus-within:border-hijau-500 focus-within:ring-4 focus-within:ring-hijau-100 dark:bg-white/5 dark:focus-within:ring-hijau-500/20 ${galat ? 'border-red-500' : 'border-garis dark:border-white/15'}`}>
        <input id={m.k} type="number" inputMode="numeric" min={m.min} max={m.max} step="1" placeholder={m.contoh}
          value={nilai ?? ''} onChange={(e) => ubah(m.k, e.target.value)}
          aria-invalid={!!galat} aria-describedby={m.petunjuk ? `${m.k}-p` : undefined}
          className="w-full rounded-xl bg-transparent px-4 py-3 outline-none focus-visible:outline-none placeholder:text-slate-400" />
        <span className="pr-4 text-sm text-abu dark:text-slate-400">{m.satuan}</span>
      </div>
      {galat && <p className="mt-1.5 text-sm font-medium text-red-600 dark:text-red-400">{galat}</p>}
    </div>
  )
}

function MedanPilih({ m, nilai, ubah, galat }) {
  const opsi = m.opsi ?? YA_TIDAK
  return (
    <fieldset className={m.lebar ? 'md:col-span-2' : ''} aria-invalid={!!galat}>
      <legend className="font-semibold">{m.label}</legend>
      {m.petunjuk && <p className="mt-0.5 text-sm text-abu dark:text-slate-400">{m.petunjuk}</p>}
      <div className="mt-2 flex flex-wrap gap-2.5">
        {opsi.map(([v, teks]) => (
          <label key={v}
            className={`flex cursor-pointer items-center gap-2.5 rounded-xl border px-4 py-2.5 transition hover:border-hijau-300 has-[:checked]:border-hijau-600 has-[:checked]:bg-hijau-50 has-[:focus-visible]:ring-4 has-[:focus-visible]:ring-hijau-100 dark:has-[:checked]:bg-hijau-500/10 ${galat ? 'border-red-400' : 'border-garis dark:border-white/15'}`}>
            <input type="radio" name={m.k} value={v} checked={nilai === v} onChange={() => ubah(m.k, v)}
              className="size-4.5 accent-hijau-600" />
            {teks}
          </label>
        ))}
      </div>
      {galat && <p className="mt-1.5 text-sm font-medium text-red-600 dark:text-red-400">{galat}</p>}
    </fieldset>
  )
}

function Ringkasan({ j, keLangkah }) {
  const yt = (k) => (j[k] ? 'Ya' : 'Tidak')
  const bmi = hitungBmi(j)
  const baris = [
    ['Usia', `${j.umur} tahun`, 0],
    ['Jenis kelamin', j.Sex ? 'Laki-laki' : 'Perempuan', 0],
    ['Tinggi dan berat badan', `${j.tinggi} cm, ${j.berat} kg (BMI ${bmi.toFixed(1).replace('.', ',')})`, 0],
    ['Tekanan darah tinggi', yt('HighBP'), 1],
    ['Kolesterol tinggi', yt('HighChol'), 1],
    ['Cek kolesterol 5 tahun terakhir', yt('CholCheck'), 1],
    ['Pernah stroke', yt('Stroke'), 1],
    ['Penyakit jantung', yt('HeartDiseaseorAttack'), 1],
    ['Sangat sulit berjalan', yt('DiffWalk'), 1],
    ['Kesehatan umum', KESEHATAN[j.GenHlth - 1][1], 1],
    ['Hari kurang sehat (30 hari)', `fisik ${j.PhysHlth}, mental ${j.MentHlth}`, 1],
    ['Olahraga atau aktif bergerak', yt('PhysActivity'), 2],
    ['Buah setiap hari', yt('Fruits'), 2],
    ['Sayur setiap hari', yt('Veggies'), 2],
    ['Pernah merokok 100 batang', yt('Smoker'), 2],
    ['Peminum alkohol berat', yt('HvyAlcoholConsump'), 2],
  ]
  return (
    <dl className="divide-y divide-garis rounded-xl border border-garis dark:divide-white/10 dark:border-white/10">
      {baris.map(([label, nilai, ke]) => (
        <div key={label} className="grid grid-cols-[1fr_1fr_auto] items-center gap-3 px-4 py-2.5">
          <dt className="font-medium">{label}</dt>
          <dd className="text-abu dark:text-slate-300">{nilai}</dd>
          <button type="button" onClick={() => keLangkah(ke)} aria-label={`Ubah ${label.toLowerCase()}`}
            className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-sm font-semibold text-hijau-700 hover:bg-hijau-50 dark:text-hijau-300 dark:hover:bg-white/5">
            <Pencil className="size-3.5" /> Ubah
          </button>
        </div>
      ))}
    </dl>
  )
}

export default function Skrining() {
  const lokasi = useLocation()
  const pindah = useNavigate()
  const awal = lokasi.state?.jawaban
  const [j, setJ] = useState(() => (awal ? Object.fromEntries(Object.entries(awal).map(([k, v]) =>
    [k, SEMUA.find((m) => m.k === k)?.jenis === 'angka' ? String(v) : v])) : {}))
  const [langkah, setLangkah] = useState(awal ? PERIKSA : 0)
  const [dariPeriksa, setDariPeriksa] = useState(!!awal)
  const [galat, setGalat] = useState({})
  const [kirim, setKirim] = useState(false)
  const [galatServer, setGalatServer] = useState(null)
  const judulRef = useRef(null)

  useEffect(() => { window.scrollTo({ top: 0 }); judulRef.current?.focus() }, [langkah])

  const L = LANGKAH[langkah]
  const ubah = (k, v) => {
    setJ((lama) => ({ ...lama, [k]: v }))
    setGalat((g) => ({ ...g, [k]: undefined }))
  }
  const keLangkah = (i) => { setGalat({}); setLangkah(i); setDariPeriksa(true) }

  // isian langkah ini dicek dulu; true kalau semuanya benar
  const cekLangkah = () => {
    const g = Object.fromEntries(L.medan.map((m) => [m.k, cekMedan(m, j[m.k])]).filter(([, v]) => v))
    setGalat(g)
    if (Object.keys(g).length) { window.scrollTo({ top: 0, behavior: 'smooth' }); return false }
    return true
  }

  const kembali = () => {
    // saat mengubah jawaban dari ringkasan, Kembali juga menuju ringkasan, jadi isiannya harus dicek dulu
    if (dariPeriksa && langkah < PERIKSA) { if (cekLangkah()) setLangkah(PERIKSA); return }
    setGalat({}); setLangkah(langkah - 1)
  }

  const lanjut = async () => {
    if (langkah < PERIKSA) {
      if (cekLangkah()) setLangkah(dariPeriksa ? PERIKSA : langkah + 1)
      return
    }
    setKirim(true); setGalatServer(null)
    const data = Object.fromEntries(SEMUA.map((m) => [m.k, m.jenis === 'angka' ? Number(j[m.k]) : j[m.k]]))
    try {
      const h = await api.kirim(data)
      pindah(`/hasil/${h.id}`, { state: { hasil: h } })
    } catch (e) {
      setGalatServer(`Hasil belum bisa dihitung: ${e.message}. Pastikan server berjalan, lalu coba lagi.`)
      setKirim(false)
    }
  }

  const daftarGalat = Object.values(galat).filter(Boolean)
  const bmi = hitungBmi(j)

  return (
    <div className="mx-auto max-w-6xl px-5 py-8 md:py-10">
      <Kartu className="grid overflow-hidden md:grid-cols-[300px_1fr]">
        <aside className="relative hidden flex-col bg-gradient-to-b from-hijau-50 to-hijau-100/60 p-7 md:flex dark:from-hijau-800/20 dark:to-transparent">
          <Papan className="mx-auto w-44" />
          <ol className="mt-6 space-y-1" aria-label="Langkah">
            {LANGKAH.map((l, i) => (
              <li key={l.judul} className={`flex items-center gap-3 rounded-xl px-3 py-2.5 ${i === langkah ? 'bg-white font-semibold shadow-sm dark:bg-white/10' : 'text-abu dark:text-slate-400'}`}
                aria-current={i === langkah ? 'step' : undefined}>
                <span className={`grid size-7 place-items-center rounded-full text-sm font-bold ${i < langkah || (dariPeriksa && i < PERIKSA) ? 'bg-hijau-600 text-white' : i === langkah ? 'bg-hijau-100 text-hijau-700 dark:bg-hijau-500/20 dark:text-hijau-300' : 'bg-white/70 dark:bg-white/5'}`}>
                  {i < langkah || (dariPeriksa && i < PERIKSA) ? <Check className="size-4" /> : i + 1}
                </span>
                {l.judul}
              </li>
            ))}
          </ol>
          <blockquote className="mt-auto pt-8 text-[1.05rem] italic leading-relaxed text-tinta/80 dark:text-slate-300">
            “Pemeriksaan dini adalah langkah kecil untuk hidup yang lebih panjang.”
            <span className="mt-4 block h-0.5 w-10 rounded bg-hijau-300" />
          </blockquote>
        </aside>

        <section className="p-6 md:p-10">
          <div className="flex items-start gap-4">
            <span className="grid size-12 shrink-0 place-items-center rounded-2xl bg-hijau-50 text-hijau-600 dark:bg-hijau-500/10 dark:text-hijau-300">
              <ClipboardList className="size-6" />
            </span>
            <div>
              <p className="text-sm font-semibold text-hijau-700 dark:text-hijau-300">
                Langkah {langkah + 1} dari {LANGKAH.length}
              </p>
              <h1 ref={judulRef} tabIndex={-1} className="text-2xl font-bold tracking-tight outline-none md:text-[1.7rem]">
                Formulir Skrining Diabetes: {L.judul}
              </h1>
              <p className="mt-1 text-abu dark:text-slate-400">{L.keterangan}</p>
            </div>
          </div>
          <div className="mt-5 h-1.5 overflow-hidden rounded-full bg-hijau-50 dark:bg-white/10" aria-hidden="true">
            <div className="h-full rounded-full bg-hijau-600 transition-all duration-500" style={{ width: `${((langkah + 1) / LANGKAH.length) * 100}%` }} />
          </div>

          {daftarGalat.length > 0 && (
            <div role="alert" className="galat mt-6 rounded-xl border-2 border-red-500 bg-red-50 p-4 dark:bg-red-500/10">
              <p className="font-bold text-red-700 dark:text-red-300">Ada yang perlu diperbaiki</p>
              <ul className="mt-1 list-disc pl-5 text-sm text-red-700 dark:text-red-300">
                {daftarGalat.map((g) => <li key={g}>{g}</li>)}
              </ul>
            </div>
          )}

          <div className="mt-7">
            {langkah === PERIKSA ? (
              <Ringkasan j={j} keLangkah={keLangkah} />
            ) : (
              <div className="grid gap-x-8 gap-y-6 md:grid-cols-2">
                {L.medan.map((m) => m.jenis === 'angka'
                  ? <MedanAngka key={m.k} m={m} nilai={j[m.k]} ubah={ubah} galat={galat[m.k]} />
                  : <MedanPilih key={m.k} m={m} nilai={j[m.k]} ubah={ubah} galat={galat[m.k]} />)}
                {langkah === 0 && (
                  <div className="rounded-xl bg-hijau-50 px-4 py-3 md:col-span-2 dark:bg-hijau-500/10">
                    <p className="text-sm text-abu dark:text-slate-300">BMI (Indeks Massa Tubuh), dihitung otomatis</p>
                    <p className="text-lg font-bold" aria-live="polite">
                      {bmi ? `${bmi.toFixed(1).replace('.', ',')} kg/m²` : '—'}
                    </p>
                  </div>
                )}
              </div>
            )}
          </div>

          {galatServer && (
            <p role="alert" className="mt-5 rounded-xl bg-red-50 p-3 text-sm text-red-700 dark:bg-red-500/10 dark:text-red-300">{galatServer}</p>
          )}

          <div className="mt-8 flex flex-col-reverse gap-3 sm:flex-row">
            {langkah > 0 && (
              <button type="button" className={tombolGaris} onClick={kembali}>
                <ChevronLeft className="size-5" /> Kembali
              </button>
            )}
            <button type="button" onClick={lanjut} disabled={kirim} className={`${tombolUtama} flex-1`}>
              {langkah === PERIKSA
                ? (kirim ? <><LoaderCircle className="size-5 animate-spin" /> Menghitung…</> : <><Play className="size-4 fill-current" /> Lakukan Skrining</>)
                : <>Lanjut <ArrowRight className="size-5" /></>}
            </button>
          </div>
        </section>
      </Kartu>
    </div>
  )
}
