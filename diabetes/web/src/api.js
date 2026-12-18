// Riwayat skrining tidak memakai akun. Browser membuat id acak sekali, lalu id itu dikirim di header
// X-Perangkat supaya server hanya mengembalikan riwayat milik browser ini.
const KUNCI = 'id_perangkat'

export function idPerangkat() {
  let id = localStorage.getItem(KUNCI)
  if (!id) {
    id = crypto.randomUUID()
    localStorage.setItem(KUNCI, id)
  }
  return id
}

async function minta(jalur, opsi = {}) {
  const r = await fetch(jalur, {
    ...opsi,
    headers: { 'Content-Type': 'application/json', 'X-Perangkat': idPerangkat() },
  })
  if (!r.ok) {
    const isi = await r.json().catch(() => ({}))
    throw new Error(typeof isi.detail === 'string' ? isi.detail : `Server menjawab ${r.status}`)
  }
  return r.status === 204 ? null : r.json()
}

export const api = {
  kirim: (jawaban) => minta('/api/skrining', { method: 'POST', body: JSON.stringify(jawaban) }),
  riwayat: () => minta('/api/skrining'),
  detail: (id) => minta(`/api/skrining/${id}`),
  hapus: (id) => minta(`/api/skrining/${id}`, { method: 'DELETE' }),
  model: () => minta('/api/model'),
}
