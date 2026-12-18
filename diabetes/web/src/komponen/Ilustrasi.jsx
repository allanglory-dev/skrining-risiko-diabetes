// Ilustrasi vektor buatan sendiri (tanpa gambar dari internet).

export function AlatGula({ className = '' }) {
  return (
    <svg viewBox="0 0 440 400" className={className} role="img" aria-label="Ilustrasi alat cek gula darah">
      <defs>
        <linearGradient id="badan" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#56636B" />
          <stop offset="1" stopColor="#232C32" />
        </linearGradient>
        <linearGradient id="layar" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#DCE6DF" />
          <stop offset="1" stopColor="#B9C9BF" />
        </linearGradient>
        <linearGradient id="hijauKilap" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#7DDBAA" />
          <stop offset="1" stopColor="#1F7A56" />
        </linearGradient>
        <filter id="bayang" x="-20%" y="-20%" width="140%" height="140%">
          <feDropShadow dx="0" dy="14" stdDeviation="14" floodColor="#1F7A56" floodOpacity=".18" />
        </filter>
      </defs>
      <ellipse cx="225" cy="300" rx="190" ry="52" fill="none" stroke="#BFE0CE" strokeWidth="2.5" />
      <ellipse cx="225" cy="300" rx="150" ry="38" fill="#EEF7F2" className="dark:opacity-10" />

      {/* alat */}
      <g transform="rotate(14 240 190)" filter="url(#bayang)">
        <rect x="160" y="40" width="160" height="250" rx="44" fill="url(#badan)" />
        <rect x="172" y="52" width="136" height="226" rx="36" fill="none" stroke="#7A868D" strokeOpacity=".5" />
        <rect x="182" y="74" width="116" height="112" rx="18" fill="url(#layar)" />
        <text x="240" y="138" textAnchor="middle" fontSize="54" fontWeight="700" fill="#1D2A33"
          fontFamily="ui-monospace, monospace" fontStyle="italic">98</text>
        <text x="240" y="170" textAnchor="middle" fontSize="19" fill="#1D2A33" fontStyle="italic">mg/dL</text>
        <path d="M240 205c0 0-14 17-14 26a14 14 0 0 0 28 0c0-9-14-26-14-26z" fill="#E9EEF0" />
        <rect x="226" y="286" width="28" height="40" rx="3" fill="#F2F4F3" />
        <rect x="233" y="300" width="14" height="18" rx="2" fill="#C5CDD1" />
      </g>

      {/* hati dengan garis denyut */}
      <g transform="translate(20 70)">
        <path d="M60 112C28 88 6 68 6 42 6 22 22 8 40 8c10 0 17 5 20 12 3-7 10-12 20-12 18 0 34 14 34 34 0 26-22 46-54 70z"
          fill="url(#hijauKilap)" />
        <path d="M16 52h22l8-14 10 30 9-22 6 8h22" fill="none" stroke="#fff" strokeWidth="5"
          strokeLinecap="round" strokeLinejoin="round" />
      </g>

      {/* perisai dengan tanda tambah */}
      <g transform="translate(300 200)">
        <path d="M50 4l44 16v34c0 30-20 52-44 62C26 106 6 84 6 54V20z" fill="url(#hijauKilap)" />
        <path d="M50 4l44 16v34c0 30-20 52-44 62z" fill="#fff" opacity=".14" />
        <rect x="42" y="34" width="16" height="48" rx="3" fill="#fff" />
        <rect x="26" y="50" width="48" height="16" rx="3" fill="#fff" />
      </g>
    </svg>
  )
}

