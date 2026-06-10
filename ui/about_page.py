from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt

class AboutPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        title = QLabel("ℹ️ Hakkımızda")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #1a237e; padding: 20px;")
        layout.addWidget(title)

        desc = QLabel(
            "Rotamız Türkiye, Türkiye'nin en güzel şehirlerini\n"
            "keşfetmenize yardımcı olan bir rehber uygulamasıdır.\n\n"
            "11 şehir, yüzlerce mekan ve lezzet sizi bekliyor!\n\n"
            "© 2026 Rotamız Türkiye"
        )
        desc.setAlignment(Qt.AlignCenter)
        desc.setStyleSheet("font-size: 15px; color: #444; line-height: 1.8;")
        layout.addWidget(desc)

        layout.addStretch()