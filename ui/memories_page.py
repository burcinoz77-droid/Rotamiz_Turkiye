from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame, QTextEdit, QComboBox, QMessageBox,
    QGraphicsDropShadowEffect, QSizePolicy, QFileDialog)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
import sys, os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import add_memory, get_memories, get_all_cities

# ── Export modülü ─────────────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from exporter import export_memories_excel, export_memories_pdf
    _EXPORT_OK = True
except ImportError:
    _EXPORT_OK = False

CITY_COLORS = {
    "istanbul":  ("#880e4f","#e91e8c"), "trabzon":  ("#1b5e20","#43a047"),
    "ankara":    ("#e65100","#ff7043"), "izmir":    ("#006064","#00acc1"),
    "mardin":    ("#4a148c","#9c27b0"), "çanakkale":("#1565c0","#1976d2"),
    "antalya":   ("#bf360c","#f4511e"), "bursa":    ("#2e7d32","#66bb6a"),
    "konya":     ("#33691e","#8bc34a"), "gaziantep":("#4e342e","#8d6e63"),
    "default":   ("#4a148c","#7b1fa2"),
}
CITY_EMOJIS = {
    "istanbul":"🕌","trabzon":"🌊","ankara":"🏛️","izmir":"⚓",
    "mardin":"🏺","çanakkale":"⚔️","antalya":"🏖️","bursa":"🌿",
    "konya":"🌾","gaziantep":"🥘","default":"📍",
}

def cpal(n): return CITY_COLORS.get(n.lower(), CITY_COLORS["default"])
def cemj(n): return CITY_EMOJIS.get(n.lower(), CITY_EMOJIS["default"])

def sh(w, blur=18, dy=5, alpha=38):
    s = QGraphicsDropShadowEffect(w)
    s.setBlurRadius(blur); s.setOffset(0, dy)
    s.setColor(QColor(0,0,0,alpha)); w.setGraphicsEffect(s)


# ── Anı Kartı ─────────────────────────────────────────────────────────────────
class MemCard(QFrame):
    def __init__(self, memory, parent=None):
        super().__init__(parent)
        self.setObjectName("MC")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.setStyleSheet("QFrame#MC{background:white;border-radius:16px;border:none;}")
        sh(self)
        c1, c2 = cpal(memory[2])
        emoji  = cemj(memory[2])
        date   = str(memory[4])[:10] if memory[4] else ""

        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(10)

        top = QHBoxLayout()
        city_lbl = QLabel(f"{emoji}  {memory[2]}")
        city_lbl.setStyleSheet(f"font-size:17px;font-weight:800;color:{c1};background:transparent;")
        date_lbl = QLabel(f"🕐 {date}")
        date_lbl.setStyleSheet("font-size:12px;color:#aaa;background:transparent;")
        top.addWidget(city_lbl); top.addStretch(); top.addWidget(date_lbl)
        lay.addLayout(top)

        strip = QFrame()
        strip.setFixedHeight(3)
        strip.setStyleSheet(f"background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {c1},stop:1 {c2});border-radius:2px;border:none;")
        lay.addWidget(strip)

        txt = QLabel(memory[3])
        txt.setWordWrap(True)
        txt.setStyleSheet("font-size:15px;color:#333;background:transparent;line-height:1.7;")
        lay.addWidget(txt)


