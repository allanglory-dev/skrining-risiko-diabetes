export const persen = (x, d = 1) => (x * 100).toFixed(d).replace('.', ',') + '%'
export const desimal = (x, d = 3) => x.toFixed(d).replace('.', ',')
export const ribuan = (n) => n.toLocaleString('id-ID')
export const tanggal = (s) =>
  new Date(s).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' })
export const jam = (s) => new Date(s).toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' })
