from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QGridLayout, QFileDialog, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPixmap, QImage, QPainter, QPainterPath
import sys, os, shutil, sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database.db")
GALLERY_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "gallery")


def ensure_gallery_table():
    os.makedirs(GALLERY_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS gallery (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city_id INTEGER NOT NULL,
            file_path TEXT NOT NULL,
            caption TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def get_gallery_photos(city_id):
    ensure_gallery_table()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, file_path, caption FROM gallery WHERE city_id=? ORDER BY created_at DESC", (city_id,))
    rows = c.fetchall()
    conn.close()
    return rows


def add_gallery_photo(city_id, src_path, caption=""):
    ensure_gallery_table()
    os.makedirs(GALLERY_DIR, exist_ok=True)
    filename = f"city{city_id}_{os.path.basename(src_path)}"
    dest = os.path.join(GALLERY_DIR, filename)
    try:
        if os.path.normcase(os.path.normpath(os.path.abspath(src_path))) != \
           os.path.normcase(os.path.normpath(os.path.abspath(dest))):
            shutil.copy2(src_path, dest)
    except Exception:
        dest = src_path
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO gallery (city_id, file_path, caption) VALUES (?,?,?)", (city_id, dest, caption))
    conn.commit()
    conn.close()
    return dest


def add_gallery_photo_direct(city_id, fpath, caption=""):
    ensure_gallery_table()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO gallery (city_id, file_path, caption) VALUES (?,?,?)", (city_id, fpath, caption))
    conn.commit()
    conn.close()
    return fpath


def delete_gallery_photo(photo_id, file_path):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM gallery WHERE id=?", (photo_id,))
    conn.commit()
    conn.close()
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception:
        pass


def rounded_pixmap(pixmap, w, h, radius=16):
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


class PhotoThumbnail(QFrame):
    delete_requested = pyqtSignal(int, str)

    def __init__(self, photo_id, file_path, caption, parent=None):
        super().__init__(parent)
        self.photo_id = photo_id
        self.file_path = file_path
        self.setFixedSize(370, 370)  # 300,300 → 370,370
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setObjectName("PhotoThumb")
        self.setStyleSheet("""
            QFrame#PhotoThumb {
                background: white;
                border-radius: 20px;
                border: 2px solid #e8eaf6;
            }
            QFrame#PhotoThumb:hover {
                border: 2px solid #7c83fd;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 10)
        layout.setSpacing(8)

        # Fotoğraf
        self.img_lbl = QLabel()
        self.img_lbl.setAlignment(Qt.AlignCenter)
        self.img_lbl.setFixedSize(354, 300)  # 284,230 → 354,300
        self.img_lbl.setStyleSheet("border-radius: 14px; background: #f0f2ff;")
        pixmap = QPixmap(file_path)
        if not pixmap.isNull():
            self.img_lbl.setPixmap(rounded_pixmap(pixmap, 354, 300, radius=14))
            self.img_lbl.setStyleSheet("background: transparent;")
        else:
            self.img_lbl.setText("🖼️")
            self.img_lbl.setStyleSheet("font-size:56px; background:#f0f2ff; border-radius:14px;")
        layout.addWidget(self.img_lbl)

        # Alt satır
        bottom = QHBoxLayout()
        bottom.setContentsMargins(6, 0, 6, 0)

        cap_lbl = QLabel(caption if caption else "Fotoğraf")
        cap_lbl.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #3a3a5c;
            background: transparent;
        """)
        cap_lbl.setMaximumWidth(270)  # 210 → 270
        bottom.addWidget(cap_lbl, 1)

        del_btn = QPushButton("🗑")
        del_btn.setFixedSize(38, 38)  # 34,34 → 38,38
        del_btn.setStyleSheet("""
            QPushButton {
                background: #ffeaea;
                border: none;
                border-radius: 12px;
                font-size: 18px;
            }
            QPushButton:hover { background: #ffb3b3; }
        """)
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self.photo_id, self.file_path))
        bottom.addWidget(del_btn)
        layout.addLayout(bottom)


class GalleryPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.city_id = None
        self.city_name = ""
        self._build_ui()

    def _build_ui(self):
        self.setStyleSheet("background: #f7f8ff;")
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Header ──────────────────────────────────────────
        header = QWidget()
        header.setFixedHeight(84)  # 72 → 84
        header.setObjectName("GalleryHeader")
        header.setAttribute(Qt.WA_StyledBackground, True)
        header.setStyleSheet("""
            QWidget#GalleryHeader {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4f46e5, stop:1 #7c3aed
                );
            }
        """)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(24, 0, 24, 0)
        hl.setSpacing(14)

        back_btn = QPushButton("← Geri")
        back_btn.setFixedSize(140, 48)
        back_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.22);
                color: white;
                border-radius: 24px;
                font-size: 19px;
                font-weight: bold;
                border: 2px solid rgba(255,255,255,0.5);
            }
            QPushButton:hover { background: rgba(255,255,255,0.35); }
        """)
        back_btn.clicked.connect(lambda: self.main_window.show_city(self.city_id))
        hl.addWidget(back_btn)

        self.title_lbl = QLabel("📸  Galeri")
        self.title_lbl.setStyleSheet("""
            font-size: 38px;
            font-weight: bold;
            color: white;
            background: transparent;
        """)
        hl.addWidget(self.title_lbl, 1, Qt.AlignCenter)

        # Sağ dengeleyici
        spacer = QWidget()
        spacer.setFixedWidth(120)
        spacer.setStyleSheet("background: transparent;")
        hl.addWidget(spacer)

        root.addWidget(header)

        # ── Scroll + Grid ────────────────────────────────────
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("""
            QScrollArea { background: #f7f8ff; border: none; }
            QScrollBar:vertical {
                background: #e8eaf6; width: 8px; border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #9fa8da; border-radius: 4px;
            }
        """)

        self.grid_container = QWidget()
        self.grid_container.setStyleSheet("background: #f7f8ff;")
        self.grid_layout = QGridLayout(self.grid_container)
        self.grid_layout.setContentsMargins(32, 32, 32, 32)
        self.grid_layout.setSpacing(24)
        self.grid_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)

        self.scroll.setWidget(self.grid_container)
        root.addWidget(self.scroll, 1)

        # ── Boş durum ────────────────────────────────────────
        self.empty_lbl = QLabel("🖼️\n\nHenüz fotoğraf eklenmemiş\nAşağıdan fotoğraf ekleyebilirsin")
        self.empty_lbl.setAlignment(Qt.AlignCenter)
        self.empty_lbl.setStyleSheet("""
            font-size: 24px;
            color: #9fa8da;
            background: #f7f8ff;
            line-height: 1.8;
        """)
        self.empty_lbl.hide()
        root.addWidget(self.empty_lbl)

        # ── Alt buton çubuğu ─────────────────────────────────
        btn_bar = QWidget()
        btn_bar.setObjectName("BtnBar")
        btn_bar.setAttribute(Qt.WA_StyledBackground, True)
        btn_bar.setFixedHeight(100)  # 90 → 100
        btn_bar.setStyleSheet("""
            QWidget#BtnBar {
                background: white;
                border-top: 2px solid #e8eaf6;
            }
        """)
        bl = QHBoxLayout(btn_bar)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(28)

        add_file_btn = QPushButton("📁   Ekle")
        add_file_btn.setFixedSize(260, 66)  # 220,58 → 260,66
        add_file_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #4f46e5, stop:1 #6366f1);
                color: white;
                border: none;
                border-radius: 33px;
                font-size: 22px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #4338ca, stop:1 #4f46e5);
            }
        """)
        add_file_btn.clicked.connect(self._add_from_file)

        add_cam_btn = QPushButton("📷   Kamera")
        add_cam_btn.setFixedSize(260, 66)  # 220,58 → 260,66
        add_cam_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #7c3aed, stop:1 #a855f7);
                color: white;
                border: none;
                border-radius: 33px;
                font-size: 22px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #6d28d9, stop:1 #7c3aed);
            }
        """)
        add_cam_btn.clicked.connect(self._add_from_camera)

        bl.addStretch()
        bl.addWidget(add_file_btn)
        bl.addWidget(add_cam_btn)
        bl.addStretch()

        root.addWidget(btn_bar)

    def load_gallery(self, city_id, city_name=""):
        self.city_id = city_id
        self.city_name = city_name
        self.title_lbl.setText(f"📸  {city_name} — Galeri")
        self._refresh()

    def _refresh(self):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        photos = get_gallery_photos(self.city_id)
        if not photos:
            self.scroll.hide()
            self.empty_lbl.show()
            return

        self.empty_lbl.hide()
        self.scroll.show()
        cols = max(1, (self.width() - 64) // 394)  # 324 → 394 (370 kart + 24 boşluk)
        for i, (pid, fpath, caption) in enumerate(photos):
            thumb = PhotoThumbnail(pid, fpath, caption)
            thumb.delete_requested.connect(self._delete_photo)
            self.grid_layout.addWidget(thumb, i // cols, i % cols)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.city_id:
            self._refresh()

    def _add_from_file(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Fotoğraf Seç", "",
            "Görseller (*.png *.jpg *.jpeg *.bmp *.webp)"
        )
        for f in files:
            add_gallery_photo(self.city_id, f)
        if files:
            self._refresh()

    def _add_from_camera(self):
        try:
            import cv2
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                QMessageBox.warning(self, "Kamera", "Kamera bulunamadı veya erişilemiyor.")
                return

            from PyQt5.QtWidgets import QDialog
            from PyQt5.QtCore import QTimer
            import time

            dlg = QDialog(self)
            dlg.setWindowTitle("Fotoğraf Çek")
            dlg.setStyleSheet("background: #1a1a2e;")
            dlg.resize(720, 560)

            vl = QVBoxLayout(dlg)
            vl.setContentsMargins(16, 16, 16, 16)
            vl.setSpacing(12)

            preview = QLabel("Kamera başlatılıyor...")
            preview.setAlignment(Qt.AlignCenter)
            preview.setFixedHeight(450)
            preview.setStyleSheet("background: #000; border-radius: 14px;")
            vl.addWidget(preview)

            hl2 = QHBoxLayout()
            capture_btn = QPushButton("📸  Çek")
            capture_btn.setStyleSheet("""
                QPushButton { background: #4f46e5; color: white; border: none;
                    border-radius: 24px; font-size: 20px; font-weight: bold; padding: 12px 40px; }
                QPushButton:hover { background: #4338ca; }
            """)
            cancel_btn = QPushButton("İptal")
            cancel_btn.setStyleSheet("""
                QPushButton { background: rgba(255,255,255,0.1); color: white; border: none;
                    border-radius: 24px; font-size: 18px; padding: 12px 28px; }
                QPushButton:hover { background: rgba(255,255,255,0.2); }
            """)
            hl2.addStretch()
            hl2.addWidget(capture_btn)
            hl2.addWidget(cancel_btn)
            hl2.addStretch()
            vl.addLayout(hl2)

            captured = [None]
            timer = QTimer()

            def update_frame():
                ret, frame = cap.read()
                if ret:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    h2, w2, ch = frame_rgb.shape
                    img = QImage(frame_rgb.data, w2, h2, ch * w2, QImage.Format_RGB888)
                    preview.setPixmap(
                        QPixmap.fromImage(img).scaled(preview.width(), preview.height(),
                        Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    )

            timer.timeout.connect(update_frame)
            timer.start(33)

            def do_capture():
                ret, frame = cap.read()
                if ret:
                    os.makedirs(GALLERY_DIR, exist_ok=True)
                    fname = os.path.join(GALLERY_DIR, f"cam_{self.city_id}_{int(time.time())}.jpg")
                    success, buf = cv2.imencode(".jpg", frame)
                    if success:
                        with open(fname, "wb") as fout:
                            fout.write(buf.tobytes())
                        captured[0] = fname
                timer.stop()
                cap.release()
                dlg.accept()

            def do_cancel():
                timer.stop()
                cap.release()
                dlg.reject()

            capture_btn.clicked.connect(do_capture)
            cancel_btn.clicked.connect(do_cancel)
            dlg.exec_()

            if captured[0] and os.path.exists(captured[0]):
                add_gallery_photo_direct(self.city_id, captured[0])
                self._refresh()

        except ImportError:
            QMessageBox.information(
                self, "opencv-python gerekli",
                "Kamera özelliği için terminalde şunu çalıştırın:\n\npip install opencv-python"
            )

    def _delete_photo(self, photo_id, file_path):
        reply = QMessageBox.question(
            self, "Fotoğrafı Sil",
            "Bu fotoğrafı silmek istediğinizden emin misiniz?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            delete_gallery_photo(photo_id, file_path)
            self._refresh()