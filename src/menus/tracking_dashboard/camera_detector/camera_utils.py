import cv2
from PyQt5.QtGui import QImage

def get_local_camera_list(max_cameras=5):
    """
    Fungsi untuk mendeteksi kamera lokal yang tersedia di komputer.
    Mencoba untuk membuka kamera dengan index dari 0 hingga max_cameras.
    
    Args:
    max_cameras (int): Batas maksimum jumlah kamera yang akan dicoba.

    Returns:
    list: Daftar nama kamera yang terdeteksi.
    """
    cameras = []
    for i in range(max_cameras):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            cameras.append(f"Camera {i}")  # Menambahkan nama kamera berdasarkan index
            cap.release()  # Lepaskan resource setelah digunakan
    return cameras


def convert_to_qimage(frame):
    """
    Fungsi untuk mengonversi frame OpenCV (BGR) menjadi QImage untuk PyQt5.
    
    Args:
    frame (ndarray): Frame yang diambil dari kamera, dalam format BGR.
    
    Returns:
    QImage: Frame yang telah dikonversi menjadi QImage yang dapat ditampilkan di PyQt5.
    """
    height, width, channels = frame.shape
    bytes_per_line = channels * width  # Hitung bytes per line untuk QImage
    qimg = QImage(frame.data, width, height, bytes_per_line, QImage.Format_BGR888)  # Konversi frame ke QImage
    return qimg
