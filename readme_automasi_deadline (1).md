# Automasi Deadline Tugas Kuliah

Sistem terotomatisasi untuk menarik jadwal dan tugas dari **Google Calendar** (termasuk sinkronisasi Google Classroom), menganalisis serta merapikannya menjadi langkah pengerjaan menggunakan **Google Gemini AI**, menyimpannya ke **MongoDB**, dan menampilkannya melalui antarmuka web sederhana.

## Live Demo
- **Frontend (Vercel):** [gatfandeadline.vercel.app](https://gatfandeadline.vercel.app)
- **Backend API (Railway):** `https://<domain-railway-kamu>.up.railway.app/tugas` *(ganti dengan domain publik Railway milikmu)*

## Arsitektur & Alur Kerja
1. **Generator (`generator/main.py`):** Berjalan berkala (tiap 30 menit) untuk mengambil *event* mendatang dari Google Calendar, memfilter tugas kuliah relevan lewat Gemini AI, dan menyimpan hasilnya ke MongoDB sebagai dokumen `{"_id": "terbaru"}`.
2. **Backend (`backend/backend.py`):** REST API berbasis **FastAPI** yang mengambil data terbaru dari MongoDB dan menyediakannya melalui *endpoint* `GET /tugas`.
3. **Frontend (`frontend/`):** Halaman web statis (`tampilan.html` & `tampilan.js`) yang memanggil API backend dan merender daftar tugas, *deadline*, deskripsi, serta saran pengerjaan ke dalam tabel.

## Struktur Folder
```text
4.Projek-Automasi_Deadline/
├── backend/
│   ├── backend.py          # REST API FastAPI + PyMongo
│   └── requirements.txt    # Daftar dependensi Python untuk Railway
├── frontend/
│   ├── tampilan.html       # Halaman utama dashboard
│   └── tampilan.js         # Logika fetch API & render tabel
├── generator/
│   └── main.py             # Skrip penarik Google Calendar + Gemini AI
└── README.md               # Dokumentasi proyek
```

## Tech Stack
- **Frontend:** HTML, JavaScript *(di-deploy di Vercel)*
- **Backend:** Python, FastAPI, Uvicorn, PyMongo, Python-dotenv *(di-deploy di Railway)*
- **Generator:** Python, Google Calendar API, Google Gemini AI
- **Database:** MongoDB

## Konfigurasi & Deployment

### Backend (Railway)
1. Hubungkan repositori GitHub ke Railway.
2. Pada tab **Settings**:
   - **Root Directory:** `/backend`
   - **Start Command:** `uvicorn backend:app --host 0.0.0.0 --port $PORT`
3. Pada tab **Variables**, tambahkan:
   - `MONGODB_URI` — *connection string* database MongoDB.
4. Pada tab **Settings → Networking**, klik **Generate Domain** untuk mendapatkan URL publik.
5. Pastikan domain Vercel *frontend* sudah ditambahkan ke `allow_origins` pada `CORSMiddleware` di `backend/backend.py`.

### Frontend (Vercel)
1. Import repositori yang sama ke Vercel.
2. Pada pengaturan **Root Directory**, pilih `frontend`.
3. Pastikan URL `fetch` di dalam `frontend/tampilan.js` mengarah ke URL publik backend Railway (`/tugas`).
4. Klik **Deploy**.

## Menjalankan Secara Lokal
```bash
# 1. Masuk ke folder backend dan install dependensi
cd backend
pip install -r requirements.txt

# 2. Jalankan server lokal FastAPI
uvicorn backend:app --reload
```
Untuk `frontend/`, buka `frontend/tampilan.html` menggunakan **Live Server** (atau server statis lainnya) dan pastikan alamat lokal (`http://127.0.0.1:5500` / `http://localhost:5500`) terdaftar pada `allow_origins` di `backend/backend.py`.