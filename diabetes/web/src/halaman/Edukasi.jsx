import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { BookOpen, Plus } from 'lucide-react'
import { Kartu, tombolUtama } from '../komponen/Kartu'
import { Piring } from '../komponen/Ilustrasi'
import { api } from '../api'
import { desimal, persen, ribuan } from '../format'

function Lipat({ judul, children, buka = false }) {
  return (
    <details open={buka} className="group rounded-xl border border-garis bg-white dark:border-white/10 dark:bg-white/[.03]">
      <summary className="flex cursor-pointer list-none items-center justify-between gap-4 px-5 py-4 font-semibold [&::-webkit-details-marker]:hidden">
        {judul}
        <Plus className="size-5 shrink-0 text-abu transition group-open:rotate-45" />
      </summary>
      <div className="space-y-3 px-5 pb-5 leading-relaxed text-abu dark:text-slate-300">{children}</div>
    </details>
  )
}

function TentangModel() {
  const [m, setM] = useState(null)
  useEffect(() => { api.model().then(setM).catch(() => {}) }, [])
  if (!m) return <p>Memuat…</p>
  const u = m.uji
  return (<>
    <p><b className="text-tinta dark:text-white">Data.</b> CDC Diabetes Health Indicators (UCI Machine Learning
      Repository, id 891): {ribuan(m.baris_data)} jawaban survei kesehatan BRFSS dari orang dewasa di Amerika Serikat.
      Label 1 berarti responden pradiabetes atau diabetes ({desimal(m.persen_positif, 2)}% data). Ada {ribuan(m.duplikat)} baris
      yang jawabannya persis sama, jadi data dibagi 80/20 per kombinasi jawaban supaya tidak bocor ke data uji.</p>
    <p><b className="text-tinta dark:text-white">Model.</b> LightGBM, dipilih dari perbandingan dengan regresi logistik,
      random forest, dan XGBoost lewat validasi silang 5 lipatan. Empat pertanyaan yang khas Amerika tidak dipakai, sehingga
      ROC-AUC validasi silang turun dari {desimal(m.roc_auc_cv_21)} menjadi {desimal(m.roc_auc_cv_app)}. Angka risiko
      dikalibrasi dengan regresi isotonik (Brier score {desimal(u.brier_mentah)} → {desimal(u.brier_kalibrasi)}).</p>
    <p><b className="text-tinta dark:text-white">Hasil di {ribuan(m.jumlah_uji)} data uji.</b> ROC-AUC {desimal(u.roc_auc)}.
      Dengan batas skrining {persen(m.ambang_risiko)}, model menandai {ribuan(u.matriks.tp)} dari{' '}
      {ribuan(u.matriks.tp + u.matriks.fn)} penderita (recall {persen(u.recall)}); dari semua yang ditandai,{' '}
      {persen(u.precision)} memang penderita. Batas dipilih supaya sedikit penderita yang terlewat, dengan konsekuensi
      banyak orang sehat ikut disarankan cek.</p>
    <p><b className="text-tinta dark:text-white">Batasan.</b> Data berasal dari Amerika Serikat dan berupa jawaban survei,
      bukan hasil lab. Riwayat keluarga, gula darah, dan lingkar pinggang tidak ada di data. Peminum alkohol berat dan
      orang yang belum cek kolesterol tampak berisiko lebih rendah di data; karena bukan sebab-akibat, dua faktor ini tidak
      pernah ditampilkan sebagai hal yang menurunkan risiko.</p>
    <div className="grid gap-4 pt-2 sm:grid-cols-2">
      <figure><img src="/grafik/roc.png" alt="Kurva ROC model di data uji" className="rounded-lg border border-garis bg-white" />
        <figcaption className="mt-1 text-center text-xs">Kurva ROC di data uji</figcaption></figure>
      <figure><img src="/grafik/kalibrasi.png" alt="Grafik kalibrasi risiko di data uji" className="rounded-lg border border-garis bg-white" />
        <figcaption className="mt-1 text-center text-xs">Kalibrasi risiko di data uji</figcaption></figure>
      <figure className="sm:col-span-2"><img src="/grafik/shap.png" alt="Ringkasan SHAP pengaruh tiap faktor" className="mx-auto max-h-[460px] rounded-lg border border-garis bg-white" />
        <figcaption className="mt-1 text-center text-xs">Pengaruh tiap faktor (SHAP, 3.000 data uji)</figcaption></figure>
    </div>
    <p className="text-xs">Model: {m.file_model}</p>
  </>)
}

