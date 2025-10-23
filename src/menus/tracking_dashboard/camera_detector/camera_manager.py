from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QComboBox, QLineEdit, QScrollArea, QWidget, QHBoxLayout, QMessageBox
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
import cv2
from .camera_utils import convert_to_qimage, get_local_camera_list
from pathlib import Path
from .camera_feed import CameraFeedWidget

class CameraManagerDialog(QDialog):
    camerasSaved = pyqtSignal(list)
    # Variabel global untuk menyimpan window feed
    feed_window = None

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Camera Manager")
        self.setModal(True)
        self.resize(520, 420)

        self.result_cameras = []

        # --- Load QSS for styling ---
        qss_path = Path(__file__).parent / "camera_manager.qss"  # Assuming camera_manager.qss is in the same directory
        if qss_path.exists():
            with open(qss_path, "r") as f:
                self.setStyleSheet(f.read())  # Applying stylesheet from QSS file

        # Main layout
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        # Title
        title = QLabel("📷 Camera Manager")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        root.addWidget(title)

        subtitle = QLabel("Pilih kamera yang tersedia atau tambahkan kamera IP (RTSP/HTTP).")
        subtitle.setWordWrap(True)
        root.addWidget(subtitle)

        # Scroll Area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        root.addWidget(self.scroll_area, 1)

        self.list_container = QWidget()
        self.list_layout = QVBoxLayout(self.list_container)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(8)
        self.scroll_area.setWidget(self.list_container)

        # Add Camera Button
        btn_add = QPushButton("＋  Add Camera")
        btn_add.setCursor(Qt.PointingHandCursor)
        btn_add.setObjectName("btnAdd")  # Set objectName
        btn_add.clicked.connect(self._add_camera_row)
        root.addWidget(btn_add)

         # Actions (Save, Close)
        actions = QHBoxLayout()
        actions.addStretch()
        self.btn_save = QPushButton("Save")
        self.btn_save.setObjectName("btnSave")  # Set objectName for styling
        self.btn_save.clicked.connect(self._handle_save)
        self.btn_close = QPushButton("Close")
        self.btn_close.setObjectName("btnClose")  # Set objectName for styling
        self.btn_close.clicked.connect(self.reject)
        actions.addWidget(self.btn_save)
        actions.addWidget(self.btn_close)
        root.addLayout(actions)

        # Detect local cameras and show them
        detected = self._detect_local_cameras(max_test=5)
        if detected:
            for cam in detected:
                self._add_camera_row(prefill_type="local", prefill_value=str(cam["index"]), label_hint=cam["name"])
        else:
            self._add_camera_row(prefill_type="local", prefill_value="0", label_hint="Laptop/USB Camera")

    def _add_camera_row(self, prefill_type="local", prefill_value="", label_hint=""):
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
        items = []
        for i in range(self.list_layout.count()):
            row = self.list_layout.itemAt(i).widget()
            if not row:
                continue
            cb_type = row.findChildren(QComboBox)[0]
            inp = row.findChildren(QLineEdit)[0]
            lbl = row.findChildren(QLabel)[0]

            t = cb_type.currentText().lower().strip()
            v = inp.text().strip()
            if not v:
                continue

            if t == "local":
                try:
                    idx = int(v)
                except ValueError:
                    QMessageBox.warning(self, "Input salah", f"Index kamera harus angka (baris {i+1}).")
                    return None
                items.append({"type": "local", "id": idx, "name": lbl.text() or f"Camera {idx}"})
            else:
                if not (v.startswith("rtsp://") or v.startswith("http://") or v.startswith("https://")):
                    QMessageBox.warning(self, "Input salah", f"URL kamera IP harus diawali rtsp:// atau http(s):// (baris {i+1}).")
                    return None
                items.append({"type": "ip", "id": v, "name": lbl.text() or "IP Camera"})
        return items

    def _handle_save(self):
        items = self._collect_rows()
        if items is None:
            return
        if not items:
            QMessageBox.information(self, "Tidak ada kamera", "Silakan tambah setidaknya satu kamera.")
            return

        self.result_cameras = items
        self.camerasSaved.emit(items)
        self.open_camera_feed(items)  # Call open camera feed before closing the dialog
        self.accept()  # Close dialog with OK status

    def open_camera_feed(self, cameras):
        # Pastikan kita mendapatkan data kamera yang benar
        if not cameras:
            QMessageBox.warning(self, "No Cameras", "Tidak ada kamera yang dipilih!")
            return

        # Tutup window feed sebelumnya jika ada
        if CameraManagerDialog.feed_window:
            CameraManagerDialog.feed_window.close()

        # Buat window feed sebagai variabel kelas agar tidak ikut ter-close
        CameraManagerDialog.feed_window = CameraFeedWidget(cameras, parent=None)
        CameraManagerDialog.feed_window.setAttribute(Qt.WA_DeleteOnClose, False)  # Jangan auto-delete
        CameraManagerDialog.feed_window.show()  # Memanggil show() untuk menampilkan window
        print("Membuka jendela kamera dengan kamera:", cameras)

        # Cek apakah jendela muncul dengan benar
        if not CameraManagerDialog.feed_window.isVisible():
            print("Jendela kamera tidak tampil!")

    def _detect_local_cameras(self, max_test=5):
        found = []
        for idx in range(max_test):
            cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
            if cap.isOpened():
                ok, _ = cap.read()
                cap.release()
                if ok:
                    found.append({"index": idx, "name": f"Local Camera #{idx}"})
        return found
