from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QPainter, QPainterPath
import sys, os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_city_by_id


def rounded_pixmap(pixmap, w, h, radius=14):
    scaled = pixmap.scaled(w, h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    if scaled.width() > w:
        scaled = scaled.copy((scaled.width() - w) // 2, 0, w, h)
    elif scaled.height() > h:
        scaled = scaled.copy(0, (scaled.height() - h) // 2, w, h)
    result = QPixmap(w, h)
    result.fill(Qt.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(0, 0, w, h, radius, radius)
    painter.setClipPath(path)
    painter.drawPixmap(0, 0, scaled)
    painter.end()
    return result


class HistoryPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setStyleSheet("background-color: #f4f6fb;")
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

    def load_history(self, city_id):
        while self.main_layout.count():
            item = self.main_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        city = get_city_by_id(city_id)
        city_name    = city[1]
        city_history = city[2]
        city_image   = city[3]

        # ── Header ──────────────────────────────────────────
        header = QWidget()
        header.setFixedHeight(64)
        header.setStyleSheet("background: #0d1a35;")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(16, 0, 16, 0)
        hl.setSpacing(12)

        back_btn = QPushButton("← Geri")
        back_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.12);
                color: white;
                border-radius: 20px;
                font-size: 18px;
                font-weight: bold;
                border: 1px solid rgba(255,255,255,0.3);
                padding: 6px 20px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.25); }
        """)
        back_btn.clicked.connect(lambda: self.main_window.show_city(city_id))
        hl.addWidget(back_btn)

        title = QLabel(f"📖  {city_name} — Kısa Tarihi")
        title.setStyleSheet("""
            font-size: 26px;
            font-weight: bold;
            color: white;
            background: transparent;
        """)
        hl.addWidget(title, 1, Qt.AlignCenter)

        spacer = QWidget()
        spacer.setFixedWidth(120)
        spacer.setStyleSheet("background: transparent;")
        hl.addWidget(spacer)

        self.main_layout.addWidget(header)

        # ── Scroll ───────────────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { background: #f4f6fb; border: none; }
            QScrollBar:vertical {
                background: #e0e4ef; width: 8px; border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #b0b8d0; border-radius: 4px;
            }
        """)

        container = QWidget()
        container.setStyleSheet("background: #f4f6fb;")
        cl = QVBoxLayout(container)
        cl.setContentsMargins(48, 36, 48, 48)
        cl.setSpacing(32)

        # ── Görsel (daha büyük) ──────────────────────────────
        if city_image:
            img_lbl = QLabel()
            img_lbl.setAlignment(Qt.AlignCenter)
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            px = QPixmap(os.path.join(base_dir, city_image))
            if not px.isNull():
                img_lbl.setPixmap(rounded_pixmap(px, 1100, 500, radius=16))
            else:
                img_lbl.setText("🏛️")
                img_lbl.setStyleSheet("font-size: 72px;")
            cl.addWidget(img_lbl)

        # ── Metin kartı ──────────────────────────────────────
        card = QWidget()
        card.setObjectName("HistoryCard")
        card.setAttribute(Qt.WA_StyledBackground, True)
        card.setStyleSheet("""
            QWidget#HistoryCard {
                background: white;
                border-radius: 16px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(48, 40, 48, 40)

        history_lbl = QLabel(city_history)
        history_lbl.setWordWrap(True)
        history_lbl.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        history_lbl.setStyleSheet("""
            font-size: 22px;
            color: #1a2340;
            background: transparent;
            line-height: 2;
        """)
        card_layout.addWidget(history_lbl)
        cl.addWidget(card)

        scroll.setWidget(container)
        self.main_layout.addWidget(scroll, 1)