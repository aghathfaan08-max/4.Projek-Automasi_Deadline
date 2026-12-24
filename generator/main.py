import os                                                     # cek file token.json
import time                                                   # untuk jeda antar putaran
import datetime as dt                                         # ambil waktu sekarang
import json
from dotenv import load_dotenv
from pydantic import BaseModel 

from google.auth.transport.requests import Request            # kurir pembaruan token
from google.oauth2.credentials import Credentials             # wadah izin login
from google.auth.exceptions import RefreshError
from googleapiclient.discovery import build                   # sambungan ke Calendar API

# IMPORT TAMBAHAN UNTUK AI GEMINI
from google import genai
from google.genai import types

# Untuk MongoDB
from pymongo import MongoClient

load_dotenv(override=True)
# Izin akses kalender
SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
class Tugas(BaseModel):
    nama_mata_kuliah: str
    nama_tugas: str
    deadline: str
    Saran_Pengerjaan: str
    Deskripsi_pengerjaan: str


def get_service():
    creds = None
    raw_token = os.getenv("GOOGLE_TOKEN_JSON")

    if not raw_token:
        raise RuntimeError("Token Google Calendar tidak ditemukan. Pastikan GOOGLE_TOKEN_JSON diisi di .env")

    elif raw_token:
        token_data = json.loads(raw_token)
        creds = Credentials.from_authorized_user_info(token_data, SCOPES)
        print("Menggunakan token dari variabel lingkungan GOOGLE_TOKEN_JSON.")

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Error refreshing credentials: {e}")
                creds = None  # Token refresh gagal, harus login ulang
        if not creds or not creds.valid:
            raise RuntimeError("Token Google Calendar tidak valid atau telah kedaluwarsa. Harap buat ulang token dengan menjalankan buat_token.py.")

    return build("calendar", "v3", credentials=creds)


def ambil_events():
    service = get_service()
    now = dt.datetime.now(dt.timezone.utc).isoformat()

    # Daftar rak. .get("items", []) ← buka bungkus, ambil list rak-nya
    calendars = service.calendarList().list().execute().get("items", [])

    hasil = []
    tugas_counter = 1

    # --- TAHAP 1: Kumpulkan semua data tugas ke dalam variabel 'hasil' ---
    for cal in calendars:  # ambil satu rak per putaran
        events = (
            service.events()
            .list(
                calendarId=cal["id"],   # buka rak yang ini
                timeMin=now,            # filter ISI rak: hanya yang belum lewat
                maxResults=20,          # filter ISI rak: maksimal 20 dari rak ini
                singleEvents=False,
            )
            .execute()
            .get("items", [])           # ← buka bungkus, ambil list event-nya
        )

        for ev in events:  # loop ISI rak
            if ev.get("status") == "cancelled":
                continue  # lewati event yang dibatalkan
            waktu_mulai = ev["start"].get("dateTime", ev["start"].get("date"))
            waktu_selesai = ev["end"].get("dateTime", ev["end"].get("date"))

            hasil.append(
                {
                    "tugas ke": tugas_counter,
                    "kalender": cal["summary"],
                    "id": ev["id"],
                    "judul": ev.get("summary"),
                    "deskripsi": ev.get("description"),
                    "waktu": f"{waktu_mulai} s/d {waktu_selesai}",
                    "updated": ev.get("updated"),
                }
            )
            tugas_counter += 1

    return hasil


def analisis(hasil):
    # --- TAHAP 2: Serahkan data 'hasil' ke AI Gemini ---
    if not hasil:
        print("Tidak ada data tugas untuk dianalisis.")
        return []
    percobaan = 0
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    prompt = (f"Berikut adalah daftar tugas dan jadwal kalender saya\n{hasil}\n\n"
        "Tolong berikan analisis dalam format JSON dengan struktur data berikut:"
        "nama_mata_kuliah, nama_tugas, deadline, Saran_Pengerjaan, Deskripsi_pengerjaan. Aturan: "
        "1. pastikan Saran_Pengerjaan ditulis secara detail lengkap dan mudah dimengerti, dengan step by step bagaimana saya harus mengerjakan tugas, jangan hanya menyalin deskripsi dari Google Calendar."
        "2. pastikan konsistensi format json dan jangan ada karakter tambahan di luar format json."
        "3. buang selain tugas kuliah yang relevan, jangan sertakan data yang tidak relevan."
        "4. Format penulisan tanggal pada 'deadline' WAJIB diubah agar ramah dibaca manusia dalam bahasa Indonesia dengan format Hari dan Tanggal lengkap (Contoh: Senin, 9 November 2026)."
        "5. untuk deskripsi pengerjaan, kasih saya garis besar ini tugasnya tuh suruh saya ngapain aja, jangan cuma menyalin deskripsi dari Google Calendar."
        "6. urutkan berdasar deadlineterdekat, dari yang paling dekat ke yang paling jauh.")
    while True:
        percobaan += 1
        jeda = 2 * percobaan
        print(f"Percobaan analisis data ke-{percobaan} dengan Gemini...")
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=list[Tugas],
                ),
            )
            return json.loads(response.text)
        except Exception as e:
            if percobaan <= 6:
                print(f"Terdapat masalah saat menganalisis data pada percobaan {percobaan} : {e}")
                time.sleep(10) # Tunggu sebentar sebelum mencoba lagi
                print("Mencoba ulang analisis data dengan Gemini...")
            elif percobaan < 15:
                print(f"Gagal menganalisis data setelah {percobaan} percobaan: {e}")
                print(f"menunggu {jeda} detik sebelum mencoba lagi...")
                time.sleep(jeda)
            else:
                raise RuntimeError(f"Gagal menganalisis data setelah {percobaan} percobaan: {e}. Harap periksa koneksi internet atau kunci API Gemini Anda.")

def simpan_ke_mongo(hasil_ai):
    """BARU: simpan hasil Gemini sebagai SATU dokumen berlabel 'terbaru'.
    Kalau sudah ada, ditimpa; kalau belum, dibuat (upsert=True)."""
    uri = os.getenv("MONGODB_URI")
    if not uri:
        raise RuntimeError("Koneksi ke MongoDB gagal. Pastikan MONGODB_URI benar.")
    
    mongo = MongoClient(uri)
    koleksi = mongo["Automasi_Tugas"]["Tugas"]
    koleksi.replace_one(
        {"_id": "terbaru"},
        {
            "_id": "terbaru",
            "diperbarui": dt.datetime.now(dt.timezone.utc).isoformat(),
            "tugas": hasil_ai,
        },
        upsert=True,
    )


try:
    print("Tahap ambil data dari Google Calendar .........")
    hasil = ambil_events()

    print("Tahap analisis data dengan Gemini .........")
    hasil_ai = analisis(hasil)

    print("Tahap simpan data ke MongoDB .........")
    simpan_ke_mongo(hasil_ai)  # di akhir putaran, kirim ke MongoDB

    print(f"[{dt.datetime.now():%Y-%m-%d %H:%M}] sinkron berhasil, tersimpan ke MongoDB")

except Exception as e:
    raise RuntimeError(f"[{dt.datetime.now():%Y-%m-%d %H:%M}] sinkron gagal: {e}")
