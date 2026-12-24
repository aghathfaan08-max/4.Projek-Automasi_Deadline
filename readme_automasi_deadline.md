# Automasi Deadline Tugas Kuliah

Sistem terotomatisasi untuk menarik jadwal dan tugas dari **Google Calendar** (termasuk sinkronisasi Google Classroom), menganalisis serta merapikannya menjadi langkah pengerjaan menggunakan **Google Gemini AI**, menyimpannya ke **MongoDB**, dan menampilkannya melalui antarmuka web sederhana.

## Arsitektur & Alur Kerja

1. **Generator (`generator/main.py`)**: Berjalan berkala (tiap 30 menit) untuk mengambil *event* mendatang dari Google Calendar, memfilter tugas kuliah relevan lewat Gemini AI, dan menyimpan hasilnya ke MongoDB sebagai dokumen `{"_id": "terbaru"}`.
2. **Backend (`backend/backend.py`)**: REST API berbasis **FastAPI** yang mengambil data terbaru dari MongoDB dan menyediakannya melalui *endpoint* `GET /tugas`.
3. **Frontend (`frontend/`)**: Halaman web statis (`tampilan.html` & `tampilan.js`) yang memanggil API backend dan merender daftar tugas, *deadline*, deskripsi, serta saran pengerjaan ke dalam tabel.

## Struktur Folder

```text
Automasi_Deadline/
├── backend/
│   └── backend.py         # FastAPI server & endpoint /tugas
├── frontend/
│   ├── tampilan.html      # Kerangka UI tabel tugas
│   └── tampilan.js        # Logika fetch API & render tabel
├── generator/
│   └── main.py            # Worker sinkronisasi Calendar -> Gemini -> MongoDB
├── .gitignore             # Mengabaikan file sensitif & cache
└── README.md
```

## Kebutuhan & Konfigurasi Lokal

### 1. File Kredensial & Environment
Pastikan file berikut ada di **root folder** (`Automasi_Deadline/`) dan **tidak** di-commit ke GitHub (sudah diatur di `.gitignore`):

* `credentials.json` — Kredensial OAuth 2.0 dari Google Cloud Console (Google Calendar API).
* `token.json` — Otomatis dibuat saat pertama kali login lewat browser.
* `.env` — Berisi variabel lingkungan berikut:

```env
MONGODB_URI=mongodb+srv://<username>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
GEMINI_API_KEY=<api_key_gemini_kamu>
```

### 2. Menjalankan Proyek
Selalu jalankan perintah dari **root folder** (`Automasi_Deadline/`) agar file `.env` dan kredensial terbaca dengan benar.

Aktifkan *virtual environment*:
```powershell
.\venv\Scripts\Activate.ps1
```

**Menjalankan Worker Generator:**
```powershell
python generator/main.py
```

**Menjalankan Backend API:**
```powershell
uvicorn backend.backend:app --reload
```

**Membuka Frontend:**
Buka `frontend/tampilan.html` menggunakan *Live Server* (port `5500`) atau server lokal lain yang sudah terdaftar di pengaturan CORS `backend/backend.py`.

## Rencana Pengembangan Selanjutnya
* Tombol **Refresh** manual & format waktu pembaruan ke WIB di UI.
* *Deduplication* data kalender agar tidak memanggil Gemini API berulang saat tidak ada perubahan.
* Fitur panel **"Kerjakan"** dengan opsi *upload* PDF soal untuk menghasilkan *checklist* & *starter* pengerjaan.
* *Deployment* terpisah untuk frontend, backend API, dan worker.