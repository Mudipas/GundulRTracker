from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QGridLayout, QHBoxLayout, QSizePolicy
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import Qt
import cv2

class CameraFeedWidget(QWidget):
    def __init__(self, cameras, parent=None, columns: int = 2):
        super().__init__(parent)
        self.setWindowTitle("Camera Feed")
        self.setWindowFlag(Qt.WindowStaysOnTopHint, True)

        if not cameras:
            # Tampilan kosong
            empty = QLabel("Daftar kamera kosong.")
            lay = QVBoxLayout(self)
            lay.addWidget(empty)
            return

        self.cameras = cameras
        self.columns = max(1, columns)
        self.captures = []  # list of (dict camera, cv2.VideoCapture)
        self.labels = []    # list of QLabel penampil frame

        grid = QGridLayout()
        grid.setSpacing(8)
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.addLayout(grid)

        # Inisialisasi setiap kamera
        for idx, cam in enumerate(self.cameras):
            cam_type = cam.get('type')
            cam_id = cam.get('id')
            capture = None
            if cam_type == 'local':
                try:
                    cam_index = int(cam_id)
                except (ValueError, TypeError):
                    cam_index = 0
                # Coba MSMF dulu, lalu default
                capture = cv2.VideoCapture(cam_index, cv2.CAP_MSMF)
                if not capture.isOpened():
                    capture.release()
                    capture = cv2.VideoCapture(cam_index)
            else:
                capture = cv2.VideoCapture(str(cam_id))

            self.captures.append((cam, capture))

            # Buat container vertikal untuk label judul + frame
            container = QVBoxLayout()
            title_label = QLabel(f"{cam.get('name','Camera')} ({cam_type})")
            title_label.setAlignment(Qt.AlignCenter)
            title_label.setStyleSheet("font-weight: bold;")
            frame_label = QLabel("Menghubungkan...")
            frame_label.setAlignment(Qt.AlignCenter)
            frame_label.setStyleSheet("background:#111; color:#ccc; border:1px solid #333;")
            frame_label.setMinimumSize(240, 180)
            frame_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            container.addWidget(title_label)
            container.addWidget(frame_label)

            wrapper = QWidget()
            wrapper.setLayout(container)
            r = idx // self.columns
            c = idx % self.columns
            grid.addWidget(wrapper, r, c)
            self.labels.append(frame_label)

        # Timer untuk update semua feed
        self.timer = self.startTimer(40)  # ~25 FPS target (adjustable)

    def timerEvent(self, event):
        # Loop semua kamera
        for (cam, cap), lbl in zip(self.captures, self.labels):
            if not cap or not cap.isOpened():
                lbl.setText("Tidak ada sinyal kamera.")
                continue
            ret, frame = cap.read()
            if ret and frame is not None:
                qt_image = self.convert_to_qimage(frame)
                lbl.setPixmap(QPixmap.fromImage(qt_image))
            else:
                lbl.setText("Tidak ada sinyal kamera.")

    def convert_to_qimage(self, frame):
        """Convert OpenCV BGR image to QImage."""
        height, width, channel = frame.shape
        bytes_per_line = 3 * width
        return QImage(frame.data, width, height, bytes_per_line, QImage.Format_BGR888)

    def closeEvent(self, event):
        # Release semua capture
        for cam, cap in self.captures:
            if cap:
                cap.release()
        event.accept()
