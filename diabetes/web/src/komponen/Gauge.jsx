import { persen } from '../format'

// Cincin risiko. Garis kecil menandai batas skrining (ambang).
export default function Gauge({ risiko, ambang, waspada }) {
  const r = 78
  const keliling = 2 * Math.PI * r
  const isi = Math.min(Math.max(risiko, 0.004), 1) * keliling
  const sudut = ambang * 360 - 90
  const rad = (sudut * Math.PI) / 180
  const titik = (jari) => [100 + jari * Math.cos(rad), 100 + jari * Math.sin(rad)]
  const [x1, y1] = titik(r - 13)
  const [x2, y2] = titik(r + 13)
  const warna = waspada ? '#D97706' : '#1F7A56'
  return (
    <figure className="relative mx-auto size-52 shrink-0">
      <svg viewBox="0 0 200 200" className="size-full" aria-hidden="true">
        <circle cx="100" cy="100" r={r} fill="none" stroke="currentColor" strokeWidth="14"
          className="text-hijau-50 dark:text-white/10" />
        <circle cx="100" cy="100" r={r} fill="none" stroke={warna} strokeWidth="14" strokeLinecap="round"
          strokeDasharray={`${isi} ${keliling}`} transform="rotate(-90 100 100)"
          style={{ transition: 'stroke-dasharray .9s ease-out' }} />
        <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="currentColor" strokeWidth="3" strokeLinecap="round"
          className="text-tinta dark:text-white" />
      </svg>
      <figcaption className="absolute inset-0 flex flex-col items-center justify-center text-center">
        <span className="text-[2.6rem] font-extrabold leading-none tracking-tight">{persen(risiko)}</span>
        <span className="mt-2 text-sm leading-tight text-abu dark:text-slate-400">Perkiraan<br />risiko</span>
      </figcaption>
    </figure>
  )
}
