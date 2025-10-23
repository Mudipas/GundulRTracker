from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QGraphicsDropShadowEffect, QMessageBox
)
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtCore import Qt
from menus.tracking_dashboard.camera_detector.camera_manager import CameraManagerDialog


class TrackingDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("trackingPage")

        # === Layout utama ===
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)

        # Judul halaman
        title = QLabel("Tracking - Camera Control")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setAlignment(Qt.AlignLeft)
        main_layout.addWidget(title)

        desc = QLabel("Gunakan tombol di bawah untuk membuka atau menutup kamera deteksi ruangan.")
        desc.setWordWrap(True)
        main_layout.addWidget(desc)

        # === Tombol Kamera ===
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)

        self.btn_open = QPushButton("📷  Open Camera")
        self.btn_open.setObjectName("btnPrimary")
        self.btn_open.setFixedSize(180, 48)
        self.btn_open.setCursor(Qt.PointingHandCursor)
        self.btn_open.clicked.connect(self.open_camera_manager)  # ✅ koneksi ke popup manager

        self.btn_close = QPushButton("🛑  Close Camera")
        self.btn_close.setObjectName("btnDanger")
        self.btn_close.setFixedSize(180, 48)
        self.btn_close.setCursor(Qt.PointingHandCursor)
        self.btn_close.setEnabled(False)
        self.btn_close.clicked.connect(self.close_camera_action)  # tombol close (sementara dummy)

        # Tambahkan efek glow futuristik
        self.apply_glow_effect(self.btn_open, "#2563eb")   # biru neon
        self.apply_glow_effect(self.btn_close, "#dc2626")  # merah neon

        btn_layout.addWidget(self.btn_open)
        btn_layout.addWidget(self.btn_close)

        # Placeholder area status kamera
        self.status_label = QLabel("🎥 Belum ada kamera dibuka.")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet("color: #64748b; font-size: 13px;")

        main_layout.addLayout(btn_layout)
        main_layout.addSpacing(12)
        main_layout.addWidget(self.status_label)
        main_layout.addStretch()

    # === Efek Glow Universal ===
    def apply_glow_effect(self, widget, color: str):
        """Menambahkan efek glow ke tombol tanpa QSS."""
        effect = QGraphicsDropShadowEffect()
        effect.setBlurRadius(28)
        effect.setOffset(0, 0)
        effect.setColor(QColor(color))
        widget.setGraphicsEffect(effect)

    # === Open Camera Manager ===
    def open_camera_manager(self):
        """Tampilkan popup untuk memilih/tambah kamera"""
        dialog = CameraManagerDialog(self)
        result = dialog.exec_()

        if result == dialog.Accepted:
            cameras = dialog.result_cameras
            if cameras:
                text = "\n".join([f"✅ {c['name']} ({c['type']})" for c in cameras])
                self.status_label.setText(f"{len(cameras)} kamera aktif:\n{text}")
                self.btn_close.setEnabled(True)
            else:
                self.status_label.setText("⚠️ Tidak ada kamera yang dipilih.")
        else:
            self.status_label.setText("❌ Dibatalkan oleh pengguna.")

    # === Close Camera (sementara placeholder) ===
    def close_camera_action(self):
        """Placeholder: nanti menutup semua stream"""
        self.status_label.setText("🔒 Semua kamera telah ditutup.")
        self.btn_close.setEnabled(False)
