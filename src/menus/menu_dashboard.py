# Tambahkan di import paling atas:
from pathlib import Path
import sys
from datetime import datetime
from PyQt5.QtCore import Qt, QSize, QTimer
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QListWidget,
    QListWidgetItem, QStackedWidget, QFrame, QApplication
)
from menus.tracking_dashboard.tracking_dashboard import TrackingDashboard


# Utility kecil untuk ikon teks (placeholder)
def mini_icon(txt="•"):
    btn = QPushButton(txt)
    btn.setFixedSize(28, 28)
    btn.setFlat(True)
    btn.setCursor(Qt.PointingHandCursor)
    return btn

class DashboardWindow(QWidget):
    def __init__(self, username="Admin"):
        super().__init__()
        self.username = username
        self.setWindowTitle("Dan Liris Gundul Tracker - Dashboard")
        self.resize(1100, 700)

        # === Load stylesheet TANPA hardcode path ===
        here = Path(__file__).resolve().parent              # .../src/menus
        qss_path = here / "menu_style.qss"                  # .../src/menus/menu_style.qss
        if qss_path.exists():
            with qss_path.open("r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
                
        # === Root layout ===
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # === Sidebar (navbar) ===
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(240)  # default lebar
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        self.sidebar_layout.setContentsMargins(12, 12, 12, 12)
        self.sidebar_layout.setSpacing(10)

        # Header sidebar: title + toggle
        self.title_label = QLabel("Gundul Tracker")
        self.title_label.setObjectName("sideTitle")
        self.title_label.setAlignment(Qt.AlignLeft)

        self.btn_toggle = QPushButton("≡")
        self.btn_toggle.setObjectName("toggleBtn")
        self.btn_toggle.setFixedHeight(34)
        self.btn_toggle.setCursor(Qt.PointingHandCursor)
        self.btn_toggle.clicked.connect(self.toggle_sidebar)

        header_box = QHBoxLayout()
        header_box.addWidget(self.title_label)
        header_box.addStretch()
        header_box.addWidget(self.btn_toggle)
        self.sidebar_layout.addLayout(header_box)

        # Menu list
        self.menu_list = QListWidget()
        self.menu_list.setObjectName("menuList")
        self.menu_list.setSpacing(6)
        self.menu_list.setSelectionMode(self.menu_list.SingleSelection)

        # Add menu items
        self.add_menu("Home", "🏠")
        self.add_menu("Tracking", "📹")
        self.add_menu("Report", "📄")
        self.add_menu("Setting", "⚙️")
        self.menu_list.setCurrentRow(0)
        self.menu_list.currentRowChanged.connect(self.on_menu_changed)

        self.sidebar_layout.addWidget(self.menu_list)
        self.sidebar_layout.addStretch()

        # === Main area ===
        self.main = QFrame()
        self.main.setObjectName("main")
        v = QVBoxLayout(self.main)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        # Top bar (light/dark toggle right)
        self.topbar = QFrame()
        self.topbar.setObjectName("topbar")
        topbar_layout = QHBoxLayout(self.topbar)
        topbar_layout.setContentsMargins(16, 10, 16, 10)

        self.top_title = QLabel("Dan Liris Gundul Tracker")
        self.top_title.setObjectName("topTitle")
        self.top_title.setFont(QFont("Segoe UI", 12, QFont.Bold))

        topbar_layout.addWidget(self.top_title)
        topbar_layout.addStretch()

        # Light/Dark tiny buttons
        self.btn_light = mini_icon("☀️")  # light
        self.btn_dark  = mini_icon("🌙")  # dark
        self.btn_light.clicked.connect(self.apply_light_mode)
        self.btn_dark.clicked.connect(self.apply_dark_mode)

        topbar_layout.addWidget(self.btn_light)
        topbar_layout.addWidget(self.btn_dark)

        v.addWidget(self.topbar)

        # Stacked pages
        self.pages = QStackedWidget()
        v.addWidget(self.pages, 1)

        # Pages content
        self.page_home = self.build_home_page()
        # self.page_tracking = self.build_dev_page("Tracking")
        self.page_tracking = TrackingDashboard()

        self.page_report = self.build_dev_page("Report")
        self.page_setting = self.build_dev_page("Setting")

        self.pages.addWidget(self.page_home)      # 0
        self.pages.addWidget(self.page_tracking)  # 1
        self.pages.addWidget(self.page_report)    # 2
        self.pages.addWidget(self.page_setting)   # 3

        # Add to root
        root.addWidget(self.sidebar)
        root.addWidget(self.main, 1)

        # Default mode: light
        self.apply_light_mode()

    # ===== Sidebar & Menu =====
    def add_menu(self, text, icon_text):
        item = QListWidgetItem(f"{icon_text}  {text}")
        item.setSizeHint(QSize(100, 40))
        self.menu_list.addItem(item)

    def toggle_sidebar(self):
        # Collapse to narrow width or expand
        if self.sidebar.width() > 80:
            self.sidebar.setFixedWidth(72)
            self.title_label.setVisible(False)
            # Make menu compact (only icons)
            for i in range(self.menu_list.count()):
                t = self.menu_list.item(i).text()
                # keep only first token (icon)
                icon = t.split()[0]
                self.menu_list.item(i).setText(icon)
        else:
            self.sidebar.setFixedWidth(240)
            self.title_label.setVisible(True)
            # restore label + icon
            labels = [("🏠", "Home"), ("📹", "Tracking"), ("📄", "Report"), ("⚙️", "Setting")]
            for i, (ic, name) in enumerate(labels):
                self.menu_list.item(i).setText(f"{ic}  {name}")

    def on_menu_changed(self, idx):
        self.pages.setCurrentIndex(idx)

    # ===== Pages =====
    def build_home_page(self):
        w = QFrame()
        w.setObjectName("page")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(10)

        # Greeting
        self.greet_label = QLabel()
        self.greet_label.setObjectName("greet")
        self.greet_label.setFont(QFont("Segoe UI", 22, QFont.Bold))
        self.update_greeting()

        # Sub menu breadcrumb-like
        self.sub_label = QLabel("Home")
        self.sub_label.setObjectName("sub")
        self.sub_label.setFont(QFont("Segoe UI", 10))

        desc = QLabel("Selamat datang di Dan Liris Gundul Tracker (Home).")
        desc.setObjectName("desc")
        desc.setWordWrap(True)

        lay.addWidget(self.sub_label)
        lay.addWidget(self.greet_label)
        lay.addSpacing(6)
        lay.addWidget(desc)
        lay.addStretch()

        # Timer untuk update greeting per menit (opsional)
        timer = QTimer(w)
        timer.timeout.connect(self.update_greeting)
        timer.start(60_000)

        return w

    def build_dev_page(self, name):
        w = QFrame()
        w.setObjectName("page")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(10)

        self.sub_label_generic = QLabel(name)
        self.sub_label_generic.setObjectName("sub")
        self.sub_label_generic.setFont(QFont("Segoe UI", 10))

        title = QLabel(f"{name} — Dalam pengembangan developer.")
        title.setObjectName("devtitle")
        title.setFont(QFont("Segoe UI", 16, QFont.Medium))

        info = QLabel("Fitur ini sedang kami kembangkan. Nantikan pembaruan berikutnya.")
        info.setObjectName("desc")
        info.setWordWrap(True)

        lay.addWidget(self.sub_label_generic)
        lay.addSpacing(4)
        lay.addWidget(title)
        lay.addWidget(info)
        lay.addStretch()
        return w

    # ===== Theme Modes =====
    def apply_light_mode(self):
        # Ganti kelas root untuk light (stylesheet pakai qproperty / objectName)
        self.setProperty("appTheme", "light")
        self.style().unpolish(self)
        self.style().polish(self)

    def apply_dark_mode(self):
        self.setProperty("appTheme", "dark")
        self.style().unpolish(self)
        self.style().polish(self)

    # ===== Greeting =====
    def update_greeting(self):
        now = datetime.now()
        h = now.hour
        if 5 <= h < 11:
            sapa = "Selamat Pagi"
        elif 11 <= h < 15:
            sapa = "Selamat Siang"
        elif 15 <= h < 18:
            sapa = "Selamat Sore"
        else:
            sapa = "Selamat Malam"
        self.greet_label.setText(f"{sapa}, {self.username}.")

# Debug run mandiri
if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = DashboardWindow(username="Admin")
    w.show()
    sys.exit(app.exec_())
