from pathlib import Path
from PyQt5.QtCore import Qt, QTimer, QEasingCurve, QPropertyAnimation
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QGraphicsOpacityEffect, QProgressBar
)

def _clamp(v, lo=0, hi=100):
    return max(lo, min(hi, int(v)))

def _hex_to_rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

def _rgb_to_hex(r, g, b):
    return f"#{r:02x}{g:02x}{b:02x}"

def _lerp_color(c1, c2, t):
    """Linear interpolate 0..1 antara dua warna hex #RRGGBB."""
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return _rgb_to_hex(r, g, b)

class SplashScreen(QWidget):
    """
    Splash futuristik dengan progress bar:
    - 1–45%: merah → oranye
    - 46–75%: oranye → biru muda
    - 76–88%: biru muda → biru tua
    - 88–100%: biru tua → abu muda → hijau muda
    Saat mencapai 100%: bar hijau, splash fade-out dan ditutup, lalu callback dipanggil.
    """
    def __init__(self, title="Dan Liris Gundul Tracker", subtitle="Initializing modules..."):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setFixedSize(520, 300)

        here = Path(__file__).resolve().parent
        qss_path = here / "splash_style.qss"
        if qss_path.exists():
            with qss_path.open("r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())

        # ==== Kontainer ====
        self.container = QWidget(self)
        self.container.setObjectName("splashContainer")
        self.container.setGeometry(0, 0, self.width(), self.height())

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(12)
        layout.setAlignment(Qt.AlignCenter)

        # Title & subtitle
        self.title_label = QLabel(title)
        self.title_label.setObjectName("title")
        self.title_label.setAlignment(Qt.AlignCenter)

        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setObjectName("subtitle")
        self.subtitle_label.setAlignment(Qt.AlignCenter)
        self.subtitle_label.setWordWrap(True)

        # Progress bar
        self.bar = QProgressBar()
        self.bar.setObjectName("loaderBar")
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(True)
        self.bar.setFormat("%p%")  # menampilkan "90%"

        # Keterangan langkah/step
        self.progress_label = QLabel("Loading...")
        self.progress_label.setObjectName("progress")
        self.progress_label.setAlignment(Qt.AlignCenter)
        self.progress_label.setWordWrap(True)

        layout.addSpacing(4)
        layout.addWidget(self.title_label)
        layout.addWidget(self.subtitle_label)
        layout.addSpacing(8)
        layout.addWidget(self.bar)
        layout.addWidget(self.progress_label)

        # Fade efek
        self.opacity = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity)
        self.opacity.setOpacity(0.0)

        self.fade_in = QPropertyAnimation(self.opacity, b"opacity", self)
        self.fade_in.setDuration(260)
        self.fade_in.setStartValue(0.0)
        self.fade_in.setEndValue(1.0)
        self.fade_in.setEasingCurve(QEasingCurve.InOutQuad)

        self.fade_out = QPropertyAnimation(self.opacity, b"opacity", self)
        self.fade_out.setDuration(220)
        self.fade_out.setStartValue(1.0)
        self.fade_out.setEndValue(0.0)
        self.fade_out.setEasingCurve(QEasingCurve.InOutQuad)

        # Animasi nilai progress (smooth)
        self._progress_anim = QPropertyAnimation(self.bar, b"value", self)
        self._progress_anim.setEasingCurve(QEasingCurve.InOutCubic)
        self._progress_anim.setDuration(420)
        self._progress_anim.finished.connect(self._maybe_done_close_once)

        # Warna referensi
        self._c_red      = "#ef4444"  # merah
        self._c_orange   = "#f59e0b"  # oranye
        self._c_blue_l   = "#60a5fa"  # biru muda
        self._c_blue_d   = "#1e3a8a"  # biru tua
        self._c_gray_l   = "#cbd5e1"  # abu muda
        self._c_green_l  = "#86efac"  # hijau muda

        # Update warna saat value berubah
        self.bar.valueChanged.connect(self._update_bar_color)

        # Callback ketika 100% (dibawa dari main)
        self._on_done = None

    # ====== Public API ======
    def center_on_screen(self):
        screen = self.screen().geometry()
        self.move(
            screen.center().x() - self.width() // 2,
            screen.center().y() - self.height() // 2
        )

    def start(self):
        self.center_on_screen()
        self.show()
        self.fade_in.start()

    def set_progress_text(self, text: str):
        self.progress_label.setText(text)

    def animate_to(self, percent: int, text: str = None, on_100=None):
        """Animasi progress ke 'percent'. Jika mencapai 100, splash akan fade-out & close."""
        target = _clamp(percent)
        if text:
            self.set_progress_text(text)

        self._on_done = on_100 if target >= 100 else None

        self._progress_anim.stop()
        self._progress_anim.setStartValue(self.bar.value())
        self._progress_anim.setEndValue(target)
        self._progress_anim.start()

    # ====== Internal ======
    def _maybe_done_close_once(self):
        # Saat animasi nilai selesai, jika sudah 100% → close dengan fade & callback
        if self.bar.value() >= 100:
            # pastikan warna final hijau muda
            self._set_bar_chunk_color(self._c_green_l)

            def _finish():
                self.hide()
                self.deleteLater()
                if callable(self._on_done):
                    self._on_done()

            try:
                self.fade_out.finished.disconnect()
            except Exception:
                pass
            self.fade_out.finished.connect(_finish)
            self.fade_out.start()

    def _update_bar_color(self, val: int):
        v = _clamp(val)

        if v <= 45:
            # merah → oranye
            t = v / 45.0
            color = _lerp_color(self._c_red, self._c_orange, t)
        elif v <= 75:
            # oranye → biru muda (46..75)
            t = (v - 46) / 29.0 if v > 46 else 0.0
            color = _lerp_color(self._c_orange, self._c_blue_l, t)
        elif v <= 88:
            # biru muda → biru tua (76..88)
            t = (v - 76) / 12.0 if v > 76 else 0.0
            color = _lerp_color(self._c_blue_l, self._c_blue_d, t)
        elif v < 100:
            # biru tua → abu muda (88..94) → hijau muda (94..100)
            if v <= 94:
                t = (v - 88) / 6.0
                color = _lerp_color(self._c_blue_d, self._c_gray_l, t)
            else:
                t = (v - 94) / 6.0
                color = _lerp_color(self._c_gray_l, self._c_green_l, t)
        else:
            color = self._c_green_l

        self._set_bar_chunk_color(color)

    def _set_bar_chunk_color(self, hex_color: str):
        # hanya chunk yang berubah; track diatur di QSS
        self.bar.setStyleSheet(
            f"""
            QProgressBar#loaderBar {{
                background: rgba(255,255,255,0.12);
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 10px;
                text-align: center;
                padding: 4px;
                color: #e2e8f0;
                font-weight: 600;
            }}
            QProgressBar#loaderBar::chunk {{
                background-color: {hex_color};
                border-radius: 8px;
            }}
            """
        )

    def close_with_fade(self, on_finished=None):
        """Menutup splash manual (jika butuh), bukan jalur 100%."""
        def _finish_and_close():
            self.hide()
            self.deleteLater()
            if on_finished:
                on_finished()
        try:
            self.fade_out.finished.disconnect()
        except Exception:
            pass
        self.fade_out.finished.connect(_finish_and_close)
        self.fade_out.start()
