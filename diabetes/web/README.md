# Frontend aplikasi skrining (React + Vite + Tailwind CSS)

```powershell
npm install
npm run dev     # pengembangan, http://localhost:5173 (API diteruskan ke FastAPI port 8000)
npm run build   # hasil di dist/, disajikan langsung oleh FastAPI
```

| File | Isi |
|---|---|
| `src/halaman/Beranda.jsx` | halaman awal |
| `src/halaman/Skrining.jsx` | formulir 3 langkah + periksa jawaban, validasi isian |
| `src/halaman/Hasil.jsx` | perkiraan risiko, saran, faktor SHAP |
| `src/halaman/Riwayat.jsx` | riwayat skrining dari PostgreSQL, hapus |
| `src/halaman/Edukasi.jsx` | pengetahuan diabetes (WHO, CDC) dan penjelasan model |
| `src/api.js` | pemanggilan API dan id acak perangkat |
