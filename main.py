#main.py
import sys
import multiprocessing
import threading
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import pyqtSignal, QObject

from app import create_app
from qt_views.login_interface import LoginWindow
from qt_views.splash_screen import SplashScreen
from config.config import resource_path

class AppInitializer(QObject):
    finished = pyqtSignal()  # Señal que indica que la inicialización terminó

    def run(self):
        # 🔹 Inicializaciones pesadas
        flask_app = create_app()
        flask_thread = threading.Thread(target=lambda: flask_app.run(debug=False), daemon=True)
        flask_thread.start()

        # Aquí puedes agregar más inicializaciones pesadas
        # Ejemplo: carga de bases de datos, caches, etc.

        # 🔹 Emitir señal cuando todo está listo
        self.finished.emit()


def main():
    multiprocessing.freeze_support()
    if sys.platform == 'darwin':
        try:
            multiprocessing.set_start_method('spawn')
        except RuntimeError:
            pass

    # Inicializar Qt
    qt_app = QApplication(sys.argv)
    qt_app.setWindowIcon(QIcon(resource_path("assets/logo.png")))

    # Estilo global
    qt_app.setStyleSheet("""
        QWidget {
            font-family: system-ui, -apple-system, 'Helvetica Neue', Helvetica, Arial, sans-serif;
            background-color: #ffffff;
        }
        QFrame { border-radius: 8px; background-color: #ffffff; }
        QListWidget { border: none; border-radius: 6px; outline: none; }
        QListWidget::item:selected {
            background-color: rgba(90, 21, 91, 0.1);
            color: #5a155b;
            border-left: 3px solid #5a155b;
        }
        QListWidget::item:hover { background-color: rgba(90, 21, 91, 0.05); }
    """)

    # 🔹 Mostrar SplashScreen
    splash = SplashScreen()
    splash.show()
    qt_app.processEvents()  # Asegura que se dibuje inmediatamente

    # 🔹 Inicializar LoginWindow
    login_window = LoginWindow()

    # 🔹 Inicializador en hilo separado
    initializer = AppInitializer()
    initializer_thread = threading.Thread(target=initializer.run, daemon=True)
    initializer.finished.connect(lambda: (login_window.show(), splash.close()))
    initializer_thread.start()

    sys.exit(qt_app.exec_())


if __name__ == "__main__":
    main()