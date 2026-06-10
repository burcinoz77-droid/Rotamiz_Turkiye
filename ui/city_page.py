from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QRect
from PyQt5.QtGui import QPixmap, QPainter, QPainterPath, QColor, QLinearGradient
import sys, os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_city_by_id, add_favorite, remove_favorite, is_favorite


def rounded_pixmap(pixmap, w, h, radius=0):
    scaled = pixmap.scaled(w, h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    if scaled.width() > w:
        scaled = scaled.copy((scaled.width() - w) // 2, 0, w, h)
    elif scaled.height() > h:
        scaled = scaled.copy(0, (scaled.height() - h) // 2, w, h)
    return scaled


class CityPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.city_id   = None
        self.city_data = None
        self.init_ui()

    def init_ui(self):
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        self.setLayout(self.main_layout)

    # ── Ana yükleyici ────────────────────────────────────────────────────────
    def load_city(self, city_id):
        self.city_id   = city_id
        self.city_data = get_city_by_id(city_id)

        while self.main_layout.count():
            item = self.main_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        self.page = QWidget(self)
        self.page.setStyleSheet("background-color: #0f0c29;")
        self.main_layout.addWidget(self.page)

        city_name    = self.city_data[1]
        city_history = self.city_data[2]
        city_image   = self.city_data[3]
        base_dir     = os.path.abspath('.')

        # ── Arkaplan ─────────────────────────────────────────────────────────
        self.bg = QLabel(self.page)
        if city_image:
            px = QPixmap(os.path.join(base_dir, city_image))
            if not px.isNull():
                self.bg.setPixmap(px.scaled(1600, 900, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation))
        self.bg.setScaledContents(True)
        self.bg.lower()

        # ── Koyu degrade örtü ─────────────────────────────────────────────
        self.overlay = QLabel(self.page)
        self.overlay.setStyleSheet("""
            background: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0   rgba(0,0,0,0.10),
                stop:0.38 rgba(0,0,0,0.42),
                stop:0.72 rgba(15,12,41,0.88),
                stop:1    rgba(15,12,41,1.0)
            );
        """)
        self.overlay.raise_()

        # ── Geri butonu ───────────────────────────────────────────────────
        self.back_btn = QPushButton("← Geri", self.page)
        self.back_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.18);
                color: white;
                border-radius: 22px;
                font-size: 18px;
                font-weight: bold;
                border: 2px solid rgba(255,255,255,0.45);
                padding: 0 18px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.32); }
        """)
        self.back_btn.setCursor(Qt.PointingHandCursor)
        self.back_btn.clicked.connect(self.main_window.show_map)
        self.back_btn.raise_()

        # ── Favori butonu ────────────────────────────────────────────────
        self._fav_state = is_favorite(city_id)
        self.fav_btn = QPushButton(self.page)
        self.fav_btn.setCursor(Qt.PointingHandCursor)
        self._refresh_fav_btn()

        def toggle():
            if is_favorite(self.city_id):
                remove_favorite(self.city_id)
            else:
                add_favorite(self.city_id, city_name)
            self._fav_state = is_favorite(self.city_id)
            self._refresh_fav_btn()

        self.fav_btn.clicked.connect(toggle)
        self.fav_btn.raise_()

        # ── Şehir adı ────────────────────────────────────────────────────
        self.name_lbl = QLabel(f"📍 {city_name}", self.page)
        self.name_lbl.setStyleSheet("""
            font-size: 68px;
            font-weight: 800;
            color: white;
            background: transparent;
            font-family: 'Segoe UI', Georgia, serif;
            letter-spacing: 1px;
        """)
        self.name_lbl.raise_()

        # ── Slogan ───────────────────────────────────────────────────────
        self.slogan_lbl = QLabel("Kültür, tarih ve medeniyetin buluşma noktası", self.page)
        self.slogan_lbl.setStyleSheet("""
            font-size: 26px;
            color: rgba(255,255,255,0.88);
            background: transparent;
            font-style: italic;
            font-weight: 600;
        """)
        self.slogan_lbl.raise_()

        # ── Kısa tarih metni ─────────────────────────────────────────────
        short_history = (city_history[:240] + "...") if city_history else ""
        self.hist_lbl = QLabel(short_history, self.page)
        self.hist_lbl.setWordWrap(True)
        self.hist_lbl.setStyleSheet("""
            font-size: 22px;
            color: rgba(255,255,255,0.80);
            background: transparent;
            line-height: 1.6;
        """)
        self.hist_lbl.raise_()

        # ── Alt kartlar ──────────────────────────────────────────────────
        self.cards = []
        CARD_DATA = [
            ("🏛️", "Mekanlar",    f"{city_name}'un gezilecek\nyerlerini keşfedin",
             ("#1a56db", "#1e3a8a"),
             lambda: self.main_window.show_places(self.city_id)),
            ("🍽️", "Lezzetler",   f"{city_name}'un meşhur\nlezzetlerini keşfedin",
             ("#ea580c", "#9a3412"),
             lambda: self.main_window.show_foods(self.city_id)),
            ("📖", "Kısa Tarihi", f"{city_name}'un tarihçesini\nöğrenin",
             ("#16a34a", "#14532d"),
             lambda: self.main_window.show_history(self.city_id)),
            ("🖼️", "Galeri",      f"{city_name}'dan\nfotoğraflar",
             ("#9333ea", "#581c87"),
             lambda: self.main_window.show_gallery(self.city_id)),
        ]

        for icon, title, desc, (c1, c2), action in CARD_DATA:
            card = QWidget(self.page)
            card.setStyleSheet(f"""
                QWidget {{
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:1,
                        stop:0 {c1}, stop:1 {c2}
                    );
                    border-radius: 20px;
                }}
                QWidget:hover {{
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:1,
                        stop:0 {c2}, stop:1 {c1}
                    );
                }}
            """)
            card.setCursor(Qt.PointingHandCursor)

            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(28)
            shadow.setOffset(0, 6)
            shadow.setColor(QColor(0, 0, 0, 90))
            card.setGraphicsEffect(shadow)

            cl = QVBoxLayout(card)
            cl.setAlignment(Qt.AlignCenter)
            cl.setSpacing(8)
            cl.setContentsMargins(16, 16, 16, 16)

            icon_lbl = QLabel(icon)
            icon_lbl.setAlignment(Qt.AlignCenter)
            icon_lbl.setStyleSheet("font-size: 48px; background: transparent;")
            cl.addWidget(icon_lbl)

            title_lbl = QLabel(title)
            title_lbl.setAlignment(Qt.AlignCenter)
            title_lbl.setStyleSheet("""
                font-size: 30px; font-weight: 800;
                color: white; background: transparent;
                font-family: 'Segoe UI', sans-serif;
            """)
            cl.addWidget(title_lbl)

            desc_lbl = QLabel(desc)
            desc_lbl.setAlignment(Qt.AlignCenter)
            desc_lbl.setWordWrap(True)
            desc_lbl.setStyleSheet("""
                font-size: 20px;
                color: rgba(255,255,255,0.85);
                background: transparent;
            """)
            cl.addWidget(desc_lbl)

            card.mousePressEvent = lambda e, a=action: a()
            card.raise_()
            self.cards.append(card)

        self._update_positions()

    # ── Favori buton stili ───────────────────────────────────────────────────
    def _refresh_fav_btn(self):
        if is_favorite(self.city_id):
            self.fav_btn.setText("♥")
            self.fav_btn.setStyleSheet("""
                QPushButton {
                    background: #fef2f2;
                    color: #ef4444;
                    border: 2px solid #fca5a5;
                    border-radius: 32px;
                    font-size: 28px;
                    font-weight: bold;
                }
                QPushButton:hover { background: #fee2e2; border-color: #ef4444; }
            """)
        else:
            self.fav_btn.setText("♡")
            self.fav_btn.setStyleSheet("""
                QPushButton {
                    background: rgba(255,255,255,0.88);
                    color: #9ca3af;
                    border: 2px solid #e5e7eb;
                    border-radius: 32px;
                    font-size: 28px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: #fef2f2;
                    color: #ef4444;
                    border-color: #fca5a5;
                }
            """)

    # ── Resize ──────────────────────────────────────────────────────────────
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_positions()

    def _update_positions(self):
        if not self.city_data:
            return

        w = self.width()
        h = self.height()

        self.page.setGeometry(0, 0, w, h)
        self.bg.setGeometry(0, 0, w, h)
        self.overlay.setGeometry(0, 0, w, h)

        # Butonlar
        self.back_btn.setGeometry(20, 18, 130, 46)
        self.fav_btn.setGeometry(w - 78, 14, 64, 64)

        # Metin alanı (ekranın üst-orta bölgesi)
        text_top = int(h * 0.11)
        self.name_lbl.adjustSize()
        self.name_lbl.move(38, text_top)

        self.slogan_lbl.adjustSize()
        self.slogan_lbl.move(42, text_top + 88)

        self.hist_lbl.setFixedWidth(int(w * 0.58))
        self.hist_lbl.adjustSize()
        self.hist_lbl.move(42, text_top + 136)

        # Alt kartlar — eşit genişlik, boşluklu
        gap    = 16
        n      = len(self.cards)
        card_w = (w - gap * (n + 1)) // n
        card_h = int(card_w * 0.52)
        card_h = min(card_h, int(h * 0.30))
        btn_y  = h - card_h - gap

        for i, card in enumerate(self.cards):
            card.setGeometry(gap + i * (card_w + gap), btn_y, card_w, card_h)