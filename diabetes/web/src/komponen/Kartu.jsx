export function Kartu({ className = '', children, ...lain }) {
  return (
    <div {...lain}
      className={`rounded-2xl border border-garis bg-white shadow-[0_1px_2px_rgba(16,40,30,.04),0_8px_24px_-12px_rgba(16,40,30,.12)] dark:border-white/10 dark:bg-[#13201B] ${className}`}>
      {children}
    </div>
  )
}

export function Lencana({ waspada, className = '' }) {
  return waspada ? (
    <span className={`inline-flex rounded-full bg-amber-100 px-3 py-1 text-sm font-semibold text-amber-800 dark:bg-amber-400/15 dark:text-amber-300 ${className}`}>
      Perlu cek gula darah
    </span>
  ) : (
    <span className={`inline-flex rounded-full bg-hijau-100 px-3 py-1 text-sm font-semibold text-hijau-700 dark:bg-hijau-500/15 dark:text-hijau-300 ${className}`}>
      Di bawah batas
    </span>
  )
}

export const tombolUtama =
  'inline-flex items-center justify-center gap-2 rounded-full bg-hijau-600 px-6 py-3 font-semibold text-white shadow-[0_8px_20px_-8px_rgba(31,122,86,.7)] transition hover:bg-hijau-700 active:translate-y-px disabled:opacity-60'
export const tombolGaris =
  'inline-flex items-center justify-center gap-2 rounded-full border border-garis bg-white px-6 py-3 font-semibold text-tinta transition hover:border-hijau-300 hover:bg-hijau-50 dark:border-white/15 dark:bg-transparent dark:text-slate-100 dark:hover:bg-white/5'
