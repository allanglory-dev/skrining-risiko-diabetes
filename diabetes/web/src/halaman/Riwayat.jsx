import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ChevronLeft, ChevronRight, History, LoaderCircle, Trash2 } from 'lucide-react'
import { Kartu, Lencana, tombolUtama } from '../komponen/Kartu'
import { api } from '../api'
import { jam, persen, tanggal } from '../format'

const PER_HALAMAN = 5

export default function Riwayat() {
  const [data, setData] = useState(null)
  const [galat, setGalat] = useState(null)
  const [hal, setHal] = useState(1)

  const muat = () => api.riwayat().then(setData).catch((e) => setGalat(e.message))
  useEffect(() => { muat() }, [])

  const hapus = async (r) => {
    if (!window.confirm(`Hapus hasil skrining ${tanggal(r.dibuat)} pukul ${jam(r.dibuat)}? Data ini tidak bisa dikembalikan.`)) return
    try { await api.hapus(r.id) } catch (e) { setGalat(e.message) }
    muat()
  }

  const jumlahHal = data ? Math.max(1, Math.ceil(data.length / PER_HALAMAN)) : 1
  // setelah baris terakhir di halaman terakhir dihapus, tampilkan halaman terakhir yang masih ada isinya
  const aktif = Math.min(hal, jumlahHal)
  const tampil = data ? data.slice((aktif - 1) * PER_HALAMAN, aktif * PER_HALAMAN) : []

  return (
    <div className="mx-auto max-w-4xl px-5 py-8 md:py-10">
      <Kartu className="p-6 md:p-8">
        <div className="flex items-start gap-4">
          <History className="mt-1 size-7 shrink-0 text-hijau-600" />
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Riwayat Skrining Anda</h1>
            <p className="mt-1 text-abu dark:text-slate-400">
              Hasil skrining yang pernah dilakukan dari browser ini. Disimpan tanpa nama.
            </p>
          </div>
        </div>

        {galat && <p role="alert" className="mt-6 rounded-xl bg-red-50 p-3 text-red-700 dark:bg-red-500/10 dark:text-red-300">Riwayat belum bisa dimuat atau dihapus: {galat}</p>}
        {!data && !galat && <div className="grid place-items-center py-16"><LoaderCircle className="size-7 animate-spin text-hijau-600" /></div>}

        {data && data.length === 0 && (
          <div className="mt-8 rounded-xl border border-dashed border-garis py-12 text-center dark:border-white/15">
            <p className="font-semibold">Belum ada riwayat</p>
            <p className="mt-1 text-sm text-abu dark:text-slate-400">Hasil skrining Anda akan muncul di sini.</p>
            <Link to="/skrining" className={`${tombolUtama} mt-5`}>Mulai Skrining</Link>
          </div>
        )}

        {data && data.length > 0 && (<>
          <ul className="mt-6 divide-y divide-garis rounded-xl border border-garis sm:hidden dark:divide-white/10 dark:border-white/10">
            {tampil.map((r) => (
              <li key={r.id} className="flex items-center gap-3 px-4 py-3.5">
                <Link to={`/hasil/${r.id}`} className="min-w-0 flex-1">
                  <span className="block text-sm text-abu dark:text-slate-400">{tanggal(r.dibuat)}, {jam(r.dibuat)}</span>
                  <span className="mt-1 flex flex-wrap items-center gap-2">
                    <span className="text-lg font-bold">{persen(r.risiko)}</span>
                    <Lencana waspada={r.waspada} />
                  </span>
                </Link>
                <button type="button" onClick={() => hapus(r)} aria-label={`Hapus hasil ${tanggal(r.dibuat)} pukul ${jam(r.dibuat)}`}
                  className="rounded-lg border border-garis p-2 text-abu hover:border-red-300 hover:text-red-600 dark:border-white/15">
                  <Trash2 className="size-4" />
                </button>
              </li>
            ))}
          </ul>
          <div className="mt-6 hidden overflow-x-auto rounded-xl border border-garis sm:block dark:border-white/10">
            <table className="w-full text-left">
              <thead className="bg-slate-50 text-sm text-abu dark:bg-white/5 dark:text-slate-400">
                <tr>
                  <th className="px-4 py-3 font-semibold">Tanggal</th>
                  <th className="px-4 py-3 font-semibold">Hasil</th>
                  <th className="px-4 py-3 font-semibold">Perkiraan risiko</th>
                  <th className="px-4 py-3 text-right font-semibold">Aksi</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-garis dark:divide-white/10">
                {tampil.map((r) => (
                  <tr key={r.id}>
                    <td className="px-4 py-3.5">{tanggal(r.dibuat)}<span className="ml-2 text-sm text-abu dark:text-slate-400">{jam(r.dibuat)}</span></td>
                    <td className="px-4 py-3.5"><Lencana waspada={r.waspada} /></td>
                    <td className="px-4 py-3.5 font-semibold">{persen(r.risiko)}</td>
                    <td className="px-4 py-3.5">
                      <div className="flex justify-end gap-2">
                        <Link to={`/hasil/${r.id}`} className="rounded-lg border border-garis px-3 py-1.5 text-sm font-semibold hover:bg-hijau-50 dark:border-white/15 dark:hover:bg-white/5">Lihat</Link>
                        <button type="button" onClick={() => hapus(r)} aria-label={`Hapus hasil ${tanggal(r.dibuat)} pukul ${jam(r.dibuat)}`}
                          className="rounded-lg border border-garis p-1.5 text-abu hover:border-red-300 hover:text-red-600 dark:border-white/15">
                          <Trash2 className="size-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {jumlahHal > 1 && (
            <nav className="mt-5 flex justify-center gap-2" aria-label="Halaman riwayat">
              <button className="grid size-9 place-items-center rounded-lg border border-garis disabled:opacity-40 dark:border-white/15" disabled={aktif === 1} onClick={() => setHal(aktif - 1)} aria-label="Sebelumnya"><ChevronLeft className="size-4" /></button>
              {Array.from({ length: jumlahHal }, (_, i) => (
                <button key={i} onClick={() => setHal(i + 1)} aria-current={aktif === i + 1 ? 'page' : undefined}
                  className={`size-9 rounded-lg text-sm font-semibold ${aktif === i + 1 ? 'bg-hijau-600 text-white' : 'border border-garis dark:border-white/15'}`}>{i + 1}</button>
              ))}
              <button className="grid size-9 place-items-center rounded-lg border border-garis disabled:opacity-40 dark:border-white/15" disabled={aktif === jumlahHal} onClick={() => setHal(aktif + 1)} aria-label="Berikutnya"><ChevronRight className="size-4" /></button>
            </nav>
          )}
        </>)}
      </Kartu>
    </div>
  )
}
