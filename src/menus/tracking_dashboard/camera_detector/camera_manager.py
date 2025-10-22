from pathlib import Path
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QWidget,
    QComboBox, QLineEdit, QScrollArea, QMessageBox
)
import cv2


class CameraManagerDialog(QDialog):
    """
    Popup untuk mengelola daftar kamera sebelum membuka feed.
    - Deteksi kamera lokal (index 0..4)
    - Tambah kamera manual (lokal via index, atau IP via URL RTSP/HTTP)
    - Save → mengirim list kamera ke pemanggil (via .result_cameras)
    """

    # (opsional) Sinyal jika ingin dipakai event-driven
    camerasSaved = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Camera Manager")
        self.setModal(True)  # tetap popup, tidak menutup dashboard
        self.resize(520, 420)

        self.result_cameras = []   # akan diisi saat Save: list of dict

        # ====== UI ======
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        title = QLabel("📷 Camera Manager")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        root.addWidget(title)

        subtitle = QLabel("Pilih kamera yang tersedia atau tambahkan kamera IP (RTSP/HTTP).")
        subtitle.setWordWrap(True)
        root.addWidget(subtitle)

        # Area scroll untuk daftar baris kamera
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        root.addWidget(self.scroll_area, 1)

        self.list_container = QWidget()
        self.list_layout = QVBoxLayout(self.list_container)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(8)
        self.scroll_area.setWidget(self.list_container)

        # Tombol add row
        btn_add = QPushButton("＋  Add Camera")
        btn_add.setCursor(Qt.PointingHandCursor)
        btn_add.clicked.connect(self._add_camera_row)
        root.addWidget(btn_add)

        # Baris tombol aksi
        actions = QHBoxLayout()
        actions.addStretch()
        self.btn_save = QPushButton("Save")
        self.btn_close = QPushButton("Close")
        self.btn_save.clicked.connect(self._handle_save)
        self.btn_close.clicked.connect(self.reject)
        actions.addWidget(self.btn_save)
        actions.addWidget(self.btn_close)
        root.addLayout(actions)

        # === isi awal: deteksi kamera lokal ===
        detected = self._detect_local_cameras(max_test=5)
        if detected:
            # Tambahkan satu row per kamera terdeteksi (default: local index)
            for cam in detected:
                self._add_camera_row(prefill_type="local", prefill_value=str(cam["index"]), label_hint=cam["name"])
        else:
            # Minimal satu baris placeholder
            self._add_camera_row(prefill_type="local", prefill_value="0", label_hint="Laptop/USB Camera")

    # ====== Helpers UI ======
    def _add_camera_row(self, prefill_type="local", prefill_value="", label_hint=""):
        """
        Tambah satu baris kamera:
        - Dropdown tipe: local/ip
        - Input: untuk local → index (0,1,2,...) ; untuk ip → URL RTSP/HTTP
        - Label hint di kanan untuk info singkat
        """
        row = QWidget()
        h = QHBoxLayout(row)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)

        cb_type = QComboBox()
        cb_type.addItems(["local", "ip"])
        cb_type.setFixedWidth(90)

        inp = QLineEdit()
        if prefill_type == "local":
            inp.setPlaceholderText("Index (mis. 0 / 1 / 2)")
        else:
            inp.setPlaceholderText("rtsp://... atau http://...")
        inp.setText(prefill_value)

        # Saat tipe diganti, placeholder ikut berubah
        def on_type_changed(ix):
            t = cb_type.currentText().lower()
            if t == "local":
                inp.setPlaceholderText("Index (mis. 0 / 1 / 2)")
            else:
                inp.setPlaceholderText("rtsp://... atau http://...")

        cb_type.currentIndexChanged.connect(on_type_changed)
        cb_type.setCurrentText(prefill_type)

        lbl_hint = QLabel(label_hint or "")
        lbl_hint.setStyleSheet("color: #64748b;")
        lbl_hint.setMinimumWidth(140)

        btn_remove = QPushButton("✖")
        btn_remove.setFixedWidth(28)
        btn_remove.setCursor(Qt.PointingHandCursor)

        def remove_row():
            row.setParent(None)
            row.deleteLater()

        btn_remove.clicked.connect(remove_row)

        h.addWidget(cb_type)
        h.addWidget(inp, 1)
        h.addWidget(lbl_hint)
        h.addWidget(btn_remove)

        self.list_layout.addWidget(row)

    def _collect_rows(self):
        """
        Kumpulkan data dari setiap row menjadi list of dict:
        [
          {"type": "local", "id": 0, "name": "Camera 0"},
          {"type": "ip", "id": "rtsp://x.x.x.x/live", "name": "CCTV IT Room"},
        ]
        """
        items = []
        for i in range(self.list_layout.count()):
            row = self.list_layout.itemAt(i).widget()
            if not row:
                continue
            # Ambil child widget
            cb_type = row.findChildren(QComboBox)[0]
            inp = row.findChildren(QLineEdit)[0]
            lbl = row.findChildren(QLabel)[0]

            t = cb_type.currentText().lower().strip()
            v = inp.text().strip()
            if not v:
                # lewati baris kosong
                continue

            if t == "local":
                # pastikan integer
                try:
                    idx = int(v)
                except ValueError:
                    QMessageBox.warning(self, "Input salah", f"Index kamera harus angka (baris {i+1}).")
                    return None
                items.append({"type": "local", "id": idx, "name": lbl.text() or f"Camera {idx}"})
            else:
                # ip
                if not (v.startswith("rtsp://") or v.startswith("http://") or v.startswith("https://")):
                    QMessageBox.warning(self, "Input salah", f"URL kamera IP harus diawali rtsp:// atau http(s):// (baris {i+1}).")
                    return None
                items.append({"type": "ip", "id": v, "name": lbl.text() or "IP Camera"})
        return items

    # ====== Actions ======
    def _handle_save(self):
        items = self._collect_rows()
        if items is None:
            return
        if not items:
            QMessageBox.information(self, "Tidak ada kamera", "Silakan tambah setidaknya satu kamera.")
            return

        self.result_cameras = items
        # emit signal (opsional, jika ingin subscribe dari pemanggil)
        self.camerasSaved.emit(items)
        self.accept()  # tutup dialog dengan status OK

    # ====== Detection ======
    def _detect_local_cameras(self, max_test=5):
        """
        Coba buka kamera 0..max_test-1. Yang berhasil → masuk daftar.
        Note: CAP_DSHOW membantu di Windows agar lebih cepat.
        """
        found = []
        for idx in range(max_test):
            cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
            if cap is not None and cap.isOpened():
                # Coba ambil satu frame cepat
                ok, _ = cap.read()
                cap.release()
                if ok:
                    found.append({"index": idx, "name": f"Local Camera #{idx}"})
        return found
