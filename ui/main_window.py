from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QStackedWidget, QGraphicsDropShadowEffect, QFrame
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from ui.map_page       import MapPage
from ui.city_page      import CityPage
from ui.places_page    import PlacesPage
from ui.foods_page     import FoodsPage
from ui.history_page   import HistoryPage
from ui.favorites_page import FavoritesPage
from ui.about_page     import AboutPage
from ui.login_page     import LoginPage
from ui.trips_page     import TripsPage
from ui.memories_page  import MemoriesPage
from ui.gallery_page   import GalleryPage


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Rotamız Türkiye")
        self.setMinimumSize(1200, 700)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.login_page = LoginPage(self)
        self.stack.addWidget(self.login_page)

        self.main_widget = QWidget()
        main_layout = QHBoxLayout(self.main_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # ── Sidebar ──────────────────────────────────────────────────────────
        sidebar = QWidget()
        sidebar.setFixedWidth(280)
        sidebar.setObjectName("Sidebar")
        sidebar.setAttribute(Qt.WA_StyledBackground, True)
        sidebar.setStyleSheet("""
            QWidget#Sidebar {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1e1b4b,
                    stop:0.5 #312e81,
                    stop:1 #1e1b4b
                );
            }
        """)

        sidebar_shadow = QGraphicsDropShadowEffect()
        sidebar_shadow.setBlurRadius(24)
        sidebar_shadow.setOffset(4, 0)
        sidebar_shadow.setColor(QColor(0, 0, 0, 120))
        sidebar.setGraphicsEffect(sidebar_shadow)

        sb = QVBoxLayout(sidebar)
        sb.setContentsMargins(12, 24, 12, 20)
        sb.setSpacing(6)

        # Logo
        logo_widget = QWidget()
        logo_widget.setStyleSheet("""
            background: rgba(255,255,255,0.08);
            border-radius: 16px;
        """)
        logo_widget.setAttribute(Qt.WA_StyledBackground, True)
        logo_layout = QVBoxLayout(logo_widget)
        logo_layout.setContentsMargins(10, 14, 10, 14)
        logo_layout.setSpacing(4)

        logo_icon = QLabel("🗺️")
        logo_icon.setAlignment(Qt.AlignCenter)
        logo_icon.setStyleSheet("font-size: 40px; background: transparent;")
        logo_layout.addWidget(logo_icon)

        logo_text = QLabel("Rotamız\nTürkiye")
        logo_text.setAlignment(Qt.AlignCenter)
        logo_text.setStyleSheet("""
            color: white;
            font-size: 18px;
            font-weight: 800;
            background: transparent;
            letter-spacing: 0.5px;
            font-family: 'Segoe UI', sans-serif;
        """)
        logo_layout.addWidget(logo_text)
        sb.addWidget(logo_widget)
        sb.addSpacing(16)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color: rgba(255,255,255,0.15); background: rgba(255,255,255,0.15); border: none; max-height: 1px;")
        sb.addWidget(sep)
        sb.addSpacing(10)

        menu_items = [
            ("🏠", "Ana Sayfa",   self.show_map),
            ("❤️", "Favorilerim", self.show_favorites),
            ("🧭", "Gezilerim",   self.show_trips),
            ("📸", "Anılarım",    self.show_memories),
            ("ℹ️", "Hakkımızda",  self.show_about),
        ]

        for icon, label, action in menu_items:
            btn = self._make_menu_btn(icon, label, action)
            sb.addWidget(btn)

        sb.addStretch()

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        sep2.setStyleSheet("color: rgba(255,255,255,0.15); background: rgba(255,255,255,0.15); border: none; max-height: 1px;")
        sb.addWidget(sep2)
        sb.addSpacing(10)

        logout_btn = QPushButton("🚪   Çıkış Yap")
        logout_btn.setFixedHeight(52)
        logout_btn.setCursor(Qt.PointingHandCursor)
        logout_btn.setStyleSheet("""
            QPushButton {
                color: rgba(255,255,255,0.75);
                background: rgba(255,255,255,0.07);
                border-radius: 12px;
                font-size: 16px;
                font-weight: 600;
                text-align: left;
                padding-left: 18px;
                border: 1px solid rgba(255,255,255,0.10);
                font-family: 'Segoe UI', sans-serif;
            }
            QPushButton:hover {
                background: rgba(239,68,68,0.30);
                color: white;
                border-color: rgba(239,68,68,0.50);
            }
        """)
        logout_btn.clicked.connect(self.logout)
        sb.addWidget(logout_btn)

        footer = QLabel("© 2026 Rotamız Türkiye")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color: rgba(255,255,255,0.35); font-size: 11px; background: transparent; padding-top: 6px;")
        sb.addWidget(footer)

        main_layout.addWidget(sidebar)

        # ── Sayfa yığını ─────────────────────────────────────────────────────
        self.content_stack = QStackedWidget()
        main_layout.addWidget(self.content_stack)

        self.map_page       = MapPage(self)
        self.city_page      = CityPage(self)
        self.places_page    = PlacesPage(self)
        self.foods_page     = FoodsPage(self)
        self.history_page   = HistoryPage(self)
        self.favorites_page = FavoritesPage(self)
        self.about_page     = AboutPage(self)
        self.trips_page     = TripsPage(self)
        self.memories_page  = MemoriesPage(self)
        self.gallery_page   = GalleryPage(self)

        for page in [
            self.map_page, self.city_page, self.places_page,
            self.foods_page, self.history_page, self.favorites_page,
            self.about_page, self.trips_page, self.memories_page,
            self.gallery_page,
        ]:
            self.content_stack.addWidget(page)

        self.stack.addWidget(self.main_widget)
        self.stack.setCurrentWidget(self.login_page)

    def _make_menu_btn(self, icon, label, action):
        btn = QWidget()
        btn.setFixedHeight(58)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setObjectName("MenuBtn")
        btn.setAttribute(Qt.WA_StyledBackground, True)
        btn.setStyleSheet("""
            QWidget#MenuBtn {
                border-radius: 14px;
                background: transparent;
            }
            QWidget#MenuBtn:hover {
                background: rgba(255,255,255,0.12);
            }
        """)

        row = QHBoxLayout(btn)
        row.setContentsMargins(14, 0, 14, 0)
        row.setSpacing(12)

        icon_lbl = QLabel(icon)
        icon_lbl.setFixedSize(36, 36)
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_lbl.setStyleSheet("font-size: 24px; background: transparent;")
        row.addWidget(icon_lbl)

        text_lbl = QLabel(label)
        text_lbl.setStyleSheet("""
            color: rgba(255,255,255,0.90);
            font-size: 17px;
            font-weight: 600;
            background: transparent;
            font-family: 'Segoe UI', sans-serif;
        """)
        row.addWidget(text_lbl)
        row.addStretch()

        btn.mousePressEvent = lambda e: action()
        return btn

    def show_map(self):
        self.stack.setCurrentWidget(self.main_widget)
        self.content_stack.setCurrentWidget(self.map_page)

    def show_city(self, city_id):
        self.city_page.load_city(city_id)
        self.stack.setCurrentWidget(self.main_widget)
        self.content_stack.setCurrentWidget(self.city_page)

    def show_places(self, city_id):
        self.places_page.load_places(city_id)
        self.stack.setCurrentWidget(self.main_widget)
        self.content_stack.setCurrentWidget(self.places_page)

    def show_foods(self, city_id):
        self.foods_page.load_foods(city_id)
        self.stack.setCurrentWidget(self.main_widget)
        self.content_stack.setCurrentWidget(self.foods_page)

    def show_history(self, city_id):
        self.history_page.load_history(city_id)
        self.stack.setCurrentWidget(self.main_widget)
        self.content_stack.setCurrentWidget(self.history_page)

    def show_favorites(self):
        self.favorites_page.load_favorites()
        self.stack.setCurrentWidget(self.main_widget)
        self.content_stack.setCurrentWidget(self.favorites_page)

    def show_trips(self):
        self.trips_page.load_trips()
        self.stack.setCurrentWidget(self.main_widget)
        self.content_stack.setCurrentWidget(self.trips_page)

    def show_memories(self):
        self.memories_page.load_memories()
        self.stack.setCurrentWidget(self.main_widget)
        self.content_stack.setCurrentWidget(self.memories_page)

    def show_about(self):
        self.stack.setCurrentWidget(self.main_widget)
        self.content_stack.setCurrentWidget(self.about_page)

    def show_gallery(self, city_id):
        from database.db import get_city_by_id
        city_data = get_city_by_id(city_id)
        city_name = city_data[1] if city_data else ""
        self.gallery_page.load_gallery(city_id, city_name)
        self.stack.setCurrentWidget(self.main_widget)
        self.content_stack.setCurrentWidget(self.gallery_page)

    def logout(self):
        self.stack.setCurrentWidget(self.login_page)