# ── Ana Sayfa ─────────────────────────────────────────────────────────────────
class MemoriesPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self._cities = get_all_cities()
        self._init_ui()

    def _init_ui(self):
        self.setStyleSheet("background:#f5f0ff;")
        root = QVBoxLayout(self)
        root.setContentsMargins(0,0,0,0)
        root.setSpacing(0)

        # ══ HEADER ════════════════════════════════════════════════════════════
        hdr = QWidget()
        hdr.setFixedHeight(90)
        hdr.setObjectName("HDR")
        hdr.setAttribute(Qt.WA_StyledBackground, True)
        hdr.setStyleSheet("""
            QWidget#HDR {
                background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #2d0057,stop:0.5 #4a148c,stop:1 #6a1b9a);
            }
        """)
        hl = QHBoxLayout(hdr)
        hl.setContentsMargins(32,0,32,0); hl.setSpacing(18)

        cam = QWidget(); cam.setFixedSize(64,64)
        cam.setStyleSheet("background:rgba(255,255,255,0.18);border-radius:32px;border:2px solid rgba(255,255,255,0.4);")
        sh(cam, blur=14, dy=0, alpha=50)
        cl = QVBoxLayout(cam); cl.setAlignment(Qt.AlignCenter)
        ci = QLabel("📸"); ci.setAlignment(Qt.AlignCenter)
        ci.setStyleSheet("font-size:30px;background:transparent;")
        cl.addWidget(ci); hl.addWidget(cam)

        tc = QVBoxLayout(); tc.setSpacing(2); tc.setAlignment(Qt.AlignVCenter)
        t1 = QLabel("Anılarım")
        t1.setStyleSheet("font-size:36px;font-weight:900;color:white;letter-spacing:2px;background:transparent;")
        t2 = QLabel("Şehirlerde yaşadığın unutulmaz anlar")
        t2.setStyleSheet("font-size:13px;color:rgba(255,255,255,0.72);background:transparent;font-style:italic;")
        tc.addWidget(t1); tc.addWidget(t2)
        hl.addLayout(tc); hl.addStretch()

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
        self.btn_xlsx.setFixedHeight(34)
        self.btn_xlsx.setCursor(Qt.PointingHandCursor)
        self.btn_xlsx.setStyleSheet(_export_btn_style)
        self.btn_xlsx.clicked.connect(self._export_xlsx)
        hl.addWidget(self.btn_xlsx)

        self.btn_pdf = QPushButton("📄 PDF")
        self.btn_pdf.setFixedHeight(34)
        self.btn_pdf.setCursor(Qt.PointingHandCursor)
        self.btn_pdf.setStyleSheet(_export_btn_style)
        self.btn_pdf.clicked.connect(self._export_pdf)
        hl.addWidget(self.btn_pdf)
        # ────────────────────────────────────────────────────────────────────

        self.count_lbl = QLabel("0 anı")
        self.count_lbl.setStyleSheet("background:rgba(255,255,255,0.2);color:white;border-radius:12px;font-size:14px;font-weight:700;padding:6px 18px;")
        hl.addWidget(self.count_lbl)
        root.addWidget(hdr)

        # ══ FORM ALANI ════════════════════════════════════════════════════════
        form_wrap = QWidget()
        form_wrap.setObjectName("FW")
        form_wrap.setAttribute(Qt.WA_StyledBackground, True)
        form_wrap.setStyleSheet("""
            QWidget#FW {
                background:qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #38006b,stop:1 #4a148c);
            }
        """)
        fw_lay = QVBoxLayout(form_wrap)
        fw_lay.setContentsMargins(32, 22, 32, 22)
        fw_lay.setSpacing(14)

        inp_style = """
            background:rgba(255,255,255,0.13);
            border:2px solid rgba(255,255,255,0.28);
            border-radius:14px;
            font-size:15px;color:white;font-weight:600;
        """

        def lbl(t):
            l = QLabel(t)
            l.setStyleSheet("font-size:13px;font-weight:700;color:rgba(255,255,255,0.75);background:transparent;")
            return l

        top_row = QHBoxLayout(); top_row.setSpacing(16)
        city_col = QVBoxLayout(); city_col.setSpacing(6)
        city_col.addWidget(lbl("📍  Şehir Seç"))
        self.city_combo = QComboBox()
        self.city_combo.setFixedHeight(48)
        self.city_combo.setStyleSheet(inp_style + """
            QComboBox{padding:0 14px;}
            QComboBox::drop-down{border:none;width:26px;}
            QComboBox QAbstractItemView{background:#4a148c;color:white;
                selection-background-color:#7b1fa2;border-radius:10px;font-size:14px;}
        """)
        for city in self._cities:
            self.city_combo.addItem(city[1], city[0])
        city_col.addWidget(self.city_combo)
        top_row.addLayout(city_col, 3)

        btn_col = QVBoxLayout(); btn_col.setSpacing(6)
        btn_col.addWidget(lbl(""))
        save_btn = QPushButton("📸  Anı Kaydet")
        save_btn.setFixedHeight(48)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setStyleSheet("""
            QPushButton {
                background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #e040fb,stop:1 #aa00ff);
                color:white;border-radius:14px;
                font-size:16px;font-weight:800;border:none;
            }
            QPushButton:hover{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #aa00ff,stop:1 #e040fb);}
        """)
        save_btn.clicked.connect(self._add)
        sh(save_btn, blur=12, dy=3, alpha=55)
        btn_col.addWidget(save_btn)
        top_row.addLayout(btn_col, 1)
        fw_lay.addLayout(top_row)

        mem_col = QVBoxLayout(); mem_col.setSpacing(6)
        mem_col.addWidget(lbl("✍️  Anını Yaz"))
        self.memory_input = QTextEdit()
        self.memory_input.setPlaceholderText("Bu şehirde yaşadığın unutulmaz anını buraya yaz… Ne gördün, ne hissettin, kiminle gittin?")
        self.memory_input.setFixedHeight(110)
        self.memory_input.setStyleSheet(inp_style + "padding:12px 16px;")
        mem_col.addWidget(self.memory_input)
        fw_lay.addLayout(mem_col)
        root.addWidget(form_wrap)

        # ══ SCROLL + KARTLAR ══════════════════════════════════════════════════
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setStyleSheet("""
            QScrollArea{background:#f5f0ff;border:none;}
            QScrollBar:vertical{background:#e1bee7;width:8px;border-radius:4px;}
            QScrollBar::handle:vertical{background:#ce93d8;border-radius:4px;min-height:30px;}
        """)
        self.cards_widget = QWidget()
        self.cards_widget.setStyleSheet("background:#f5f0ff;")
        self.cards_layout = QVBoxLayout(self.cards_widget)
        self.cards_layout.setContentsMargins(32,24,32,24)
        self.cards_layout.setSpacing(16)
        self.cards_layout.setAlignment(Qt.AlignTop)
        self.scroll.setWidget(self.cards_widget)
        root.addWidget(self.scroll, 1)

        self.load_memories()

    # ── Yardımcılar ───────────────────────────────────────────────────────────
    def _add(self):
        city_name = self.city_combo.currentText()
        city_id   = self.city_combo.currentData()
        text      = self.memory_input.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Uyarı", "Lütfen anınızı yazın!")
            return
        add_memory(city_id, city_name, text)
        self.memory_input.clear()
        self.load_memories()

    def load_memories(self):
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget(): item.widget().setParent(None)

        memories = list(reversed(get_memories()))
        self.count_lbl.setText(f"{len(memories)} anı")

        if not memories:
            empty = QLabel("Henüz anı eklenmedi.\n\nYukarıdan ilk anını ekle! 📸")
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet("color:#ce93d8;font-size:18px;font-weight:600;padding:60px;background:transparent;")
            self.cards_layout.addWidget(empty)
            return

        for memory in memories:
            self.cards_layout.addWidget(MemCard(memory))
        self.cards_layout.addStretch()

    # ── Export ────────────────────────────────────────────────────────────────
    def _export_xlsx(self):
        if not _EXPORT_OK:
            QMessageBox.warning(self, "Hata", "exporter.py bulunamadı.")
            return
        memories = list(get_memories())
        if not memories:
            QMessageBox.information(self, "Bilgi", "Dışa aktarılacak anı yok.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Excel olarak kaydet", "Anılarım.xlsx", "Excel (*.xlsx)"
        )
        if not path:
            return
        try:
            export_memories_excel(memories, path)
            QMessageBox.information(self, "Başarılı", f"Excel kaydedildi:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", str(e))

    def _export_pdf(self):
        if not _EXPORT_OK:
            QMessageBox.warning(self, "Hata", "exporter.py bulunamadı.")
            return
        memories = list(get_memories())
        if not memories:
            QMessageBox.information(self, "Bilgi", "Dışa aktarılacak anı yok.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "PDF olarak kaydet", "Anılarım.pdf", "PDF (*.pdf)"
        )
        if not path:
            return
        try:
            export_memories_pdf(memories, path)
            QMessageBox.information(self, "Başarılı", f"PDF kaydedildi:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", str(e))