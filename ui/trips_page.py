from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame, QLineEdit, QTextEdit, QComboBox,
    QGraphicsDropShadowEffect, QSizePolicy, QMessageBox, QFileDialog)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QPixmap, QColor, QPainter, QPainterPath, QLinearGradient, QBrush, QFont
import sys, os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import add_trip, get_trips, get_all_cities, get_city_by_id

# ── Export modülü ─────────────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from exporter import export_trips_excel, export_trips_pdf
    _EXPORT_OK = True
except ImportError:
    _EXPORT_OK = False

PALETTES = {
    "trabzon":   ("#1b5e20","#43a047","#e8f5e9","🌊"),
    "istanbul":  ("#880e4f","#e91e8c","#fce4ec","🕌"),
    "ankara":    ("#e65100","#ff7043","#fbe9e7","🏛️"),
    "izmir":     ("#006064","#00acc1","#e0f7fa","⚓"),
    "mardin":    ("#4a148c","#9c27b0","#f3e5f5","🏺"),
    "çanakkale": ("#1565c0","#1976d2","#e3f2fd","⚔️"),
    "antalya":   ("#bf360c","#f4511e","#fbe9e7","🏖️"),
    "bursa":     ("#2e7d32","#66bb6a","#e8f5e9","🌿"),
    "konya":     ("#33691e","#8bc34a","#f1f8e9","🌾"),
    "gaziantep": ("#4e342e","#8d6e63","#efebe9","🥘"),
    "default":   ("#1a237e","#3949ab","#e8eaf6","📍"),
}

def pal(name): return PALETTES.get(name.lower(), PALETTES["default"])

def sh(w, blur=20, dy=6, alpha=40):
    s = QGraphicsDropShadowEffect(w)
    s.setBlurRadius(blur); s.setOffset(0, dy)
    s.setColor(QColor(0,0,0,alpha)); w.setGraphicsEffect(s)

