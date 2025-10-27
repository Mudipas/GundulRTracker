# import sys
# from PyQt5.QtWidgets import QApplication
# from login.login_window import LoginWindow

# if __name__ == "__main__":
#     app = QApplication(sys.argv)
#     window = LoginWindow()
#     window.show()
#     sys.exit(app.exec_())

# Set environment variables sebelum import cv2 untuk menghindari obsensor error
import os
import sys
import contextlib
import io

os.environ['OPENCV_VIDEOIO_PRIORITY_LIST'] = 'MSMF,DSHOW'
os.environ['OPENCV_LOG_LEVEL'] = 'ERROR'

# Suppress stderr untuk memblokir obsensor error yang masih lolos
class StderrFilter:
    def __init__(self):
        self.original_stderr = sys.stderr
        
    def write(self, text):
        # Filter out obsensor errors
        if 'obsensor_uvc_stream_channel.cpp' not in text and 'Camera index out of range' not in text:
            self.original_stderr.write(text)
            
    def flush(self):
        self.original_stderr.flush()

# Aktifkan filter stderr
sys.stderr = StderrFilter()

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer
from loader.splash_screen import SplashScreen
from login.login_window import LoginWindow

def init_steps(splash: SplashScreen, on_done):
    steps = [
        ("Memeriksa direktori logs ...", lambda: os.makedirs("logs", exist_ok=True)),
        ("Memuat konfigurasi UI ...", lambda: None),
        ("Menyiapkan komponen autentikasi ...", lambda: None),
        ("Sinkronisasi resource ...", lambda: None),
        ("Inisialisasi final ...", lambda: None),
    ]
    n = len(steps)
    per = 100 // n  # porsi per step
    cur = 0

    def run_step(i=0):
        nonlocal cur
        if i >= n:
            # pastikan 100% terakhir hijau, lalu buka login
            splash.animate_to(100, "Selesai. Membuka aplikasi ...", on_100=on_done)
            return
        text, func = steps[i]
        # tampilkan teks & animasi naik per-step
        cur = min(100, cur + per if i < n - 1 else 99)  # step terakhir stop di 99, 100 diakhir
        splash.animate_to(cur, text)
        # eksekusi fungsi step dengan jeda kecil agar animasi terlihat
        def do_step():
            try:
                func()
            except Exception:
                pass
            # beri sedikit waktu supaya pengguna melihat perubahan
            QTimer.singleShot(260, lambda: run_step(i + 1))
        QTimer.singleShot(180, do_step)

    run_step(0)

if __name__ == "__main__":
    app = QApplication(sys.argv)

    splash = SplashScreen(
        title="Dan Liris Gundul Tracker",
        subtitle="Initializing modules..."
    )
    splash.start()

    def open_login():
        login = LoginWindow()
        login.show()
        app.login_ref = login  # pegang referensi

    init_steps(splash, on_done=open_login)
    sys.exit(app.exec_())
