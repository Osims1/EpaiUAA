from PyQt5.QtWidgets import QWidget, QLabel, QHBoxLayout, QSizePolicy
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from config.config import resource_path


class HeaderGlobal(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedHeight(150)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setStyleSheet("background: transparent;")

        # Fondo
        self.bg_label = QLabel(self)
        pixmap = QPixmap(resource_path("assets/Encabezado.png"))
        self.bg_label.setPixmap(pixmap)
        self.bg_label.setScaledContents(True)

        # Layout
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        # Logo
        self.logo_label = QLabel()
        pixmap_logo = QPixmap(resource_path("assets/logo.png"))
        pixmap_logo = pixmap_logo.scaled(260, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.logo_label.setPixmap(pixmap_logo)

        self.layout.addWidget(self.logo_label)
        self.layout.addStretch()

        # 🔹 CONTENEDOR DERECHO (AQUÍ VA USER + LOGOUT)
        self.right_container = QHBoxLayout()
        self.right_container.setSpacing(10)
        self.layout.addLayout(self.right_container)

    def add_right_widget(self, widget):
        """Permite agregar widgets al lado derecho del header"""
        self.right_container.addWidget(widget)

    def resizeEvent(self, event):
        self.bg_label.resize(self.size())

        width = self.width()
        left_margin = int(width * 0.10)
        self.layout.setContentsMargins(left_margin, 0, 30, 0)

        super().resizeEvent(event)