export function Papan({ className = '' }) {
  return (
    <svg viewBox="0 0 260 260" className={className} role="img" aria-label="Ilustrasi papan formulir">
      <defs>
        <linearGradient id="papanHijau" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#7DDBAA" />
          <stop offset="1" stopColor="#1F7A56" />
        </linearGradient>
      </defs>
      <circle cx="130" cy="140" r="104" fill="#fff" opacity=".55" />
      <rect x="62" y="44" width="136" height="180" rx="16" fill="#fff" stroke="#BFE0CE" strokeWidth="3" />
      <rect x="98" y="30" width="64" height="28" rx="10" fill="url(#papanHijau)" />
      {[0, 1, 2, 3].map((i) => (
        <g key={i} transform={`translate(82 ${84 + i * 32})`}>
          <rect width="18" height="18" rx="5" fill={i < 2 ? '#1F7A56' : '#EEF7F2'} stroke="#BFE0CE" />
          {i < 2 && <path d="M4.5 9.5l3 3 6-7" stroke="#fff" strokeWidth="2.4" fill="none" strokeLinecap="round" />}
          <rect x="28" y="3" width={i % 2 ? 58 : 76} height="5" rx="2.5" fill="#BFE0CE" />
          <rect x="28" y="12" width={i % 2 ? 40 : 52} height="4" rx="2" fill="#DDEFE5" />
        </g>
      ))}
      <g transform="translate(176 176)">
        <circle r="30" fill="url(#papanHijau)" />
        <path d="M0-15c0 0-11 13-11 20a11 11 0 0 0 22 0c0-7-11-20-11-20z" fill="#fff" />
      </g>
    </svg>
  )
}

export function Apel({ className = '' }) {
  return (
    <svg viewBox="0 0 120 120" className={className} aria-hidden="true">
      <defs>
        <radialGradient id="apel" cx=".35" cy=".35" r=".8">
          <stop offset="0" stopColor="#FFC37A" />
          <stop offset="1" stopColor="#E9782E" />
        </radialGradient>
      </defs>
      <path d="M60 34c-10-8-36-8-40 18-4 26 16 54 30 54 6 0 7-3 10-3s4 3 10 3c14 0 34-28 30-54-4-26-30-26-40-18z"
        fill="url(#apel)" />
      <path d="M60 34c0-10 2-16 6-22" stroke="#7A4A22" strokeWidth="4" strokeLinecap="round" fill="none" />
      <path d="M66 22c8-12 24-12 30-8-6 10-20 14-30 8z" fill="#2E9A6B" />
    </svg>
  )
}

export function Piring({ className = '' }) {
  return (
    <svg viewBox="0 0 560 220" className={className} role="img" aria-label="Ilustrasi piring makanan sehat">
      <rect width="560" height="220" rx="20" fill="#EEF7F2" className="dark:fill-[#15241E]" />
      <ellipse cx="280" cy="128" rx="170" ry="70" fill="#fff" stroke="#DDEFE5" strokeWidth="4" />
      <ellipse cx="280" cy="124" rx="132" ry="52" fill="#F7FAF8" />
      {/* nasi merah */}
      <ellipse cx="330" cy="120" rx="58" ry="30" fill="#E7C08E" />
      {[...Array(18)].map((_, i) => (
        <ellipse key={i} cx={292 + (i % 6) * 14} cy={106 + Math.floor(i / 6) * 12} rx="5" ry="2.6" fill="#D9A86C"
          transform={`rotate(${(i * 37) % 60 - 30} ${292 + (i % 6) * 14} ${106 + Math.floor(i / 6) * 12})`} />
      ))}
      {/* sayur */}
      {[[220, 104, '#2E9A6B'], [244, 92, '#4CB07F'], [206, 126, '#1F7A56'], [236, 124, '#5BC08B'], [262, 112, '#2E9A6B']].map(
        ([x, y, w], i) => <ellipse key={i} cx={x} cy={y} rx="22" ry="12" fill={w} transform={`rotate(${i * 30 - 40} ${x} ${y})`} />,
      )}
      {/* tomat */}
      {[[250, 146], [276, 150], [226, 150]].map(([x, y], i) => (
        <g key={i}><circle cx={x} cy={y} r="11" fill="#E4573D" /><circle cx={x - 3} cy={y - 4} r="3" fill="#fff" opacity=".5" /></g>
      ))}
      {/* mangkuk kecil */}
      <ellipse cx="470" cy="150" rx="46" ry="20" fill="#fff" stroke="#DDEFE5" strokeWidth="3" />
      <ellipse cx="470" cy="146" rx="34" ry="12" fill="#F2D9B0" />
      <ellipse cx="90" cy="150" rx="40" ry="18" fill="#fff" stroke="#DDEFE5" strokeWidth="3" />
      <circle cx="80" cy="146" r="8" fill="#E9782E" /><circle cx="98" cy="146" r="8" fill="#F2A541" />
    </svg>
  )
}
