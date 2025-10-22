# GundulTracker Project
Dan Liris Gundul Tracker

Smart DoorLock Detection System — Desktop Application (Python + PyQt5)
Sistem keamanan cerdas berbasis deteksi visual untuk mendeteksi orang yang masuk ke ruangan dan mencatat aktivitasnya secara otomatis.

📘 Deskripsi Proyek

Gundul Tracker adalah aplikasi desktop berbasis Python (PyQt5) yang digunakan untuk:

Mendeteksi manusia yang masuk ke area tertentu (contohnya ruang IT, ruang aset, gudang, dll).

Menampilkan video secara real-time dari kamera laptop, webcam USB, atau IP CCTV.

Memberikan visualisasi deteksi manusia berupa bounding box dan figur stickman.

Mencatat waktu dan identitas unik setiap individu yang terdeteksi ke dalam log.

Menyediakan dashboard interaktif dengan mode terang/gelap, menu navigasi, dan laporan sederhana.

Aplikasi ini dirancang ringan, berjalan di Windows 10/11, dan dapat dibuat menjadi .exe menggunakan PyInstaller.

⚙️ Fitur Utama

🔐 Login system (username: admin, password: Standar123)

🧍 Human detection (YOLOv8 / MediaPipe)

🎥 Real-time video feed

🧠 Unique ID tracking (DeepSort / ByteTrack)

💾 Local logging ke file Excel di folder GundulTracker\logs

🎨 Modern UI (PyQt5) dengan animasi smooth dan splash screen

🌗 Dark & Light Mode toggle

📊 Dashboard modular: Home, Tracking, Report, Setting

🧩 Struktur Direktori
GundulTracker/
│
├── src/
│   ├── main.py                  # Entry point aplikasi
│   ├── loader/                  # Folder untuk splash / loading screen
│   ├── login/                   # Folder login form, logic, stylesheet
│   ├── menus/                   # Folder dashboard dan navigasi utama
│   ├── assets/                  # Folder gambar dan ikon
│   └── logs/                    # Folder penyimpanan log login dan tracking
│
├── requirements.txt             # Daftar dependency Python
├── README.md                    # Dokumentasi proyek
└── .venv/                       # Virtual environment Python

💻 Instalasi dan Persiapan (Windows)
1️⃣ Pastikan sudah menginstal:

Python 3.11 atau 3.12

Git (opsional)

Visual Studio Build Tools (jika belum ada pip install error)

2️⃣ Buat dan aktifkan environment
python -m venv .venv
.venv\Scripts\activate

3️⃣ Install semua dependency
pip install --upgrade pip
pip install -r requirements.txt

🧾 Requirements

Isi file requirements.txt:

# =============================
# Dan Liris Gundul Tracker - Requirements
# =============================

# === GUI & Desktop ===
PyQt5==5.15.11

# === Computer Vision & AI ===
opencv-python==4.12.0.88
opencv-contrib-python==4.12.0.88
ultralytics==8.3.218
torch==2.9.0
torchvision==0.24.0
mediapipe==0.10.14
numpy==2.2.6

# === File Handling & Logging ===
pandas==2.3.3
openpyxl==3.1.5
Pillow==12.0.0

# === Deployment ===
pyinstaller==6.3.0
python-dotenv==1.1.1

# === Optional: Integrasi SharePoint / Azure ===
Office365-REST-Python-Client==2.6.2
msal==1.34.0

▶️ Menjalankan Aplikasi
cd src
python main.py


Atau jika ingin langsung menjalankan di PowerShell (setelah aktivasi venv):

& .venv/Scripts/python.exe src/main.py

🧰 Membuat Versi .exe

Untuk membuat installer Windows:

pyinstaller --noconfirm --onefile --windowed src/main.py --name "DanLiris-GundulTracker"


Output file .exe akan muncul di folder:

dist/DanLiris-GundulTracker.exe

🧠 Prosedur Logika Aplikasi

Startup

Menampilkan splash screen animasi warna.

Memeriksa struktur folder (logs, assets, dll).

Login Form

Input: username dan password.

Validasi default → admin / Standar123.

Jika benar → menampilkan progress bar dan fade-out animasi.

Dashboard

Menu: Home, Tracking, Report, Setting.

Home → ucapan berdasarkan waktu (Selamat Pagi/Siang/Sore/Malam).

Tracking → menampilkan status kamera dan deteksi orang.

Report → menampilkan hasil log.

Setting → mengatur preferensi tampilan.

Log File

Log disimpan otomatis di:
GundulTracker/logs/login_log.xlsx

Format kolom:
| Nama | Tanggal | Jam | Status |

👨‍💻 Pengembang

Author: IT Infrastructure Division - PT Dan Liris
Language: Python 3.11
Framework: PyQt5
Detection Engine: YOLOv8 / OpenCV
License: Private Internal Use Only

🧩 Catatan Tambahan

Aplikasi ini dirancang offline-first, sehingga tidak memerlukan koneksi internet kecuali integrasi cloud di masa depan.

Untuk update model deteksi, cukup ganti file YOLOv8 .pt di folder assets/models/.

Semua log dapat diekspor ke Excel untuk pelaporan manual.