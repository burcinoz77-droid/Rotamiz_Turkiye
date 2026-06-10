from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QGridLayout, QGraphicsDropShadowEffect,
    QTextEdit, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPixmap, QPainter, QPainterPath, QColor
import sys, os, json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import (
    get_foods_by_city, get_city_by_id, save_rating, get_rating,
    add_comment, get_comments, delete_comment
)

FAVORITES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "favorites.json")

def load_favorites():
    try:
        if os.path.exists(FAVORITES_FILE):
            with open(FAVORITES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {"places": [], "foods": []}

def save_favorites(data):
    try:
        with open(FAVORITES_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def toggle_favorite(item_type, item_id):
    data = load_favorites()
    key = item_type + "s"
    if item_id in data.get(key, []):
        data[key].remove(item_id)
        is_fav = False
    else:
        if key not in data:
            data[key] = []
        data[key].append(item_id)
        is_fav = True
    save_favorites(data)
    return is_fav

def is_favorite(item_type, item_id):
    data = load_favorites()
    return item_id in data.get(item_type + "s", [])

SYNTHETIC_FOOD_COMMENTS = {
    "İstanbul": [
        ("Fatma Ö.",   "Eminönü'deki balık ekmek gerçekten efsane, yanında soğan ve limon şart!"),
        ("Ali R.",     "Sultanahmet Köftecisi'nde yıllardır aynı lezzet var, tavsiye ederim."),
        ("Merve K.",   "Kanlıca yoğurdunu doğrudan orada yemek bambaşka, üstüne bal dökünce harika oluyor."),
    ],
    "Ankara": [
        ("Hasan T.",   "Ankara'da döner denince akla bir yer geliyor, o da Uludağ Lokantası — müthiş!"),
        ("Canan Y.",   "Ankara tavası ilk defa yedim ve çok sevdim, mutlaka deneyin."),
        ("Emre B.",    "Sakarya Caddesi'ndeki meyhane sokağında şarap ve meze keyfi çok farklı oluyor."),
    ],
    "İzmir": [
        ("Sibel A.",   "İzmir'in boyoz ve gevreği sabah kahvaltısında bir başka, her gün yiyebilirim!"),
        ("Kemal D.",   "Kordon'da deniz manzarasına karşı midye dolma yemek bambaşka bir lezzet."),
        ("Pınar S.",   "Alsancak'taki küçük kafede içtiğim Türk kahvesi hayatımın en iyisiydi."),
    ],
}

DEFAULT_FOOD_COMMENTS = [
    ("Gurme 🍴",      "Yerel lezzetleri keşfetmek seyahatin en güzel parçası, hiç pişman olmadım."),
    ("Gezgin 🧳",     "Sokak lezzetleri mutlaka denenmeli, restoranlardan çok daha özgün tatlar var."),
    ("Foodie 😋",     "Sabah kahvaltısı için erken kalkıp taze simit ve börek bulmak ayrı bir keyif!"),
]

EMOJI_LIST = [
    "😊","😋","🍽️","❤️","👍","🔥","😍","🙏","✨","🎉",
    "😄","🤤","👌","💯","🌟","🍕","🥙","🧆","🥗","☕"
]

AVATAR_COLORS = [
    ("#7c3aed", "#f3e8ff"),
    ("#0ea5e9", "#e0f2fe"),
    ("#10b981", "#d1fae5"),
    ("#f59e0b", "#fef3c7"),
    ("#ef4444", "#fee2e2"),
    ("#4f46e5", "#ede9fe"),
]

CARD_BORDER_COLORS = [
    "#7c3aed", "#0ea5e9", "#10b981",
    "#f59e0b", "#ef4444", "#4f46e5",
    "#06b6d4", "#84cc16",
]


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


class StarWidget(QWidget):
    def __init__(self, item_id, item_type, item_name, city_id):
        super().__init__()
        self.item_id   = item_id
        self.item_type = item_type
        self.item_name = item_name
        self.city_id   = city_id
        self.current_rating = get_rating(item_id, item_type)
        self._build()

    def _build(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        self.setLayout(layout)
        self.stars = []
        for i in range(1, 6):
            btn = QPushButton("★")
            btn.setFixedSize(30, 30)
            btn.setStyleSheet(self._style(i))
            btn.clicked.connect(lambda _, r=i: self._set(r))
            layout.addWidget(btn)
            self.stars.append(btn)

    def _style(self, index):
        color = "#f59e0b" if index <= self.current_rating else "#d1d5db"
        return f"""
            QPushButton {{
                color: {color};
                background: transparent;
                border: none;
                font-size: 20px;
            }}
            QPushButton:hover {{ color: #fbbf24; }}
        """

    def _set(self, rating):
        self.current_rating = rating
        save_rating(self.item_id, self.item_type, self.item_name, self.city_id, rating)
        for i, btn in enumerate(self.stars):
            btn.setStyleSheet(self._style(i + 1))


class FavoriteButton(QPushButton):
    def __init__(self, item_type, item_id, parent=None):
        super().__init__(parent)
        self.item_type = item_type
        self.item_id   = item_id
        self._fav = is_favorite(item_type, item_id)
        self.setFixedSize(40, 40)
        self.setCursor(Qt.PointingHandCursor)
        self._update_style()
        self.clicked.connect(self._toggle)

    def _update_style(self):
        if self._fav:
            self.setText("♥")
            self.setStyleSheet("""
                QPushButton {
                    background: #fef2f2;
                    color: #ef4444;
                    border: 2px solid #fca5a5;
                    border-radius: 20px;
                    font-size: 20px;
                    font-weight: bold;
                }
                QPushButton:hover { background: #fee2e2; border-color: #ef4444; }
            """)
        else:
            self.setText("♡")
            self.setStyleSheet("""
                QPushButton {
                    background: rgba(255,255,255,0.85);
                    color: #9ca3af;
                    border: 2px solid #e5e7eb;
                    border-radius: 20px;
                    font-size: 20px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: #fef2f2;
                    color: #ef4444;
                    border-color: #fca5a5;
                }
            """)

    def _toggle(self):
        self._fav = toggle_favorite(self.item_type, self.item_id)
        self._update_style()


class FoodCard(QWidget):
    def __init__(self, food, base_dir, city_id, parent=None):
        super().__init__(parent)
        self.setFixedWidth(400)
        self.setObjectName("FoodCard")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("""
            QWidget#FoodCard {
                background: white;
                border-radius: 20px;
                border: 2px solid #e8eaf6;
            }
            QWidget#FoodCard:hover { border: 2px solid #7c83fd; }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(24)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(124, 58, 237, 40))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 14)
        layout.setSpacing(10)

        img_container = QWidget()
        img_container.setFixedSize(380, 240)
        img_container.setStyleSheet("background: transparent;")

        img_lbl = QLabel(img_container)
        img_lbl.setFixedSize(380, 240)
        img_lbl.setAlignment(Qt.AlignCenter)
        img_lbl.setStyleSheet("background: #f0f2ff; border-radius: 14px;")
        if food[4]:
            img_path = os.path.join(base_dir, food[4])
            px = QPixmap(img_path)
            if not px.isNull():
                img_lbl.setPixmap(rounded_pixmap(px, 380, 240, radius=14))
                img_lbl.setStyleSheet("background: transparent;")
            else:
                img_lbl.setText("🍽️")
                img_lbl.setStyleSheet("font-size:56px; background:#f0f2ff; border-radius:14px;")
        else:
            img_lbl.setText("🍽️")
            img_lbl.setStyleSheet("font-size:56px; background:#f0f2ff; border-radius:14px;")

        fav_btn = FavoriteButton("food", food[0], img_container)
        fav_btn.move(330, 8)
        fav_btn.raise_()

        layout.addWidget(img_container)

        name_lbl = QLabel(food[2])
        name_lbl.setWordWrap(True)
        name_lbl.setStyleSheet("""
            font-size: 20px; font-weight: bold;
            color: #1e1b4b; background: transparent; padding: 0 6px;
        """)
        layout.addWidget(name_lbl)

        if food[3]:
            desc_lbl = QLabel(food[3])
            desc_lbl.setWordWrap(True)
            desc_lbl.setStyleSheet("""
                font-size: 15px;
                color: #374151;
                background: transparent;
                padding: 0 6px;
            """)
            layout.addWidget(desc_lbl)

        star_row = QHBoxLayout()
        star_row.setContentsMargins(6, 4, 6, 0)
        sw = StarWidget(food[0], "food", food[2], city_id)
        star_row.addWidget(sw)
        star_row.addStretch()
        layout.addLayout(star_row)


class CommentCard(QFrame):
    def __init__(self, comment_id, author, text, date,
                 on_delete=None, deletable=False, color_index=0):
        super().__init__()
        self.setObjectName("CommentCard")
        self.setAttribute(Qt.WA_StyledBackground, True)

        border_color = CARD_BORDER_COLORS[color_index % len(CARD_BORDER_COLORS)]
        av_fg, av_bg = AVATAR_COLORS[color_index % len(AVATAR_COLORS)]

        self.setStyleSheet(f"""
            QFrame#CommentCard {{
                background: white;
                border-radius: 14px;
                border: 1.5px solid #e8eaf6;
                border-left: 5px solid {border_color};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)

        top = QHBoxLayout()
        avatar = QLabel("👤")
        avatar.setFixedSize(44, 44)
        avatar.setAlignment(Qt.AlignCenter)
        avatar.setStyleSheet(f"""
            background: {av_bg};
            border-radius: 22px;
            font-size: 20px;
            color: {av_fg};
        """)
        top.addWidget(avatar)

        name_lbl = QLabel(author)
        name_lbl.setStyleSheet(f"""
            font-size: 18px; font-weight: bold;
            color: {av_fg}; background: transparent;
        """)
        top.addWidget(name_lbl)
        top.addStretch()

        date_short = date[:10] if date else ""
        date_lbl = QLabel(date_short)
        date_lbl.setStyleSheet("font-size: 14px; color: #9ca3af; background: transparent;")
        top.addWidget(date_lbl)

        if deletable and on_delete:
            del_btn = QPushButton("✕")
            del_btn.setFixedSize(28, 28)
            del_btn.setStyleSheet("""
                QPushButton { background: #ffeaea; border: none;
                    border-radius: 8px; font-size: 14px; color: #ef4444; }
                QPushButton:hover { background: #ffb3b3; }
            """)
            del_btn.clicked.connect(lambda: on_delete(comment_id))
            top.addWidget(del_btn)

        layout.addLayout(top)

        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #f3f4f6; background: #f3f4f6; border: none; max-height: 1px;")
        layout.addWidget(line)

        text_lbl = QLabel(text)
        text_lbl.setWordWrap(True)
        text_lbl.setStyleSheet("""
            font-size: 17px;
            color: #374151;
            background: transparent;
            line-height: 1.6;
        """)
        layout.addWidget(text_lbl)


class EmojiPicker(QFrame):
    emoji_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("EmojiPicker")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("""
            QFrame#EmojiPicker {
                background: white;
                border-radius: 14px;
                border: 1.5px solid #e8eaf6;
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(18)
        shadow.setOffset(0, -4)
        shadow.setColor(QColor(0, 0, 0, 35))
        self.setGraphicsEffect(shadow)

        from PyQt5.QtWidgets import QGridLayout
        grid = QGridLayout(self)
        grid.setContentsMargins(10, 10, 10, 10)
        grid.setSpacing(4)

        for i, emoji in enumerate(EMOJI_LIST):
            btn = QPushButton(emoji)
            btn.setFixedSize(36, 36)
            btn.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    border: none;
                    border-radius: 8px;
                    font-size: 18px;
                }
                QPushButton:hover { background: #f0f2ff; }
            """)
            btn.clicked.connect(lambda _, e=emoji: self.emoji_selected.emit(e))
            grid.addWidget(btn, i // 5, i % 5)

        self.setFixedSize(210, 110)
        self.hide()


class ModernCommentInput(QWidget):
    comment_submitted = pyqtSignal(str)

    def __init__(self, accent_color="#7c3aed", parent=None):
        super().__init__(parent)
        self.accent_color   = accent_color
        self.max_chars      = 300
        self._emoji_visible = False
        self._build()

    def _build(self):
        self.setObjectName("ModernCommentInput")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("""
            QWidget#ModernCommentInput {
                background: white;
                border-radius: 20px;
                border: 2px solid #e8eaf6;
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setOffset(0, 2)
        shadow.setColor(QColor(0, 0, 0, 25))
        self.setGraphicsEffect(shadow)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 14, 16, 14)
        outer.setSpacing(10)

        title_row = QHBoxLayout()
        icon_lbl = QLabel("💬")
        icon_lbl.setStyleSheet("font-size: 18px; background: transparent;")
        title_row.addWidget(icon_lbl)

        title_lbl = QLabel("Yorum Yaz")
        title_lbl.setStyleSheet(f"""
            font-size: 15px; font-weight: bold;
            color: {self.accent_color}; background: transparent;
        """)
        title_row.addWidget(title_lbl)
        title_row.addStretch()

        self.char_counter = QLabel(f"0 / {self.max_chars}")
        self.char_counter.setStyleSheet("font-size: 11px; color: #9ca3af; background: transparent;")
        title_row.addWidget(self.char_counter)
        outer.addLayout(title_row)

        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("Deneyimini paylaş...")
        self.text_input.setMinimumHeight(80)
        self.text_input.setMaximumHeight(130)
        self.text_input.setStyleSheet(f"""
            QTextEdit {{
                background: #f7f8ff;
                border: 1.5px solid #e8eaf6;
                border-radius: 12px;
                font-size: 14px;
                color: #374151;
                padding: 10px 12px;
                selection-background-color: {self.accent_color}40;
            }}
            QTextEdit:focus {{
                border: 1.5px solid {self.accent_color};
                background: #fafbff;
            }}
        """)
        self.text_input.textChanged.connect(self._on_text_changed)
        outer.addWidget(self.text_input)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        self.emoji_btn = QPushButton("😊")
        self.emoji_btn.setFixedSize(38, 38)
        self.emoji_btn.setToolTip("Emoji ekle")
        self.emoji_btn.setStyleSheet("""
            QPushButton {
                background: #f3f4f6;
                border: 1.5px solid #e5e7eb;
                border-radius: 19px;
                font-size: 18px;
            }
            QPushButton:hover { background: #e8eaf6; border-color: #c7d2fe; }
            QPushButton:checked { background: #ede9fe; border-color: #a78bfa; }
        """)
        self.emoji_btn.setCheckable(True)
        self.emoji_btn.clicked.connect(self._toggle_emoji)
        toolbar.addWidget(self.emoji_btn)

        toolbar.addStretch()

        self.send_btn = QPushButton("  Gönder  →")
        self.send_btn.setFixedHeight(38)
        self.send_btn.setMinimumWidth(120)
        self.send_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {self.accent_color}, stop:1 #a855f7);
                color: white; border: none;
                border-radius: 19px;
                font-size: 14px; font-weight: bold;
                padding: 0 16px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #6d28d9, stop:1 {self.accent_color});
            }}
            QPushButton:pressed {{ padding-left: 18px; }}
            QPushButton:disabled {{
                background: #e5e7eb;
                color: #9ca3af;
            }}
        """)
        self.send_btn.clicked.connect(self._submit)
        toolbar.addWidget(self.send_btn)

        outer.addLayout(toolbar)

        self.emoji_picker = EmojiPicker(self)
        self.emoji_picker.emoji_selected.connect(self._insert_emoji)

    def _on_text_changed(self):
        text = self.text_input.toPlainText()
        if len(text) > self.max_chars:
            cursor = self.text_input.textCursor()
            self.text_input.setPlainText(text[:self.max_chars])
            self.text_input.setTextCursor(cursor)
            return
        count = len(text)
        self.char_counter.setText(f"{count} / {self.max_chars}")
        if count > self.max_chars * 0.85:
            self.char_counter.setStyleSheet("font-size: 11px; color: #ef4444; background: transparent;")
        elif count > self.max_chars * 0.65:
            self.char_counter.setStyleSheet("font-size: 11px; color: #f59e0b; background: transparent;")
        else:
            self.char_counter.setStyleSheet("font-size: 11px; color: #9ca3af; background: transparent;")

    def _toggle_emoji(self, checked):
        self._emoji_visible = checked
        if checked:
            x = 8
            y = self.text_input.y() - self.emoji_picker.height() - 6
            self.emoji_picker.move(x, y)
            self.emoji_picker.show()
            self.emoji_picker.raise_()
        else:
            self.emoji_picker.hide()

    def _insert_emoji(self, emoji):
        cursor = self.text_input.textCursor()
        cursor.insertText(emoji)
        self.text_input.setTextCursor(cursor)
        self.text_input.setFocus()

    def _submit(self):
        text = self.text_input.toPlainText().strip()
        if not text:
            return
        self.comment_submitted.emit(text)
        self.text_input.clear()
        self.emoji_btn.setChecked(False)
        self.emoji_picker.hide()
        self._emoji_visible = False

    def clear(self):
        self.text_input.clear()


class CommentsPanel(QWidget):
    def __init__(self, city_id, city_name, page_type="food"):
        super().__init__()
        self.city_id   = city_id
        self.city_name = city_name
        self.page_type = page_type
        self.setFixedWidth(540)
        self.setObjectName("CommentsPanel")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("QWidget#CommentsPanel { background: #fdf4ff; }")
        self._build()

    def _build(self):
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(16, 0, 16, 0)
        self.root.setSpacing(0)

        header_bar = QWidget()
        header_bar.setFixedHeight(56)
        header_bar.setObjectName("CPHeader")
        header_bar.setAttribute(Qt.WA_StyledBackground, True)
        header_bar.setStyleSheet("""
            QWidget#CPHeader {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #7c3aed, stop:0.5 #a855f7, stop:1 #ec4899
                );
            }
        """)
        hbl = QHBoxLayout(header_bar)
        hbl.setContentsMargins(16, 0, 16, 0)
        chat_icon = QLabel("💬")
        chat_icon.setStyleSheet("font-size: 20px; background: transparent;")
        hbl.addWidget(chat_icon)

        title = QLabel("  Ziyaretçi Yorumları")
        title.setStyleSheet("""
            font-size: 16px; font-weight: bold;
            color: white; background: transparent;
        """)
        hbl.addWidget(title)
        hbl.addStretch()

        count_badge = QLabel("● Canlı")
        count_badge.setStyleSheet("""
            font-size: 12px; color: #fbcfe8;
            background: transparent; font-weight: bold;
        """)
        hbl.addWidget(count_badge)
        self.root.addWidget(header_bar)

        self.list_scroll = QScrollArea()
        self.list_scroll.setWidgetResizable(True)
        self.list_scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:vertical { background: #e8eaf6; width: 6px; border-radius: 3px; }
            QScrollBar::handle:vertical { background: #9fa8da; border-radius: 3px; }
        """)
        self.list_scroll.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)

        self.list_widget = QWidget()
        self.list_widget.setStyleSheet("background: transparent;")
        self.list_layout = QVBoxLayout(self.list_widget)
        self.list_layout.setContentsMargins(0, 12, 0, 12)
        self.list_layout.setSpacing(10)
        self.list_layout.setAlignment(Qt.AlignTop)

        self.list_scroll.setWidget(self.list_widget)
        self.root.addWidget(self.list_scroll, 1)

        self.comment_input = ModernCommentInput(accent_color="#7c3aed")
        self.comment_input.comment_submitted.connect(self._send_comment)

        input_wrapper = QWidget()
        input_wrapper.setStyleSheet("background: #fdf4ff;")
        iw_layout = QVBoxLayout(input_wrapper)
        iw_layout.setContentsMargins(0, 8, 0, 8)
        iw_layout.addWidget(self.comment_input)
        self.root.addWidget(input_wrapper)

        self._refresh_comments()

    def _refresh_comments(self):
        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        synthetic = SYNTHETIC_FOOD_COMMENTS.get(self.city_name, DEFAULT_FOOD_COMMENTS)

        idx = 0
        db_comments = get_comments(self.city_id, self.page_type)
        for (cid, author, text, date) in db_comments:
            card = CommentCard(cid, author, text, date,
                               on_delete=self._delete_comment, deletable=True,
                               color_index=idx)
            self.list_layout.addWidget(card)
            idx += 1

        for (author, text) in synthetic:
            card = CommentCard(None, author, text, "2025-04-20",
                               on_delete=None, deletable=False,
                               color_index=idx)
            self.list_layout.addWidget(card)
            idx += 1

        self.list_layout.addStretch()

    def _send_comment(self, text):
        add_comment(self.city_id, self.page_type, "Ben", text)
        self._refresh_comments()

    def _delete_comment(self, comment_id):
        if comment_id is not None:
            delete_comment(comment_id)
            self._refresh_comments()


class FoodsPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setStyleSheet("background: #fdf4ff;")
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

    def load_foods(self, city_id):
        while self.main_layout.count():
            item = self.main_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        city = get_city_by_id(city_id)
        city_name = city[1] if city else ""

        header = QWidget()
        header.setFixedHeight(84)
        header.setObjectName("FoodsHeader")
        header.setAttribute(Qt.WA_StyledBackground, True)
        header.setStyleSheet("""
            QWidget#FoodsHeader {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #7c3aed, stop:0.5 #a855f7, stop:1 #ec4899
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
                color: white; border-radius: 24px;
                font-size: 19px; font-weight: bold;
                border: 2px solid rgba(255,255,255,0.5);
            }
            QPushButton:hover { background: rgba(255,255,255,0.35); }
        """)
        back_btn.clicked.connect(lambda: self.main_window.show_city(city_id))
        hl.addWidget(back_btn)

        title = QLabel(f"🍽️  {city_name} — Lezzetler")
        title.setStyleSheet("""
            font-size: 36px; font-weight: bold;
            color: white; background: transparent;
        """)
        hl.addWidget(title, 1, Qt.AlignCenter)

        filter_btn = QPushButton("Tümü  ▾")
        filter_btn.setFixedSize(110, 40)
        filter_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.22); color: white;
                border-radius: 20px; font-size: 16px; font-weight: bold;
                border: 2px solid rgba(255,255,255,0.4);
            }
            QPushButton:hover { background: rgba(255,255,255,0.35); }
        """)
        hl.addWidget(filter_btn)
        self.main_layout.addWidget(header)

        content = QWidget()
        content.setStyleSheet("background: #fdf4ff;")
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { background: #fdf4ff; border: none; }
            QScrollBar:vertical { background: #e8eaf6; width: 8px; border-radius: 4px; }
            QScrollBar::handle:vertical { background: #9fa8da; border-radius: 4px; }
        """)

        container = QWidget()
        container.setStyleSheet("background: #fdf4ff;")
        grid = QGridLayout(container)
        grid.setContentsMargins(24, 24, 24, 24)
        grid.setSpacing(20)
        grid.setAlignment(Qt.AlignTop | Qt.AlignLeft)

        foods    = get_foods_by_city(city_id)
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        cols = 2
        for i, food in enumerate(foods):
            card = FoodCard(food, base_dir, city_id)
            grid.addWidget(card, i // cols, i % cols)

        scroll.setWidget(container)
        content_layout.addWidget(scroll, 1)

        panel = CommentsPanel(city_id, city_name, page_type="food")
        content_layout.addWidget(panel)

        self.main_layout.addWidget(content, 1)