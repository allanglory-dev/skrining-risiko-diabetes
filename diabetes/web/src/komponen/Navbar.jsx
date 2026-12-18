import { useState } from 'react'
import { NavLink, Link } from 'react-router-dom'
import { Droplet, Menu, Moon, Sun, X } from 'lucide-react'

const MENU = [
  ['/', 'Beranda'],
  ['/skrining', 'Skrining'],
  ['/riwayat', 'Riwayat'],
  ['/edukasi', 'Edukasi'],
]

export function Logo() {
  return (
    <Link to="/" className="flex items-center gap-2 font-bold text-lg tracking-tight">
      <span className="grid size-8 place-items-center rounded-full bg-hijau-50 text-hijau-600 dark:bg-hijau-800/40">
        <Droplet className="size-5 fill-hijau-600" strokeWidth={1.5} />
      </span>
      <span>
        Skrining<span className="text-hijau-600 dark:text-hijau-300">Diabetes</span>
      </span>
    </Link>
  )
}

function TombolTema() {
  const [gelap, setGelap] = useState(() => document.documentElement.classList.contains('dark'))
  const ganti = () => {
    const baru = !gelap
    document.documentElement.classList.toggle('dark', baru)
    localStorage.setItem('tema', baru ? 'gelap' : 'terang')
    setGelap(baru)
  }
  return (
    <button onClick={ganti} aria-label={gelap ? 'Pakai tema terang' : 'Pakai tema gelap'}
      className="grid size-10 place-items-center rounded-full text-abu hover:bg-hijau-50 dark:text-slate-300 dark:hover:bg-white/5">
      {gelap ? <Sun className="size-5" /> : <Moon className="size-5" />}
    </button>
  )
}

const kelasMenu = ({ isActive }) =>
  `relative py-5 text-[15px] transition-colors ${isActive
    ? 'font-semibold text-tinta dark:text-white after:absolute after:inset-x-0 after:bottom-0 after:h-0.5 after:rounded-full after:bg-hijau-600'
    : 'text-abu hover:text-tinta dark:text-slate-400 dark:hover:text-white'}`

export default function Navbar() {
  const [buka, setBuka] = useState(false)
  return (
    <header className="sticky top-0 z-20 border-b border-garis/80 bg-white/85 backdrop-blur dark:border-white/10 dark:bg-[#0E1714]/85">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-5">
        <Logo />
        <nav className="hidden items-center gap-10 md:flex" aria-label="Menu utama">
          {MENU.map(([ke, teks]) => (
            <NavLink key={ke} to={ke} end={ke === '/'} className={kelasMenu}>{teks}</NavLink>
          ))}
        </nav>
        <div className="flex items-center gap-1">
          <TombolTema />
          <button className="grid size-10 place-items-center rounded-full md:hidden" onClick={() => setBuka(!buka)}
            aria-label="Buka menu" aria-expanded={buka}>
            {buka ? <X className="size-5" /> : <Menu className="size-5" />}
          </button>
        </div>
      </div>
      {buka && (
        <nav className="flex flex-col border-t border-garis px-5 pb-3 md:hidden dark:border-white/10" aria-label="Menu">
          {MENU.map(([ke, teks]) => (
            <NavLink key={ke} to={ke} end={ke === '/'} onClick={() => setBuka(false)}
              className={({ isActive }) => `py-3 ${isActive ? 'font-semibold text-hijau-700 dark:text-hijau-300' : 'text-abu'}`}>
              {teks}
            </NavLink>
          ))}
        </nav>
      )}
    </header>
  )
}
