from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QGridLayout, QFrame, QGraphicsDropShadowEffect,
    QLineEdit, QSizePolicy)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QPixmap, QColor, QPainter, QPainterPath, QFont, QLinearGradient, QBrush
import sys, os, json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import (get_favorites, remove_favorite, get_city_by_id,
                          get_places_by_city, get_foods_by_city)

# ── favorites.json yolu (places_page ile aynı) ───────────────────────────────
FAVORITES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "favorites.json")

def load_json_favorites():
    try:
        if os.path.exists(FAVORITES_FILE):
            with open(FAVORITES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {"places": [], "foods": []}

def save_json_favorites(data):
    try:
        with open(FAVORITES_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def remove_json_favorite(item_type, item_id):
    data = load_json_favorites()
    key = item_type + "s"
    if item_id in data.get(key, []):
        data[key].remove(item_id)
        save_json_favorites(data)

# ── Renk/emoji tabloları ─────────────────────────────────────────────────────
CITY_PALETTES = {
    "trabzon":   ("#1b5e20", "#43a047"), "istanbul": ("#880e4f", "#e91e8c"),
    "ankara":    ("#e65100", "#ff7043"), "izmir":    ("#006064", "#00acc1"),
    "mardin":    ("#4a148c", "#9c27b0"), "çanakkale":("#1a237e", "#1976d2"),
    "antalya":   ("#bf360c", "#f4511e"), "bursa":    ("#2e7d32", "#66bb6a"),
    "konya":     ("#33691e", "#8bc34a"), "kapadokya":("#b71c1c", "#ef5350"),
    "default":   ("#1a237e", "#3949ab"),
}
CITY_EMOJIS = {
    "trabzon":"🌊","istanbul":"🕌","ankara":"🏛️","izmir":"⚓",
    "mardin":"🏺","çanakkale":"⚔️","antalya":"🏖️","bursa":"🌿",
    "konya":"🌾","kapadokya":"🎈","default":"🏙️",
}

TYPE_META = {
    "city":  {"label":"Şehir",  "emoji":"🏙️","colors":("#1a237e","#3949ab"),"bg":"#e8eaf6"},
    "place": {"label":"Mekan",  "emoji":"🏛️","colors":("#0d47a1","#1976d2"),"bg":"#e3f2fd"},
    "food":  {"label":"Yemek",  "emoji":"🍽️","colors":("#bf360c","#e64a19"),"bg":"#fbe9e7"},
}

def get_palette(name):
    return CITY_PALETTES.get(name.lower(), CITY_PALETTES["default"])

def get_emoji(name):
    return CITY_EMOJIS.get(name.lower(), CITY_EMOJIS["default"])

def rounded_pixmap(pixmap, w, h, radius=14):
    scaled = pixmap.scaled(w, h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    if scaled.width() > w:
        scaled = scaled.copy((scaled.width()-w)//2, 0, w, h)
    elif scaled.height() > h:
        scaled = scaled.copy(0, (scaled.height()-h)//2, w, h)
    out = QPixmap(w, h)
    out.fill(Qt.transparent)
    p = QPainter(out)
    p.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(0, 0, w, h, radius, radius)
    p.setClipPath(path)
    p.drawPixmap(0, 0, scaled)
    p.end()
    return out

def draw_placeholder(w, h, name, item_type, radius=14):
    if item_type == "city":
        c1, c2 = get_palette(name)
        emoji = get_emoji(name)
    elif item_type == "place":
        c1, c2 = "#0d47a1", "#42a5f5"
        emoji = "🏛️"
    else:
        c1, c2 = "#bf360c", "#ff7043"
        emoji = "🍽️"

    pix = QPixmap(w, h)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(0, 0, w, h, radius, radius)
    grad = QLinearGradient(0, 0, w, h)
    grad.setColorAt(0, QColor(c1))
    grad.setColorAt(1, QColor(c2))
    p.fillPath(path, QBrush(grad))
    p.setFont(QFont("Segoe UI Emoji", 44))
    p.setPen(QColor(255, 255, 255, 200))
    p.drawText(pix.rect(), Qt.AlignCenter, emoji)
    p.end()
    return pix


# ── Kart ─────────────────────────────────────────────────────────────────────
class FavCard(QFrame):
    delete_requested = pyqtSignal(dict)
    visit_requested  = pyqtSignal(dict)

    CARD_W, CARD_H = 260, 300
    IMG_H = 175

    def __init__(self, item: dict, parent=None):
        super().__init__(parent)
        self.item = item
        self.setFixedSize(self.CARD_W, self.CARD_H)
        self.setCursor(Qt.PointingHandCursor)
        self._build()

    def _build(self):
        self.setObjectName("FavCard")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("""
            QFrame#FavCard {
                background: white;
                border-radius: 16px;
                border: none;
            }
        """)
        sh = QGraphicsDropShadowEffect(self)
        sh.setBlurRadius(20); sh.setOffset(0, 5)
        sh.setColor(QColor(0, 0, 0, 45))
        self.setGraphicsEffect(sh)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Resim + kalp rozeti container ──
        img_container = QWidget()
        img_container.setFixedSize(self.CARD_W, self.IMG_H)
        img_container.setStyleSheet("background: transparent;")

        img_lbl = QLabel(img_container)
        img_lbl.setFixedSize(self.CARD_W, self.IMG_H)
        img_lbl.setAlignment(Qt.AlignCenter)

        base_dir = os.path.abspath(".")
        img_path = self.item.get("image_path", "")
        loaded = False
        if img_path:
            full = os.path.join(base_dir, img_path)
            if os.path.exists(full):
                px = QPixmap(full)
                if not px.isNull():
                    img_lbl.setPixmap(rounded_pixmap(px, self.CARD_W, self.IMG_H, radius=16))
                    loaded = True
        if not loaded:
            img_lbl.setPixmap(draw_placeholder(self.CARD_W, self.IMG_H,
                                               self.item.get("name",""),
                                               self.item.get("type","city"),
                                               radius=16))

        # sag ust kose kalp rozeti
        heart = QLabel("❤️", img_container)
        heart.setFixedSize(36, 36)
        heart.setAlignment(Qt.AlignCenter)
        heart.setStyleSheet("background: rgba(255,255,255,0.92); border-radius: 18px; font-size: 17px;")
        heart.move(self.CARD_W - 44, 8)
        heart.raise_()

        root.addWidget(img_container)

        # ── Tür rozeti ──
        meta = TYPE_META.get(self.item.get("type","city"), TYPE_META["city"])
        badge_row = QHBoxLayout()
        badge_row.setContentsMargins(10, 6, 10, 0)
        badge = QLabel(f"{meta['emoji']} {meta['label']}")
        badge.setStyleSheet(f"""
            background-color: {meta['bg']};
            color: {meta['colors'][0]};
            border-radius: 8px;
            font-size: 11px;
            font-weight: 700;
            padding: 2px 8px;
        """)
        badge_row.addWidget(badge)
        badge_row.addStretch()

        # Silme butonu
        del_btn = QPushButton("🗑️")
        del_btn.setFixedSize(28, 28)
        del_btn.setStyleSheet("""
            QPushButton { background:#fce4ec; border-radius:8px; font-size:13px; border:none; }
            QPushButton:hover { background:#ef9a9a; }
        """)
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self.item))
        badge_row.addWidget(del_btn)
        root.addLayout(badge_row)

        # ── İsim ──
        name_lbl = QLabel(self.item.get("name",""))
        name_lbl.setWordWrap(True)
        name_lbl.setStyleSheet("""
            font-size: 17px; font-weight: 800;
            color: #1a237e; background: transparent;
            padding: 2px 10px 0 10px;
        """)
        root.addWidget(name_lbl)

        # ── Alt bilgi (şehir adı veya tarih) ──
        sub = self.item.get("sub","")
        if sub:
            sub_lbl = QLabel(sub)
            sub_lbl.setStyleSheet("font-size:12px;color:#888;background:transparent;padding:0 10px;")
            root.addWidget(sub_lbl)

        root.addStretch()

        # ── Git butonu ──
        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(10, 0, 10, 10)
        visit_btn = QPushButton("Git  →")
        visit_btn.setFixedHeight(30)
        visit_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {meta['colors'][0]}, stop:1 {meta['colors'][1]});
                color: white; border-radius: 10px;
                font-size: 13px; font-weight: 700; border:none;
            }}
            QPushButton:hover {{ opacity: 0.85; }}
        """)
        visit_btn.clicked.connect(lambda: self.visit_requested.emit(self.item))
        btn_row.addWidget(visit_btn)
        root.addLayout(btn_row)


# ── Arama çubuğu ─────────────────────────────────────────────────────────────
class SearchBar(QWidget):
    text_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        self.field = QLineEdit()
        self.field.setPlaceholderText("🔍  Favorilerde ara...")
        self.field.setFixedHeight(42)
        self.field.setStyleSheet("""
            QLineEdit {
                background: white;
                border: 2px solid #c5cae9;
                border-radius: 14px;
                font-size: 15px;
                color: #1a237e;
                padding: 0 16px;
            }
            QLineEdit:focus { border-color: #3949ab; }
        """)
        self.field.textChanged.connect(self.text_changed.emit)
        lay.addWidget(self.field)


# ── Sekme butonu ─────────────────────────────────────────────────────────────
class TabBtn(QPushButton):
    def __init__(self, label, active=False, parent=None):
        super().__init__(label, parent)
        self.setCheckable(True)
        self.setChecked(active)
        self.setFixedHeight(36)
        self.setMinimumWidth(110)
        self.setCursor(Qt.PointingHandCursor)
        self._refresh()
        self.toggled.connect(lambda _: self._refresh())

    def _refresh(self):
        if self.isChecked():
            self.setStyleSheet("""
                QPushButton {
                    background: white;
                    color: #1a237e;
                    border-radius: 12px;
                    font-size: 14px;
                    font-weight: 800;
                    border: none;
                    padding: 0 16px;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    color: rgba(255,255,255,0.75);
                    border-radius: 12px;
                    font-size: 14px;
                    font-weight: 600;
                    border: none;
                    padding: 0 16px;
                }
                QPushButton:hover { color: white; background: rgba(255,255,255,0.15); }
            """)


# ── Ana sayfa ─────────────────────────────────────────────────────────────────
class FavoritesPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self._all_items   = []   # tüm favori dict listesi
        self._active_tab  = "all"
        self._search_text = ""
        self._init_ui()

    def _init_ui(self):
        self.setStyleSheet("background-color: #f0f2f8;")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # ── Header ───────────────────────────────────────────────────────────
        header = QWidget()
        header.setMinimumHeight(125)
        header.setMaximumHeight(140)
        header.setObjectName("FavHeader")
        header.setAttribute(Qt.WA_StyledBackground, True)
        header.setStyleSheet("""
            QWidget#FavHeader {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #0d1757, stop:0.5 #1a237e, stop:1 #283593);
            }
        """)
        h_lay = QVBoxLayout(header)
        h_lay.setContentsMargins(24, 14, 24, 10)
        h_lay.setSpacing(10)

        # Başlık + sayaç
        top_row = QHBoxLayout()
        title = QLabel("❤️  Favorilerim")
        title.setStyleSheet("""
            font-size: 40px;
            font-weight: 900;
            color: white;
            letter-spacing: 2px;
            background: transparent;
            text-shadow: none;
        """)
        top_row.addWidget(title)
        top_row.addStretch()
        self.count_lbl = QLabel("")
        self.count_lbl.setStyleSheet("""
            background:rgba(255,255,255,0.22);color:white;
            border-radius:12px;font-size:13px;font-weight:700;padding:3px 14px;
        """)
        top_row.addWidget(self.count_lbl)
        h_lay.addLayout(top_row)

        # Sekmeler + arama
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(6)

        self.tab_btns = {}
        tabs = [("all","Tümü"),("city","Şehirler"),("place","Mekanlar"),("food","Yemekler")]
        for key, label in tabs:
            btn = TabBtn(label, active=(key=="all"))
            btn.clicked.connect(lambda _, k=key, b=btn: self._on_tab(k, b))
            bottom_row.addWidget(btn)
            self.tab_btns[key] = btn

        bottom_row.addSpacing(16)

        # Arama
        self.search = SearchBar()
        self.search.setFixedWidth(260)
        self.search.text_changed.connect(self._on_search)
        bottom_row.addWidget(self.search)
        bottom_row.addStretch()
        h_lay.addLayout(bottom_row)

        outer.addWidget(header)

        # ── Scroll ───────────────────────────────────────────────────────────
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setStyleSheet("""
            QScrollArea { background:#f0f2f8; border:none; }
            QScrollBar:vertical { background:#e0e4f0; width:8px; border-radius:4px; }
            QScrollBar::handle:vertical { background:#9fa8da; border-radius:4px; min-height:30px; }
        """)

        self.container = QWidget()
        self.container.setStyleSheet("background:#f0f2f8;")
        self.grid = QGridLayout(self.container)
        self.grid.setContentsMargins(28, 24, 28, 28)
        self.grid.setSpacing(20)
        self.grid.setAlignment(Qt.AlignTop | Qt.AlignLeft)

        self.scroll.setWidget(self.container)
        outer.addWidget(self.scroll)

    # ── Veri yükleme ─────────────────────────────────────────────────────────
    def load_favorites(self):
        self._all_items = []
        base_dir = os.path.abspath(".")

        # 1) Şehir favorileri (DB)
        for fav in get_favorites():
            # fav: (id, city_id, city_name, date_added)
            city_id   = fav[1]
            city_name = fav[2]
            city_data = get_city_by_id(city_id)
            img = city_data[3] if city_data and len(city_data) > 3 else ""
            date_str = fav[3].split(" ")[0] if fav[3] else ""
            self._all_items.append({
                "type":       "city",
                "id":         city_id,
                "name":       city_name,
                "image_path": img,
                "sub":        f"📅 {date_str}",
                "db_id":      city_id,
            })

        # 2) Mekan / yemek favorileri (JSON)
        jfav = load_json_favorites()

        place_ids = jfav.get("places", [])
        food_ids  = jfav.get("foods",  [])

        # Tüm şehirlerdeki mekanlara bak
        from database.db import get_all_cities
        all_cities = get_all_cities()
        for city in all_cities:
            city_id   = city[0]
            city_name = city[1]

            for place in get_places_by_city(city_id):
                if place[0] in place_ids:
                    # place: (id, city_id, name, description, image_path, ...)
                    img = place[4] if len(place) > 4 else ""
                    self._all_items.append({
                        "type":       "place",
                        "id":         place[0],
                        "name":       place[2],
                        "image_path": img,
                        "sub":        f"📍 {city_name}",
                        "city_id":    city_id,
                    })

            for food in get_foods_by_city(city_id):
                if food[0] in food_ids:
                    # food: (id, city_id, name, description, image_path, ...)
                    img = food[4] if len(food) > 4 else ""
                    self._all_items.append({
                        "type":       "food",
                        "id":         food[0],
                        "name":       food[2],
                        "image_path": img,
                        "sub":        f"📍 {city_name}",
                        "city_id":    city_id,
                    })

        self._render()

    # ── Sekme / arama ────────────────────────────────────────────────────────
    def _on_tab(self, key, clicked_btn):
        self._active_tab = key
        for k, b in self.tab_btns.items():
            b.setChecked(k == key)
        self._render()

    def _on_search(self, text):
        self._search_text = text.strip().lower()
        self._render()

    # ── Grid render ──────────────────────────────────────────────────────────
    def _render(self):
        # Temizle
        for i in reversed(range(self.grid.count())):
            item = self.grid.itemAt(i)
            if item and item.widget():
                item.widget().setParent(None)

        # Filtrele
        items = self._all_items
        if self._active_tab != "all":
            items = [x for x in items if x["type"] == self._active_tab]
        if self._search_text:
            items = [x for x in items if self._search_text in x["name"].lower()
                     or self._search_text in x.get("sub","").lower()]

        # Sayaç güncelle
        total = len(self._all_items)
        shown = len(items)
        if self._active_tab == "all" and not self._search_text:
            self.count_lbl.setText(f"{total} favori")
        else:
            self.count_lbl.setText(f"{shown} / {total}")

        if not items:
            self._show_empty()
            return

        cols = 4
        for idx, item in enumerate(items):
            card = FavCard(item)
            card.delete_requested.connect(self._delete)
            card.visit_requested.connect(self._visit)
            self.grid.addWidget(card, idx // cols, idx % cols)

        for c in range(cols):
            self.grid.setColumnStretch(c, 1)

    def _show_empty(self):
        lbl = QLabel("Burada henüz favori yok.\n\nŞehirleri, mekanları ve yemekleri ❤️ ile favorile!")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("color:#9fa8da;font-size:18px;font-weight:600;padding:60px;background:transparent;")
        self.grid.addWidget(lbl, 0, 0, 1, 4)

    # ── Silme ────────────────────────────────────────────────────────────────
    def _delete(self, item):
        if item["type"] == "city":
            remove_favorite(item["db_id"])
        else:
            remove_json_favorite(item["type"], item["id"])
        self.load_favorites()

    # ── Navigasyon ───────────────────────────────────────────────────────────
    def _visit(self, item):
        if item["type"] == "city":
            self.main_window.show_city(item["id"])
        elif item["type"] in ("place", "food"):
            self.main_window.show_city(item.get("city_id", item["id"]))