export default function Edukasi() {
  return (
    <div className="mx-auto max-w-3xl px-5 py-8 md:py-10">
      <Kartu className="p-6 md:p-8">
        <div className="flex items-start gap-3">
          <BookOpen className="mt-1 size-7 shrink-0 text-hijau-600" />
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Edukasi Diabetes</h1>
            <p className="mt-1 text-abu dark:text-slate-400">Pengertian, gejala, dan cara mencegahnya, serta cara kerja model di aplikasi ini.</p>
          </div>
        </div>
        <Piring className="mt-6 w-full" />

        <div className="mt-6 space-y-3">
          <Lipat judul="Apa itu diabetes?" buka>
            <p>Diabetes adalah penyakit kronis yang terjadi ketika pankreas tidak menghasilkan cukup insulin, atau ketika
              tubuh tidak bisa memakai insulin yang dihasilkannya dengan efektif. Akibatnya, kadar gula darah menjadi tinggi.</p>
            <p>Lebih dari 95% penderita diabetes mengidap diabetes tipe 2 (WHO).</p>
          </Lipat>
          <Lipat judul="Apa itu pradiabetes?">
            <p>Pada pradiabetes, kadar gula darah lebih tinggi dari normal, tetapi belum cukup tinggi untuk didiagnosis
              diabetes tipe 2. Pradiabetes menaikkan risiko diabetes tipe 2, penyakit jantung, dan stroke, dan bisa
              berlangsung bertahun-tahun tanpa gejala yang jelas (CDC).</p>
          </Lipat>
          <Lipat judul="Gejala yang perlu diwaspadai">
            <ul className="list-disc space-y-1 pl-5">
              <li>Sering merasa sangat haus</li>
              <li>Lebih sering buang air kecil dari biasanya</li>
              <li>Penglihatan kabur</li>
              <li>Mudah lelah</li>
              <li>Berat badan turun tanpa disengaja</li>
            </ul>
            <p>Gejala diabetes tipe 2 bisa ringan dan baru disadari setelah beberapa tahun (WHO). Karena itu, cara terbaik
              untuk mengetahuinya adalah pemeriksaan rutin dan tes gula darah di fasilitas kesehatan.</p>
          </Lipat>
          <Lipat judul="Cara mencegah diabetes tipe 2">
            <ul className="list-disc space-y-1 pl-5">
              <li>Mencapai dan menjaga berat badan sehat.</li>
              <li>Aktif bergerak dengan intensitas sedang minimal 150 menit per minggu.</li>
              <li>Makan makanan sehat, hindari gula dan lemak jenuh. WHO menyarankan sayur dan buah minimal 400 gram sehari dan
                gula bebas kurang dari 10% asupan energi harian.</li>
              <li>Tidak merokok.</li>
            </ul>
          </Lipat>
          <Lipat judul="Tentang model di aplikasi ini"><TentangModel /></Lipat>
        </div>

        <div className="mt-6 text-xs leading-relaxed text-abu dark:text-slate-400">
          <p className="font-semibold">Sumber</p>
          <p>WHO. (2026). <i>Diabetes</i> [fact sheet]. WHO. (2026). <i>Healthy diet</i> [fact sheet].
            CDC. (2024). <i>Prediabetes: Your chance to prevent type 2 diabetes</i>.</p>
        </div>
        <Link to="/skrining" className={`${tombolUtama} mt-6 w-full`}>Mulai Skrining</Link>
      </Kartu>
    </div>
  )
}
