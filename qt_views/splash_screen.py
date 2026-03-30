from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPixmap
from config.config import resource_path
from PyQt5.QtWidgets import QGraphicsOpacityEffect
from PyQt5.QtCore import QPropertyAnimation

class SplashScreen(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setFixedSize(800, 500)

        layout = QVBoxLayout(self)

        # 🎨 Degradado
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #fff9f5,
                    stop:1 #dad4ec
                );
                border: none;
            }

            QLabel {
                background: transparent;
                border: none;
            }
        """)

        # 🖼️ Logo
        self.logo = QLabel()
        pixmap = QPixmap(resource_path("assets/logo.png"))

        self.logo.setPixmap(
            pixmap.scaled(
                400, 400,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
        )
        self.logo.setAlignment(Qt.AlignCenter)
        self.opacity_effect = QGraphicsOpacityEffect()
        self.logo.setGraphicsEffect(self.opacity_effect)

        self.fade_anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_anim.setDuration(1500)
        self.fade_anim.setStartValue(0)
        self.fade_anim.setEndValue(1)
        self.fade_anim.start()

        # 📝 Texto dinámico
        self.text_label = QLabel("Inicializando...")
        self.text_label.setAlignment(Qt.AlignCenter)
        self.text_label.setStyleSheet("""
            color: #5a155b;
            font-size: 20px;
            margin-top: 10px;
        """)
        self.text_opacity = QGraphicsOpacityEffect()
        self.text_label.setGraphicsEffect(self.text_opacity)

        self.text_anim = QPropertyAnimation(self.text_opacity, b"opacity")
        self.text_anim.setDuration(1500)
        self.text_anim.setStartValue(0)
        self.text_anim.setEndValue(1)
        self.text_anim.start()

        # 🔄 Mensajes
        self.messages = [
            "Inicializando aplicación...",
            "Construyendo una linda interfaz de usuario",
            "Procrastinando... tu interfaz estara lista luego",
            "Toma un poco de agua, todo estará listo cuando vuelvas",
            "Michelle está trabajando duro en construir tu interfaz",
            "Tal vez debas revisar tu conexión a internet"
        ]
        self.current_index = 0

        # ⏱ Timer para cambiar texto
        self.text_timer = QTimer()
        self.text_timer.timeout.connect(self.update_text)
        self.text_timer.start(5000)

        # 📦 Agregar al layout 
        layout.addStretch()
        layout.addWidget(self.logo)
        layout.addWidget(self.text_label)
        layout.addStretch()

        # 📍 Centrar
        self.center()

        # ⏳ Simulación de carga 
       

    def update_text(self):
        self.current_index = (self.current_index + 1) % len(self.messages)
        self.text_label.setText(self.messages[self.current_index])

    def center(self):
        from PyQt5.QtWidgets import QApplication
        qr = self.frameGeometry()
        cp = QApplication.desktop().screen().rect().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())

    def open_login(self):
        from qt_views.login_interface import LoginWindow

        self.login = LoginWindow()
        self.login.show()
        self.close()