def rounded_pix(pixmap, w, h, r=16):
    sc = pixmap.scaled(w, h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    if sc.width()>w: sc=sc.copy((sc.width()-w)//2,0,w,h)
    elif sc.height()>h: sc=sc.copy(0,(sc.height()-h)//2,w,h)
    out=QPixmap(w,h); out.fill(Qt.transparent)
    p=QPainter(out); p.setRenderHint(QPainter.Antialiasing)
    path=QPainterPath(); path.addRoundedRect(0,0,w,h,r,r)
    p.setClipPath(path); p.drawPixmap(0,0,sc); p.end()
    return out

def grad_pix(w, h, name, r=16):
    c1,c2,_,emoji = pal(name)
    pix=QPixmap(w,h); pix.fill(Qt.transparent)
    p=QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
    path=QPainterPath(); path.addRoundedRect(0,0,w,h,r,r)
    g=QLinearGradient(0,0,w,h)
    g.setColorAt(0,QColor(c1)); g.setColorAt(1,QColor(c2))
    p.fillPath(path,QBrush(g))
    p.setFont(QFont("Segoe UI Emoji", int(h*0.30)))
    p.setPen(QColor(255,255,255,180))
    p.drawText(pix.rect(),Qt.AlignCenter,emoji)
    p.end()
    return pix


# ── Gezi Kartı ────────────────────────────────────────────────────────────────
class TripCard(QFrame):
    CARD_W  = 300
    HEIGHTS = [230, 280, 250, 210, 265, 240, 280, 210, 255, 270]

    def __init__(self, trip, idx, main_window, parent=None):
        super().__init__(parent)
        self.trip        = trip
        self.main_window = main_window
        self.card_h      = self.HEIGHTS[idx % len(self.HEIGHTS)]
        self.IMG_H       = self.card_h - 115
        self.setFixedSize(self.CARD_W, self.card_h)
        self.setObjectName("TC")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("QFrame#TC{background:white;border-radius:20px;border:none;}")
        sh(self, blur=22, dy=7, alpha=45)
        self._build()

    def _build(self):
        c1, c2, bg, emoji = pal(self.trip[2])
        root = QVBoxLayout(self)
        root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        img_w = QWidget(); img_w.setFixedSize(self.CARD_W, self.IMG_H)
        img_w.setStyleSheet("background:transparent;")
        img_lbl = QLabel(img_w); img_lbl.setFixedSize(self.CARD_W, self.IMG_H)

        city_data = get_city_by_id(self.trip[1])
        img_path  = city_data[3] if city_data and len(city_data) > 3 else ""
        base_dir  = os.path.abspath(".")
        loaded = False
        if img_path:
            full = os.path.join(base_dir, img_path)
            if os.path.exists(full):
                px = QPixmap(full)
                if not px.isNull():
                    img_lbl.setPixmap(rounded_pix(px, self.CARD_W, self.IMG_H, r=20))
                    loaded = True
        if not loaded:
            img_lbl.setPixmap(grad_pix(self.CARD_W, self.IMG_H, self.trip[2], r=20))

        db = QLabel(f"📅 {self.trip[3]}", img_w)
        db.setStyleSheet("background:rgba(0,0,0,0.55);color:white;border-radius:9px;font-size:11px;font-weight:700;padding:3px 10px;")
        db.adjustSize(); db.move(10,10); db.raise_()
        root.addWidget(img_w)

        info = QWidget()
        info.setStyleSheet("background:white;border-bottom-left-radius:20px;border-bottom-right-radius:20px;")
        il = QVBoxLayout(info); il.setContentsMargins(14,10,14,12); il.setSpacing(4)

        name_row = QHBoxLayout(); name_row.setSpacing(6)
        el = QLabel(emoji); el.setStyleSheet("font-size:18px;background:transparent;")
        nl = QLabel(self.trip[2]); nl.setStyleSheet(f"font-size:17px;font-weight:800;color:{c1};background:transparent;")
        name_row.addWidget(el); name_row.addWidget(nl); name_row.addStretch()
        il.addLayout(name_row)

        strip = QFrame(); strip.setFixedHeight(3)
        strip.setStyleSheet(f"background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {c1},stop:1 {c2});border-radius:2px;border:none;")
        il.addWidget(strip)

        notes = (self.trip[4] or "").strip()
        if notes:
            chars = 55 if self.card_h < 250 else 75
            nl2 = QLabel(notes[:chars] + ("…" if len(notes)>chars else ""))
            nl2.setWordWrap(True)
            nl2.setStyleSheet("font-size:12px;color:#666;background:transparent;margin-top:2px;")
            il.addWidget(nl2)
        else:
            no = QLabel("Not eklenmedi")
            no.setStyleSheet("font-size:11px;color:#bbb;font-style:italic;background:transparent;")
            il.addWidget(no)

        btn = QPushButton(f"  {self.trip[2]}'a Git  →")
        btn.setFixedHeight(32); btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {c1},stop:1 {c2});
                color:white;border-radius:10px;font-size:12px;font-weight:700;border:none;}}
            QPushButton:hover{{background:{c2};}}""")
        city_id = self.trip[1]
        btn.clicked.connect(lambda: self.main_window.show_city(city_id))
        il.addWidget(btn)
        root.addWidget(info)


# ── Ana Sayfa ─────────────────────────────────────────────────────────────────
class TripsPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self._cities     = get_all_cities()
        self._init_ui()

    def _init_ui(self):
        self.setStyleSheet("background:#f0f2f8;")
        root = QVBoxLayout(self)
        root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # ── Header ──────────────────────────────────────────────────────────
        hdr = QWidget(); hdr.setFixedHeight(72)
        hdr.setObjectName("HDR"); hdr.setAttribute(Qt.WA_StyledBackground, True)
        hdr.setStyleSheet("""
            QWidget#HDR {background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #0d1757,stop:0.5 #1a237e,stop:1 #283593);}""")
        hl = QHBoxLayout(hdr); hl.setContentsMargins(28,0,28,0); hl.setSpacing(14)
        ht = QLabel("🧭  Gezilerim")
        ht.setStyleSheet("font-size:36px;font-weight:900;color:white;letter-spacing:2px;background:transparent;")
        hl.addWidget(ht); hl.addStretch()

        # ── Export butonları ─────────────────────────────────────────────────
        _export_btn_style = """
            QPushButton {
                background:rgba(255,255,255,0.18);color:white;
                border-radius:10px;font-size:13px;font-weight:700;
                padding:0 14px;border:1px solid rgba(255,255,255,0.35);
            }
            QPushButton:hover{background:rgba(255,255,255,0.32);}
        """
        self.btn_xlsx = QPushButton("📥 Excel")
        self.btn_xlsx.setFixedHeight(34); self.btn_xlsx.setCursor(Qt.PointingHandCursor)
        self.btn_xlsx.setStyleSheet(_export_btn_style)
        self.btn_xlsx.clicked.connect(self._export_xlsx)
        hl.addWidget(self.btn_xlsx)

        self.btn_pdf = QPushButton("📄 PDF")
        self.btn_pdf.setFixedHeight(34); self.btn_pdf.setCursor(Qt.PointingHandCursor)
        self.btn_pdf.setStyleSheet(_export_btn_style)
        self.btn_pdf.clicked.connect(self._export_pdf)
        hl.addWidget(self.btn_pdf)
        # ────────────────────────────────────────────────────────────────────

        self.stat_trip_lbl = self._chip("✈️  0 Gezi")
        self.stat_city_lbl = self._chip("🗺️  0 Şehir")
        hl.addWidget(self.stat_trip_lbl); hl.addWidget(self.stat_city_lbl)
        root.addWidget(hdr)

        # ── Form bandı ───────────────────────────────────────────────────────
        form_bar = QWidget(); form_bar.setObjectName("FB")
        form_bar.setAttribute(Qt.WA_StyledBackground, True)
        form_bar.setStyleSheet("""
            QWidget#FB {background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #1a237e,stop:1 #283593);}""")
        inp_style = """
            background:rgba(255,255,255,0.14);border:2px solid rgba(255,255,255,0.28);
            border-radius:12px;font-size:14px;color:white;font-weight:600;
        """
        fb_lay = QHBoxLayout(form_bar)
        fb_lay.setContentsMargins(24,14,24,14); fb_lay.setSpacing(14)

        def lbl(text):
            l = QLabel(text)
            l.setStyleSheet("font-size:12px;font-weight:700;color:rgba(255,255,255,0.75);background:transparent;")
            return l

        city_col = QVBoxLayout(); city_col.setSpacing(5)
        city_col.addWidget(lbl("📍  Şehir"))
        self.city_combo = QComboBox(); self.city_combo.setFixedHeight(40)
        self.city_combo.setStyleSheet(inp_style + """
            QComboBox::drop-down{border:none;width:24px;}
            QComboBox QAbstractItemView{background:#1a237e;color:white;
                selection-background-color:#3949ab;border-radius:8px;font-size:13px;}""")
        for city in self._cities:
            self.city_combo.addItem(city[1], city[0])
        city_col.addWidget(self.city_combo); fb_lay.addLayout(city_col, 2)

        date_col = QVBoxLayout(); date_col.setSpacing(5)
        date_col.addWidget(lbl("📅  Tarih"))
        self.date_input = QLineEdit()
        self.date_input.setPlaceholderText(QDate.currentDate().toString("yyyy-MM-dd"))
        self.date_input.setFixedHeight(40)
        self.date_input.setStyleSheet(inp_style + "padding:0 12px;")
        date_col.addWidget(self.date_input); fb_lay.addLayout(date_col, 2)

        note_col = QVBoxLayout(); note_col.setSpacing(5)
        note_col.addWidget(lbl("📝  Notlar"))
        self.note_input = QTextEdit()
        self.note_input.setPlaceholderText("Bu gezi hakkında notlarını yaz…")
        self.note_input.setFixedHeight(64)
        self.note_input.setStyleSheet(inp_style + "padding:8px 12px;")
        note_col.addWidget(self.note_input); fb_lay.addLayout(note_col, 4)

        btn_col = QVBoxLayout(); btn_col.setSpacing(5)
        btn_col.addWidget(lbl(""))
        add_btn = QPushButton("✈️  Ekle"); add_btn.setFixedSize(110, 40)
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.setStyleSheet("""
            QPushButton {background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #ff6f00,stop:1 #ffa000);
                color:white;border-radius:12px;font-size:15px;font-weight:800;border:none;}
            QPushButton:hover{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #ffa000,stop:1 #ff6f00);}""")
        add_btn.clicked.connect(self._add_trip)
        sh(add_btn, blur=12, dy=3, alpha=50)
        btn_col.addWidget(add_btn); fb_lay.addLayout(btn_col)
        root.addWidget(form_bar)

        # ── Scroll + masonry ─────────────────────────────────────────────────
        self.scroll = QScrollArea(); self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setStyleSheet("""
            QScrollArea{background:#f0f2f8;border:none;}
            QScrollBar:vertical{background:#e0e4f0;width:8px;border-radius:4px;}
            QScrollBar::handle:vertical{background:#9fa8da;border-radius:4px;min-height:30px;}""")
        self.canvas = QWidget(); self.canvas.setStyleSheet("background:#f0f2f8;")
        self.masonry = QHBoxLayout(self.canvas)
        self.masonry.setContentsMargins(28,24,28,28); self.masonry.setSpacing(20)
        self.masonry.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.scroll.setWidget(self.canvas)
        root.addWidget(self.scroll, 1)

        self.load_trips()

    def _chip(self, text):
        w = QLabel(text)
        w.setStyleSheet("background:rgba(255,255,255,0.18);color:white;border-radius:12px;font-size:14px;font-weight:700;padding:6px 16px;")
        return w

    def _add_trip(self):
        city_name = self.city_combo.currentText()
        city_id   = self.city_combo.currentData()
        date      = self.date_input.text().strip()
        notes     = self.note_input.toPlainText().strip()
        if not date:
            QMessageBox.warning(self, "Uyarı", "Lütfen tarih girin!")
            return
        add_trip(city_id, city_name, date, notes)
        self.date_input.clear(); self.note_input.clear()
        self.load_trips()

    def load_trips(self):
        while self.masonry.count():
            item = self.masonry.takeAt(0)
            if item.widget(): item.widget().setParent(None)

        trips = list(reversed(get_trips()))
        unique = len(set(t[2] for t in trips))
        self.stat_trip_lbl.setText(f"✈️  {len(trips)} Gezi")
        self.stat_city_lbl.setText(f"🗺️  {unique} Şehir")

        if not trips:
            empty = QLabel("Henüz gezi eklenmedi.\n\nYukarıdan ilk gezini ekle! ✈️")
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet("color:#9fa8da;font-size:18px;font-weight:600;padding:80px;background:transparent;")
            self.masonry.addWidget(empty)
            return

        COLS = 3
        cols = []
        for _ in range(COLS):
            col_w = QWidget(); col_w.setStyleSheet("background:transparent;")
            col_lay = QVBoxLayout(col_w)
            col_lay.setContentsMargins(0,0,0,0); col_lay.setSpacing(20)
            col_lay.setAlignment(Qt.AlignTop)
            cols.append((col_w, col_lay))
            self.masonry.addWidget(col_w, 1)

        col_heights = [0] * COLS
        for idx, trip in enumerate(trips):
            h = TripCard.HEIGHTS[idx % len(TripCard.HEIGHTS)]
            target = col_heights.index(min(col_heights))
            card = TripCard(trip, idx, self.main_window)
            cols[target][1].addWidget(card)
            col_heights[target] += h + 20

        for _, col_lay in cols:
            col_lay.addStretch()

    # ── Export ────────────────────────────────────────────────────────────────
    def _export_xlsx(self):
        if not _EXPORT_OK:
            QMessageBox.warning(self, "Hata", "exporter.py bulunamadı.")
            return
        trips = list(get_trips())
        if not trips:
            QMessageBox.information(self, "Bilgi", "Dışa aktarılacak gezi yok.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Excel olarak kaydet", "Gezilerim.xlsx", "Excel (*.xlsx)"
        )
        if not path:
            return
        try:
            export_trips_excel(trips, path)
            QMessageBox.information(self, "Başarılı", f"Excel kaydedildi:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", str(e))

    def _export_pdf(self):
        if not _EXPORT_OK:
            QMessageBox.warning(self, "Hata", "exporter.py bulunamadı.")
            return
        trips = list(get_trips())
        if not trips:
            QMessageBox.information(self, "Bilgi", "Dışa aktarılacak gezi yok.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "PDF olarak kaydet", "Gezilerim.pdf", "PDF (*.pdf)"
        )
        if not path:
            return
        try:
            export_trips_pdf(trips, path)
            QMessageBox.information(self, "Başarılı", f"PDF kaydedildi:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", str(e))