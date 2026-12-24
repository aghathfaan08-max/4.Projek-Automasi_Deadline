import os

from dotenv import load_dotenv
load_dotenv(override=True)  
from fastapi import FastAPI                                   
from pymongo import MongoClient
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "https://gatfandeadline.vercel.app/",
        "http://localhost:5500",
        "http://127.0.0.1:3000",
        "http://localhost:3000",
    ],  # sesuaikan dengan port Live Server / frontend kamu
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    raise SystemExit("MONGODB_URI belum diisi di .env")

mongo = MongoClient(MONGODB_URI)
koleksi = mongo["Automasi_Tugas"]["Tugas"]


@app.get("/")
def home():
    return {"message": "Sistem Kalender API & AI Siap Terhubung!"}


@app.get("/tugas")
def get_tugas():
    dok = koleksi.find_one({"_id": "terbaru"})
    if not dok:
        return {
            "status": "Belum ada data",
            "jumlah_tugas": 0,
            "tugas": [],
        }
    return {
        "status": "Sukses",
        "diperbarui": dok["diperbarui"],
        "jumlah_tugas": len(dok["tugas"]),
        "tugas": dok["tugas"],
    }