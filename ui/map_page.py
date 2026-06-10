from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtGui import QPixmap, QPainter, QColor, QFont, QBrush, QPen, QPainterPath, QPolygon
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_city_by_id

class CityPin(QWidget):
    def __init__(self, name, city_id, parent, main_window):
        super().__init__(parent)
        self.city_id = city_id
        self.main_window = main_window
        self.name = name
        self.hovered = False
        self.setFixedSize(90, 85)
        self.setCursor(Qt.PointingHandCursor)

        self.city_pixmap = None
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        city = get_city_by_id(city_id)
        if city and city[3]:
            img_path = os.path.join(base_dir, city[3])
            px = QPixmap(img_path)
            if not px.isNull():
                self.city_pixmap = px

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        cx = self.width() // 2
        size = 28 if self.hovered else 24
        color = QColor("#e53935") if self.hovered else QColor("#1a237e")

        if self.city_pixmap:
            path = QPainterPath()
            path.addEllipse(cx - size, 0, size * 2, size * 2)
            painter.setClipPath(path)
            scaled = self.city_pixmap.scaled(size * 2, size * 2, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            painter.drawPixmap(cx - size, 0, scaled)
            painter.setClipping(False)
            painter.setPen(QPen(color, 2))
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(cx - size, 0, size * 2, size * 2)
        else:
            painter.setBrush(QBrush(color))
            painter.setPen(QPen(QColor("white"), 1))
            painter.drawEllipse(cx - size // 2, 0, size, size)

        tip_y = size * 2 if self.city_pixmap else size
        triangle = QPolygon([
            QPoint(cx - 6, tip_y - 4),
            QPoint(cx + 6, tip_y - 4),
            QPoint(cx, tip_y + 10),
        ])
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(color))
        painter.drawPolygon(triangle)

        painter.setPen(QColor("#1a237e") if not self.hovered else QColor("#e53935"))
        font = QFont("Georgia", 9, QFont.Bold)
        painter.setFont(font)
        text_y = tip_y + 12
        painter.drawText(0, text_y, self.width(), 20, Qt.AlignCenter, self.name)

    def enterEvent(self, event):
        self.hovered = True
        self.update()

    def leaveEvent(self, event):
        self.hovered = False
        self.update()

    def mousePressEvent(self, event):
        self.main_window.show_city(self.city_id)


class MapPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.cities = [
            {"name": "İstanbul",  "city_id": 1,  "rx": 0.161, "ry": 0.170},
            {"name": "İzmir",     "city_id": 3,  "rx": 0.100, "ry": 0.370},
            {"name": "Antalya",   "city_id": 4,  "rx": 0.240, "ry": 0.580},
            {"name": "Çanakkale", "city_id": 5,  "rx": 0.083, "ry": 0.230},
            {"name": "Gaziantep", "city_id": 6,  "rx": 0.520, "ry": 0.540},
            {"name": "Mardin",    "city_id": 7,  "rx": 0.595, "ry": 0.540},
            {"name": "Nevşehir",  "city_id": 8,  "rx": 0.385, "ry": 0.400},
            {"name": "Şanlıurfa", "city_id": 9,  "rx": 0.555, "ry": 0.535},
            {"name": "Tokat",     "city_id": 10, "rx": 0.445, "ry": 0.270},
            {"name": "Trabzon",   "city_id": 11, "rx": 0.520, "ry": 0.155},
            {"name": "Amasya",    "city_id": 12, "rx": 0.410, "ry": 0.245},
        ]
        self.pins = []
        self.map_path = os.path.join(self.base_dir, 'images', 'türkiye_haritası.png')
        self.original_pixmap = QPixmap(self.map_path)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.setLayout(layout)

        # Harita label tüm alanı kaplar
        self.map_label = QLabel(self)
        self.map_label.setAlignment(Qt.AlignCenter)

        # Başlık haritanın üzerinde
        self.title_label = QLabel("Rotamız Türkiye", self)
        self.title_label.setStyleSheet("""
            font-size: 38px;
            font-weight: bold;
            color: black;
            font-family: Georgia, serif;
            background-color: transparent;
        """)

        self.subtitle_label = QLabel("Hangi şehri keşfetmek istersin?", self)
        self.subtitle_label.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #222;
            font-family: Georgia, serif;
            background-color: transparent;
        """)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_map()

    def update_map(self):
        if self.original_pixmap.isNull():
            return

        # Harita tüm pencereyi kaplar
        scaled = self.original_pixmap.scaled(
            self.width(), self.height(),
            Qt.IgnoreAspectRatio,
            Qt.SmoothTransformation
        )
        self.map_label.setPixmap(scaled)
        self.map_label.setGeometry(0, 0, self.width(), self.height())

        map_w = self.width()
        map_h = self.height()

        # Başlık Karadeniz bölgesine yerleştir
        self.title_label.adjustSize()
        self.subtitle_label.adjustSize()
        title_x = (map_w - self.title_label.width()) // 2
        self.title_label.move(title_x, int(map_h * 0.03))
        self.subtitle_label.adjustSize()
        sub_x = (map_w - self.subtitle_label.width()) // 2
        self.subtitle_label.move(sub_x, int(map_h * 0.03) + 50)

        # Pinleri güncelle
        for pin in self.pins:
            pin.setParent(None)
        self.pins.clear()

        for city in self.cities:
            pin = CityPin(city["name"], city["city_id"], self, self.main_window)
            px = int(city["rx"] * map_w) - 45
            py = int(city["ry"] * map_h) - 10
            pin.move(px, py)
            pin.show()
            self.pins.append(pin)

        self.title_label.raise_()
        self.subtitle_label.raise_()