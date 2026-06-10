from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QGraphicsDropShadowEffect,
    QGraphicsOpacityEffect, QSizePolicy)
from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve, QRect, QTimer, pyqtProperty
from PyQt5.QtGui import (QColor, QPainter, QLinearGradient, QBrush,
                          QFont, QPainterPath, QRadialGradient)
import sys, os, math

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import check_user, register_user


# ── Animasyonlu arka plan ─────────────────────────────────────────────────────
class AnimatedBG(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._t = 0.0
        self.setAttribute(Qt.WA_StyledBackground, True)
        timer = QTimer(self)
        timer.timeout.connect(self._tick)
        timer.start(30)

    def _tick(self):
        self._t += 0.012
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        # Ana gradient arka plan
        g = QLinearGradient(0, 0, w, h)
        g.setColorAt(0.0, QColor("#0d0b2e"))
        g.setColorAt(0.5, QColor("#1a0a4a"))
        g.setColorAt(1.0, QColor("#0d1757"))
        p.fillRect(0, 0, w, h, QBrush(g))

        # Yüzen daireler
        circles = [
            (0.15, 0.20, 220, "#7c3aed", 0.12),
            (0.80, 0.15, 180, "#3b82f6", 0.09),
            (0.70, 0.75, 260, "#4f46e5", 0.10),
            (0.10, 0.80, 150, "#7c3aed", 0.08),
            (0.50, 0.50, 300, "#1e40af", 0.07),
        ]
        for (bx, by, r, color, alpha) in circles:
            cx = w * bx + math.sin(self._t * 0.7 + bx * 10) * 28
            cy = h * by + math.cos(self._t * 0.5 + by * 10) * 22
            rg = QRadialGradient(cx, cy, r)
            c = QColor(color)
            c.setAlphaF(alpha)
            rg.setColorAt(0, c)
            rg.setColorAt(1, QColor(0, 0, 0, 0))
            p.setBrush(QBrush(rg))
            p.setPen(Qt.NoPen)
            p.drawEllipse(int(cx - r), int(cy - r), r * 2, r * 2)

        # Işık çizgileri (yatay, hafif)
        p.setPen(Qt.NoPen)
        for i in range(6):
            y = (h * i / 6 + self._t * 18) % h
            line_g = QLinearGradient(0, y, w, y)
            line_g.setColorAt(0,   QColor(255, 255, 255, 0))
            line_g.setColorAt(0.5, QColor(255, 255, 255, 6))
            line_g.setColorAt(1,   QColor(255, 255, 255, 0))
            p.fillRect(0, int(y), w, 1, QBrush(line_g))

        p.end()


# ── Cam efektli kart ──────────────────────────────────────────────────────────
class GlassCard(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFixedWidth(440)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        # Cam arka plan
        path = QPainterPath()
        path.addRoundedRect(0, 0, w, h, 24, 24)

        p.setClipPath(path)
        bg = QColor(255, 255, 255, 18)
        p.fillPath(path, QBrush(bg))

        # Üst parlama
        glow = QLinearGradient(0, 0, 0, h * 0.4)
        glow.setColorAt(0, QColor(255, 255, 255, 30))
        glow.setColorAt(1, QColor(255, 255, 255, 0))
        p.fillPath(path, QBrush(glow))

        # Çerçeve
        p.setClipping(False)
        border_g = QLinearGradient(0, 0, w, h)
        border_g.setColorAt(0, QColor(255, 255, 255, 60))
        border_g.setColorAt(1, QColor(255, 255, 255, 15))
        pen_color = QColor(255, 255, 255, 40)
        from PyQt5.QtGui import QPen
        p.setPen(QPen(QBrush(border_g), 1.5))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(1, 1, w - 2, h - 2, 23, 23)
        p.end()


# ── Özel input alanı ─────────────────────────────────────────────────────────
def _input_style():
    return """
        QLineEdit {
            background: rgba(255,255,255,0.10);
            border: 1.5px solid rgba(255,255,255,0.25);
            border-radius: 12px;
            padding: 0 16px;
            font-size: 14px;
            color: white;
            font-weight: 500;
        }
        QLineEdit:focus {
            background: rgba(255,255,255,0.16);
            border: 1.5px solid rgba(139,92,246,0.9);
        }
        QLineEdit::placeholder {
            color: rgba(255,255,255,0.35);
        }
    """


# ── Ana Login Sayfası ─────────────────────────────────────────────────────────
class LoginPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self._mode = "login"   # "login" | "register"
        self.init_ui()

    def init_ui(self):
        # Animasyonlu arka plan
        self.bg = AnimatedBG(self)
        self.bg.setGeometry(0, 0, 9999, 9999)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setAlignment(Qt.AlignCenter)

        # ── Üst başlık ───────────────────────────────────────────────────────
        title_wrap = QVBoxLayout()
        title_wrap.setSpacing(6)
        title_wrap.setAlignment(Qt.AlignCenter)

        logo = QLabel("🗺️")
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet("font-size:56px;background:transparent;")

        app_name = QLabel("Rotamız Türkiye")
        app_name.setAlignment(Qt.AlignCenter)
        app_name.setStyleSheet("""
            font-size: 38px;
            font-weight: 900;
            color: white;
            letter-spacing: 3px;
            background: transparent;
            font-family: Georgia, serif;
        """)

        tagline = QLabel("Türkiye'yi keşfetmeye hazır mısın?")
        tagline.setAlignment(Qt.AlignCenter)
        tagline.setStyleSheet("""
            font-size: 15px;
            color: rgba(200,185,255,0.85);
            background: transparent;
            font-style: italic;
            letter-spacing: 1px;
        """)

        title_wrap.addWidget(logo)
        title_wrap.addWidget(app_name)
        title_wrap.addWidget(tagline)

        outer.addStretch(2)
        outer.addLayout(title_wrap)
        outer.addSpacing(36)

        # ── Cam kart ─────────────────────────────────────────────────────────
        self.card = GlassCard()
        sh = QGraphicsDropShadowEffect(self.card)
        sh.setBlurRadius(60); sh.setOffset(0, 20)
        sh.setColor(QColor(0, 0, 0, 120))
        self.card.setGraphicsEffect(sh)

        card_lay = QVBoxLayout(self.card)
        card_lay.setContentsMargins(40, 36, 40, 40)
        card_lay.setSpacing(0)

        # Kart başlığı
        self.card_title = QLabel("Hoş Geldin 👋")
        self.card_title.setAlignment(Qt.AlignCenter)
        self.card_title.setStyleSheet("""
            font-size: 24px; font-weight: 800;
            color: white; background: transparent;
            margin-bottom: 4px;
        """)
        card_lay.addWidget(self.card_title)

        self.card_sub = QLabel("Devam etmek için giriş yap")
        self.card_sub.setAlignment(Qt.AlignCenter)
        self.card_sub.setStyleSheet("""
            font-size: 13px; color: rgba(200,185,255,0.75);
            background: transparent; margin-bottom: 28px;
        """)
        card_lay.addWidget(self.card_sub)

        # ── Kullanıcı adı ────────────────────────────────────────────────────
        u_lbl = QLabel("👤  Kullanıcı Adı")
        u_lbl.setStyleSheet("font-size:12px;font-weight:700;color:rgba(200,185,255,0.8);background:transparent;margin-bottom:5px;")
        card_lay.addWidget(u_lbl)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Kullanıcı adını gir")
        self.username_input.setFixedHeight(48)
        self.username_input.setStyleSheet(_input_style())
        card_lay.addWidget(self.username_input)
        card_lay.addSpacing(16)

        # ── Şifre ────────────────────────────────────────────────────────────
        p_lbl = QLabel("🔒  Şifre")
        p_lbl.setStyleSheet("font-size:12px;font-weight:700;color:rgba(200,185,255,0.8);background:transparent;margin-bottom:5px;")
        card_lay.addWidget(p_lbl)

        pw_row = QHBoxLayout(); pw_row.setSpacing(0)
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Şifreni gir")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(48)
        self.password_input.setStyleSheet(_input_style())
        self.password_input.returnPressed.connect(self._on_main_action)
        pw_row.addWidget(self.password_input)
        card_lay.addLayout(pw_row)
        card_lay.addSpacing(28)

        # ── Ana buton (Giriş / Kayıt) ────────────────────────────────────────
        self.main_btn = QPushButton("Giriş Yap  →")
        self.main_btn.setFixedHeight(52)
        self.main_btn.setCursor(Qt.PointingHandCursor)
        self.main_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #7c3aed, stop:1 #4f46e5);
                color: white; border-radius: 14px;
                font-size: 16px; font-weight: 800;
                border: none; letter-spacing: 1px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #8b5cf6, stop:1 #6366f1);
            }
            QPushButton:pressed { background: #4f46e5; }
        """)
        self.main_btn.clicked.connect(self._on_main_action)
        btn_sh = QGraphicsDropShadowEffect(self.main_btn)
        btn_sh.setBlurRadius(24); btn_sh.setOffset(0, 8)
        btn_sh.setColor(QColor(124, 58, 237, 130))
        self.main_btn.setGraphicsEffect(btn_sh)
        card_lay.addWidget(self.main_btn)
        card_lay.addSpacing(14)

        # ── Ayırıcı ──────────────────────────────────────────────────────────
        div_row = QHBoxLayout()
        def _line():
            l = QWidget(); l.setFixedHeight(1)
            l.setStyleSheet("background:rgba(255,255,255,0.15);")
            l.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            return l
        div_lbl = QLabel("veya")
        div_lbl.setStyleSheet("font-size:12px;color:rgba(255,255,255,0.35);background:transparent;padding:0 10px;")
        div_row.addWidget(_line()); div_row.addWidget(div_lbl); div_row.addWidget(_line())
        card_lay.addLayout(div_row)
        card_lay.addSpacing(14)

        # ── İkincil buton ────────────────────────────────────────────────────
        self.sec_btn = QPushButton("Hesap Oluştur")
        self.sec_btn.setFixedHeight(48)
        self.sec_btn.setCursor(Qt.PointingHandCursor)
        self.sec_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.08);
                color: rgba(200,185,255,0.9);
                border: 1.5px solid rgba(139,92,246,0.55);
                border-radius: 14px;
                font-size: 15px; font-weight: 700;
            }
            QPushButton:hover {
                background: rgba(139,92,246,0.18);
                border-color: rgba(139,92,246,0.9);
                color: white;
            }
        """)
        self.sec_btn.clicked.connect(self._toggle_mode)
        card_lay.addWidget(self.sec_btn)

        outer.addWidget(self.card, alignment=Qt.AlignCenter)
        outer.addStretch(3)

        # ── Giriş animasyonu ─────────────────────────────────────────────────
        op = QGraphicsOpacityEffect(self.card)
        self.card.setGraphicsEffect(op)
        self._fade = QPropertyAnimation(op, b"opacity")
        self._fade.setDuration(600)
        self._fade.setStartValue(0.0)
        self._fade.setEndValue(1.0)
        self._fade.setEasingCurve(QEasingCurve.OutCubic)
        QTimer.singleShot(80, self._fade.start)

    def resizeEvent(self, event):
        self.bg.setGeometry(0, 0, self.width(), self.height())
        super().resizeEvent(event)

    # ── Mod geçişi ────────────────────────────────────────────────────────────
    def _toggle_mode(self):
        if self._mode == "login":
            self._mode = "register"
            self.card_title.setText("Hesap Oluştur ✨")
            self.card_sub.setText("Bilgilerini girerek kayıt ol")
            self.main_btn.setText("Kayıt Ol  →")
            self.sec_btn.setText("Zaten hesabım var  →")
        else:
            self._mode = "login"
            self.card_title.setText("Hoş Geldin 👋")
            self.card_sub.setText("Devam etmek için giriş yap")
            self.main_btn.setText("Giriş Yap  →")
            self.sec_btn.setText("Hesap Oluştur")
        self.username_input.clear()
        self.password_input.clear()

    # ── Aksiyonlar ────────────────────────────────────────────────────────────
    def _on_main_action(self):
        if self._mode == "login":
            self.login()
        else:
            self.register()

    def _msg(self, icon, title, text):
        mb = QMessageBox(self)
        mb.setIcon(icon)
        mb.setWindowTitle(title)
        mb.setText(text)
        mb.setStyleSheet("""
            QMessageBox { background:#1a0a4a; color:white; }
            QLabel { color:white; font-size:14px; }
            QPushButton { background:#7c3aed; color:white; border-radius:8px;
                          padding:6px 20px; font-weight:700; border:none; }
            QPushButton:hover { background:#8b5cf6; }
        """)
        mb.exec_()

    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        if not username or not password:
            self._msg(QMessageBox.Warning, "Uyarı", "Kullanıcı adı ve şifre boş olamaz!")
            return
        user = check_user(username, password)
        if user:
            self.main_window.show_map()
        else:
            self._msg(QMessageBox.Critical, "Hata", "Kullanıcı adı veya şifre yanlış!")

    def register(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        if not username or not password:
            self._msg(QMessageBox.Warning, "Uyarı", "Kullanıcı adı ve şifre boş olamaz!")
            return
        if check_user(username, password):
            self._msg(QMessageBox.Warning, "Uyarı", "Bu kullanıcı adı zaten mevcut!")
            return
        register_user(username, password)
        self._msg(QMessageBox.Information, "Başarılı", "Hesap oluşturuldu! Giriş yapabilirsin.")
        self._toggle_mode()