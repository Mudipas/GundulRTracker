import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QHBoxLayout, QRadioButton, QMessageBox
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from login.login_logic import LoginLogic
from menus.menu_dashboard import DashboardWindow   # 👉 Import dashboard


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dan Liris Gundul Tracker - Login")
        self.setFixedSize(420, 520)

        # Load stylesheet
        with open("src/login/login_style.qss", "r") as f:
            self.setStyleSheet(f.read())

        # Inisialisasi logika login
        self.logic = LoginLogic()

        # ====== UI ELEMENTS ======
        self.title_label = QLabel("Dan Liris Gundul Tracker")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Segoe UI", 20, QFont.Bold))
        self.title_label.setObjectName("titleLabel")

        # Username
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")

        # Password + toggle
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)

        self.toggle_button = QPushButton("👁️")
        self.toggle_button.setCheckable(True)
        self.toggle_button.clicked.connect(self.toggle_password)

        pw_layout = QHBoxLayout()
        pw_layout.addWidget(self.password_input)
        pw_layout.addWidget(self.toggle_button)

        # Radio pilihan penyimpanan
        self.local_radio = QRadioButton("Local (Default)")
        self.local_radio.setChecked(True)
        self.sharepoint_radio = QRadioButton("SharePoint (Disabled)")
        self.sharepoint_radio.setEnabled(False)

        radio_layout = QHBoxLayout()
        radio_layout.addWidget(self.local_radio)
        radio_layout.addWidget(self.sharepoint_radio)

        # Tombol login
        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.handle_login)

        # Label status / pesan notifikasi
        self.message_label = QLabel("")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setObjectName("messageLabel")

        # Layout utama
        layout = QVBoxLayout()
        layout.addStretch()
        layout.addWidget(self.title_label)
        layout.addSpacing(20)
        layout.addWidget(self.username_input)
        layout.addLayout(pw_layout)
        layout.addLayout(radio_layout)
        layout.addWidget(self.login_button)
        layout.addWidget(self.message_label)
        layout.addStretch()
        self.setLayout(layout)

    # ====== Fungsi untuk show/hide password ======
    def toggle_password(self):
        """Show / hide password."""
        if self.toggle_button.isChecked():
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.toggle_button.setText("🙈")
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.toggle_button.setText("👁️")

    # ====== Fungsi untuk proses login ======
    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        # === Validasi input kosong ===
        if not username or not password:
            self.message_label.setText("⚠️ Mohon mengisi User Name atau Password")
            self.message_label.setStyleSheet("color: #fbbf24; font-size: 13px;")
            return

        # === Mode Local (default) ===
        if self.local_radio.isChecked():
            status = self.logic.authenticate_local(username, password)
            if status:
                self.message_label.setText("✅ Login Success - Local Mode")
                self.message_label.setStyleSheet("color: #22c55e; font-size: 13px;")

                # === Buka Dashboard & Tutup Login ===
                self.dashboard = DashboardWindow(username=username if username else "Admin")
                self.dashboard.show()
                self.close()

            else:
                self.message_label.setText("❌ Username atau password salah.")
                self.message_label.setStyleSheet("color: #ef4444; font-size: 13px;")

        # === Mode SharePoint (belum aktif) ===
        else:
            self.message_label.setText("⚠️ Mode SharePoint belum diaktifkan.")
            self.message_label.setStyleSheet("color: #60a5fa; font-size: 13px;")


# ====== Menjalankan file langsung ======
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_())
