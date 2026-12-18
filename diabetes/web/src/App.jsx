import { Route, Routes } from 'react-router-dom'
import Navbar from './komponen/Navbar'
import Beranda from './halaman/Beranda'
import Skrining from './halaman/Skrining'
import Hasil from './halaman/Hasil'
import Riwayat from './halaman/Riwayat'
import Edukasi from './halaman/Edukasi'

export default function App() {
  return (
    <div className="flex min-h-svh flex-col">
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<Beranda />} />
          <Route path="/skrining" element={<Skrining />} />
          <Route path="/hasil/:id" element={<Hasil />} />
          <Route path="/riwayat" element={<Riwayat />} />
          <Route path="/edukasi" element={<Edukasi />} />
          <Route path="*" element={<Beranda />} />
        </Routes>
      </main>
      <footer className="border-t border-garis py-6 text-center text-sm text-abu dark:border-white/10 dark:text-slate-400">
        Hasil skrining bukan diagnosis. Diabetes hanya bisa dipastikan lewat tes gula darah.
      </footer>
    </div>
  )
}
