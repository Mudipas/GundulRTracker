import sys
from pathlib import Path
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QHBoxLayout, QRadioButton, QProgressBar
)
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtCore import Qt, QEasingCurve, QPropertyAnimation, QTimer
from PyQt5.QtWidgets import QGraphicsOpacityEffect

from login.login_logic import LoginLogic
from menus.menu_dashboard import DashboardWindow


# ===== Util warna untuk progress =====
def _clamp(v, lo=0, hi=100):
    return max(lo, min(hi, int(v)))


def _hex_to_rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_to_hex(r, g, b):
    return f"#{r:02x}{g:02x}{b:02x}"


def _lerp_color(c1, c2, t: float):
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return _rgb_to_hex(r, g, b)


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dan Liris Gundul Tracker - Login")
        self.setFixedSize(420, 560)

        # === Load stylesheet tanpa hardcode path ===
        qss_path = Path(__file__).with_name("login_style.qss")
        if qss_path.exists():
            with qss_path.open("r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())

        # Inisialisasi logika login
        self.logic = LoginLogic()

        # ====== LOGO ======
        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_pixmap = None
        self.project_root = Path(__file__).resolve().parents[2]
        self.logo_path = self.project_root / "assets" / "images" / "[512 x 512] DL Icon White.png"

        # ====== HEADER PANEL ======
        self.header = QWidget()
        self.header.setObjectName("headerPanel")
        self.header.setMinimumHeight(170)
        self.header.setMaximumHeight(220)

        header_layout = QVBoxLayout(self.header)
        header_layout.setContentsMargins(24, 16, 24, 16)
        header_layout.addStretch()
        header_layout.addWidget(self.logo_label, alignment=Qt.AlignCenter)
        header_layout.addStretch()

        # ====== JUDUL ======
        self.title_label = QLabel("Dan Liris Gundul Tracker - Login")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setObjectName("titleLabel")

        # ====== INPUT USERNAME ======
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")

        # ====== INPUT PASSWORD ======
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)

        self.toggle_button = QPushButton("👁️")
        self.toggle_button.setCheckable(True)
        self.toggle_button.clicked.connect(self.toggle_password)

        pw_layout = QHBoxLayout()
        pw_layout.addWidget(self.password_input)
        pw_layout.addWidget(self.toggle_button)

        # ====== RADIO STORAGE ======
        self.local_radio = QRadioButton("Local (Default)")
        self.local_radio.setChecked(True)
        self.sharepoint_radio = QRadioButton("SharePoint (Disabled)")
        self.sharepoint_radio.setEnabled(False)

        radio_layout = QHBoxLayout()
        radio_layout.addWidget(self.local_radio)
        radio_layout.addWidget(self.sharepoint_radio)

        # ====== LOGIN BUTTON ======
        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.handle_login)

        # === Tambahan agar tombol dan field bisa ditekan dengan ENTER ===
        self.login_button.setShortcut(Qt.Key_Return)
        self.login_button.setDefault(True)
        self.username_input.returnPressed.connect(self.handle_login)
        self.password_input.returnPressed.connect(self.handle_login)

        # ====== STATUS MESSAGE ======
        self.message_label = QLabel("")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setObjectName("messageLabel")

        # ====== MINI LOADER ======
        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("loginLoaderBar")
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%p%")
        self.progress_bar.setVisible(False)

        self.progress_text = QLabel("")
        self.progress_text.setAlignment(Qt.AlignCenter)
        self.progress_text.setObjectName("messageLabel")
        self.progress_text.setVisible(False)

        # ====== MAIN LAYOUT ======
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 12, 16, 16)
        layout.setSpacing(10)

        layout.addWidget(self.header)
        layout.addSpacing(6)
        layout.addWidget(self.title_label)
        layout.addSpacing(12)
        layout.addWidget(self.username_input)
        layout.addLayout(pw_layout)
        layout.addLayout(radio_layout)
        layout.addWidget(self.login_button)
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.progress_text)
        layout.addWidget(self.message_label)
        layout.addStretch()
        self.setLayout(layout)

        # ====== LOGO SETUP ======
        self._load_logo()
        QTimer.singleShot(0, self._update_logo_size)

        # ====== FADE ANIMATION ======
        self.opacity = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity)
        self.opacity.setOpacity(1.0)

        self.fade_out_anim = QPropertyAnimation(self.opacity, b"opacity", self)
        self.fade_out_anim.setDuration(280)
        self.fade_out_anim.setStartValue(1.0)
        self.fade_out_anim.setEndValue(0.0)
        self.fade_out_anim.setEasingCurve(QEasingCurve.InOutQuad)
        self.fade_out_anim.finished.connect(self._open_dashboard_after_fade)

        # ====== PROGRESS ANIMATION ======
        self.bar_anim = QPropertyAnimation(self.progress_bar, b"value", self)
        self.bar_anim.setEasingCurve(QEasingCurve.InOutCubic)
        self.bar_anim.setDuration(420)
        self.bar_anim.finished.connect(self._maybe_continue_progress)

        # ====== WARNA ======
        self._c_red     = "#ef4444"
        self._c_orange  = "#f59e0b"
        self._c_blue_l  = "#60a5fa"
        self._c_blue_d  = "#1e3a8a"
        self._c_gray_l  = "#cbd5e1"
        self._c_green_l = "#86efac"

        self.progress_bar.valueChanged.connect(self._update_bar_color)

        # STATE
        self._progress_steps = []
        self._step_index = 0
        self._pending_username = None
        self.dashboard = None

    # ===== Logo Handling =====
    def _load_logo(self):
        if self.logo_path.exists():
            pm = QPixmap(str(self.logo_path))
            if not pm.isNull():
                self.logo_pixmap = pm
                self._update_logo_size()
                return
        self.logo_label.setText("")

    def _update_logo_size(self):
        if not self.logo_pixmap:
            return
        h_eff = max(120, min(self.header.height() - 32, 220))
        w_eff = int(self.width() * 0.62)
        scaled = self.logo_pixmap.scaled(w_eff, h_eff, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.logo_label.setPixmap(scaled)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._update_logo_size()

    # ===== Show/Hide Password =====
    def toggle_password(self):
        if self.toggle_button.isChecked():
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.toggle_button.setText("🙈")
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.toggle_button.setText("👁️")

    # ===== Proses Login =====
    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            self.message_label.setText("⚠️ Mohon mengisi User Name atau Password")
            self.message_label.setStyleSheet("color: #fbbf24; font-size: 13px;")
            return

        if self.local_radio.isChecked():
            status = self.logic.authenticate_local(username, password)
            if status:
                self.message_label.setText("✅ Login Success - Local Mode")
                self.message_label.setStyleSheet("color: #22c55e; font-size: 13px;")
                self._pending_username = username if username else "Admin"

                self._prepare_progress_sequence()
                self._lock_inputs(True)
                self.progress_bar.setVisible(True)
                self.progress_text.setVisible(True)
                self._step_index = 0
                self._run_progress_step()
            else:
                self.message_label.setText("❌ Username atau password salah.")
                self.message_label.setStyleSheet("color: #ef4444; font-size: 13px;")
                self.progress_bar.setVisible(False)
                self.progress_text.setVisible(False)
                self.progress_bar.setValue(0)
        else:
            self.message_label.setText("⚠️ Mode SharePoint belum diaktifkan.")
            self.message_label.setStyleSheet("color: #60a5fa; font-size: 13px;")

    # ===== Sequence Progress Loader =====
    def _prepare_progress_sequence(self):
        self._progress_steps = [
            (35, "Memvalidasi akun ...", 320),
            (65, "Menyiapkan sesi ...", 360),
            (85, "Sinkronisasi komponen ...", 360),
            (99, "Finalisasi ...", 360),
            (100, "Selesai. Membuka dashboard ...", 420),
        ]

    def _run_progress_step(self):
        if self._step_index >= len(self._progress_steps):
            return
        target, text, dur = self._progress_steps[self._step_index]
        self.progress_text.setText(text)
        self.bar_anim.stop()
        self.bar_anim.setDuration(dur)
        self.bar_anim.setStartValue(self.progress_bar.value())
        self.bar_anim.setEndValue(target)
        self.bar_anim.start()

    def _maybe_continue_progress(self):
        if self.progress_bar.value() >= 100:
            self.fade_out_anim.start()
            return
        self._step_index += 1
        QTimer.singleShot(160, self._run_progress_step)

    # ===== Dynamic Bar Color =====
    def _update_bar_color(self, val: int):
        v = _clamp(val)
        if v <= 45:
            t = v / 45.0
            color = _lerp_color(self._c_red, self._c_orange, t)
        elif v <= 75:
            t = (v - 46) / 29.0 if v > 46 else 0.0
            color = _lerp_color(self._c_orange, self._c_blue_l, t)
        elif v <= 88:
            t = (v - 76) / 12.0 if v > 76 else 0.0
            color = _lerp_color(self._c_blue_l, self._c_blue_d, t)
        elif v < 100:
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
        self.progress_bar.setStyleSheet(
            f"""
            QProgressBar#loginLoaderBar {{
                background: rgba(255,255,255,0.10);
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 8px;
                text-align: center;
                padding: 3px;
                color: #e2e8f0;
                font-weight: 600;
                min-height: 16px;
            }}
            QProgressBar#loginLoaderBar::chunk {{
                background-color: {hex_color};
                border-radius: 6px;
            }}
            """
        )

    # ===== Lock Input Saat Login =====
    def _lock_inputs(self, locked: bool):
        widgets = (
            self.username_input,
            self.password_input,
            self.toggle_button,
            self.local_radio,
            self.sharepoint_radio,
            self.login_button,
        )
        for w in widgets:
            w.setEnabled(not locked)

        if locked:
            self.setCursor(Qt.WaitCursor)
        else:
            self.unsetCursor()

    # ===== Open Dashboard =====
    def _open_dashboard_after_fade(self):
        self.dashboard = DashboardWindow(username=self._pending_username or "Admin")
        self.dashboard.show()
        if hasattr(self.dashboard, "play_fade_in"):
            self.dashboard.play_fade_in()
        self.close()


# ===== Run Mandiri =====
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_())
