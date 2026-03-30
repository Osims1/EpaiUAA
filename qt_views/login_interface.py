from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QLineEdit, QCheckBox, QPushButton, QVBoxLayout, QSpacerItem, QSizePolicy, QHBoxLayout, QDialog, QFrame
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtWidgets import QMessageBox
from services.api_service import login
from PyQt5.QtCore import pyqtSignal
import requests
from config.config import resource_path
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QWidget, QLabel, QHBoxLayout, QSizePolicy
from PyQt5.QtGui import QPixmap, QPainter
from PyQt5.QtCore import Qt

class ModernDialog(QDialog):
    
    def __init__(self, title, message, dialog_type="info", parent=None):
        super().__init__(parent)
        
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedSize(420, 280)
        
        # Remove window frame and add custom styling
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # Main container
        main_container = QFrame(self)
        main_container.setGeometry(0, 0, 420, 280)
        main_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                
            }
        """)
        
        layout = QVBoxLayout(main_container)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(0)
        
        # Header with icon and title
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        # Icon based on dialog type
        icon_label = QLabel()
        if dialog_type == "success":
            icon_label.setText("✅")
            icon_color = "#27ae60"
        elif dialog_type == "error":
            icon_label.setText("❌")
            icon_color = "#e74c3c"
        elif dialog_type == "warning":
            icon_label.setText("⚠️")
            icon_color = "#f39c12"
        else:  # info
            icon_label.setText("ℹ️")
            icon_color = "#3498db"
            
        icon_label.setStyleSheet(f"""
            QLabel {{
                font-size: 32px;
                color: {icon_color};
                padding: 10px;
            }}
        """)
        
        # Title
        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #2c3e50;
                padding: 10px 0;
            }
        """)
        
        header_layout.addWidget(icon_label)
        header_layout.addWidget(title_label, 1)
        header_layout.addWidget(icon_label)
        header_layout.setAlignment(Qt.AlignCenter)
        
        
        # Message
        message_label = QLabel()
        message_label.setText(f"""
            <div style="text-align: justify;">
                {message}
            </div>
        """)
        message_label.setWordWrap(True)
        message_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #34495e;
                line-height: 1.4;
                padding: 10px 0;
            }
        """)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        ok_button = QPushButton("Aceptar")
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #5a155b; color: white; font-weight: bold; 
                padding: 10px 20px; border: none; border-radius: 15px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #852168; }
            QPushButton:pressed { background-color: #3d0f38; }
        """)
        ok_button.clicked.connect(self.accept)
        
        button_layout.addWidget(ok_button)
        
        # Add to main layout
        layout.addLayout(header_layout)
        layout.addWidget(message_label)
        layout.addStretch()
        layout.addLayout(button_layout)
        
        # Center the dialog
        self.center_on_parent()
    
    def center_on_parent(self):
        if self.parent():
            parent_rect = self.parent().geometry()
            dialog_rect = self.geometry()
            x = parent_rect.x() + (parent_rect.width() - dialog_rect.width()) // 2
            y = parent_rect.y() + (parent_rect.height() - dialog_rect.height()) // 2
            self.move(max(0, x), max(0, y))
        else:
            # Center on screen
            qr = self.frameGeometry()
            cp = QApplication.desktop().screen().rect().center()
            qr.moveCenter(cp)
            self.move(qr.topLeft())

class LoginWindow(QWidget):

    login_success = pyqtSignal()

    def __init__(self):
        super().__init__()

        # Configuración principal de la ventana
        self.setWindowTitle("Login Interface")
        self.setGeometry(200, 100, 800, 600)
        # Fondo con degradado 
        self.setAutoFillBackground(True)  # importante
        self.setStyleSheet("""
            QWidget#rootWindow {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #fff9f5, 
                    stop:1 #dad4ec
                );
            }
        """)
        self.setObjectName("rootWindow")

        self.center_window()  
        header = QWidget()
        header.setFixedHeight(150)
        header.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        header.setAttribute(Qt.WA_TranslucentBackground, True)
        header.setStyleSheet("background: transparent;")
       
        # QLabel para el fondo
        bg_label = QLabel(header)
        pixmap = QPixmap(resource_path("assets/Encabezado.png"))
        bg_label.setPixmap(pixmap)
        bg_label.setScaledContents(True)  # Esto escala la imagen al tamaño del label
        bg_label.resize(header.size())    # Inicialmente ocupa todo el header

        # Layout para el header
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)  # Márgenes internos
        header_layout.setSpacing(0)
        # LOGO 
        logo_label = QLabel()
        pixmap_logo = QPixmap(resource_path("assets/logo.png"))
        pixmap_logo = pixmap_logo.scaled(260, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        logo_label.setAttribute(Qt.WA_TranslucentBackground, True)
        logo_label.setPixmap(pixmap_logo)
        header_layout.addWidget(logo_label)
        header_layout.addStretch() 
        
        # Ajustar tamaño de bg_label y margen izquierdo dinámico
        def resize_header(event):
            width = header.width()
            left_margin = int(width * 0.10)  # 5% del ancho del header
            header_layout.setContentsMargins(left_margin, 0, 0, 0)
            bg_label.resize(header.size())

        header.resizeEvent = resize_header

        # Layout principal
        main_layout = QVBoxLayout(self)  
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(header)
       

        # Formulario de inicio de sesión
        form_layout = QVBoxLayout()
        form_layout.setSpacing(10)       # espacio entre campos
        form_layout.setContentsMargins(0, 0, 0, 0)

        # Título del formulario
        self.subtitle_label = QLabel("PLE Active")
        self.subtitle_label.setStyleSheet("""
            font-size: 30px; 
            font-weight: 600; 
            color: #5a155b; 
            margin-bottom: 15px;
        """)
        self.subtitle_label.setAlignment(Qt.AlignCenter)
        form_layout.addWidget(self.subtitle_label)

        # Función para crear cada campo con label + input
        def create_field(label_text, placeholder="", echo_mode=QLineEdit.Normal):
            field_layout = QVBoxLayout()
            field_layout.setSpacing(3)  # espacio pequeño entre label y input
            
            label = QLabel(label_text)
            label.setStyleSheet("""
                font-size: 18px; 
                font-weight: 500; 
                color: #5a155b;
                margin: 0;
            """)
            
            input_field = QLineEdit()
            input_field.setPlaceholderText(placeholder)
            input_field.setEchoMode(echo_mode)
            input_field.setStyleSheet("""
                QLineEdit {
                    padding: 6px 10px;  /* padding reducido */
                    border: 1px solid #5a155b; 
                    border-radius: 6px;
                    font-size: 14px; 
                    background-color: #fff9f5;
                    
                }
                QLineEdit:focus { border-color: #3498db; background-color: #fff9f5; }
                QLineEdit:hover { border-color: #bdc3c7; }
            """)
            
            field_layout.addWidget(label)
            field_layout.addWidget(input_field)
            
            return field_layout, input_field

        # Campo Email
        email_layout, self.email_input = create_field("Correo", "email@example.com")
        form_layout.addLayout(email_layout)

        # Campo Contraseña
        password_layout, self.password_input = create_field("Contraseña", "Password", QLineEdit.Password)
        form_layout.addLayout(password_layout)

        # Checkbox "Recordarme"
        self.remember_checkbox = QCheckBox("Recordarme")
        self.remember_checkbox.setStyleSheet("""
            font-size: 14px; color: #5a155b; margin-top: 5px;
        """)
        form_layout.addWidget(self.remember_checkbox)

        # Botón de login
        login_button = QPushButton("Acceder")
        login_button.setStyleSheet("""
            QPushButton {
                background-color: #5a155b; color: white; font-weight: bold; 
                padding: 10px 20px; border: none; border-radius: 15px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #852168; }
            QPushButton:pressed { background-color: #3d0f38; }
        """)
        login_button.clicked.connect(self.handle_login)
        form_layout.addWidget(login_button)

        # Links registro y recuperación
        register_label = QLabel("¿Eres nuevo? <a href='https://uninovadeplan.dev11.javali.pt/user/register' style='color: #0078d7; text-decoration: none;'>Accede a EPA!</a>")
        register_label.setOpenExternalLinks(True)
        register_label.setAlignment(Qt.AlignCenter)
        register_label.setStyleSheet("font-size: 14px; margin-top: 5px;")
        form_layout.addWidget(register_label)

        forgot_label = QLabel("<u style='color: #0078d7;'>¿Olvidaste la contraseña?</u>")
        forgot_label.setAlignment(Qt.AlignCenter)
        forgot_label.setStyleSheet("font-size: 14px; margin-top: 0px;")
        form_layout.addWidget(forgot_label)

        # --- Centrar el formulario en la ventana ---
        form_widget = QWidget()
        form_widget.setFixedSize(300, 350)  
        form_widget.setLayout(form_layout)
        form_widget.setAttribute(Qt.WA_TranslucentBackground, True)
        form_widget.setStyleSheet("background: transparent;")
        form_container = QVBoxLayout()
       
        form_container.addWidget(form_widget, alignment=Qt.AlignHCenter)
       

        
        main_layout.addLayout(form_container)

        # Contenedor del formulario
        form_container = QVBoxLayout()
        
        form_container.addWidget(form_widget, alignment=Qt.AlignHCenter)  
        form_container.addStretch()  # Espacio abajo

        # Agregar el logo y formulario al layout principal
        
        main_layout.addLayout(form_container)

        # Espacio inferior vacío
        

        self.setLayout(main_layout)
        
    def center_window(self):
        qr = self.frameGeometry()
        cp = QApplication.desktop().screen().rect().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())

    def open_dashboard(self):
        from qt_views.DashboardWindow import DashboardWindow  # Asegúrate de implementar DashboardWindow
        self.dashboard = DashboardWindow()
        self.dashboard.show()
        self.close()

    def handle_login(self):
        usuario = self.email_input.text().strip()
        contrasena = self.password_input.text().strip()

        if not usuario or not contrasena:
            dialog = ModernDialog("Campos Requeridos", "Por favor, ingresa todos los campos para continuar.", "warning", self)
            dialog.exec_()
            return

        try:
            respuesta = requests.post("http://127.0.0.1:5000/auth/login", data={
                "username": usuario,
                "password": contrasena
            })

            data = respuesta.json()
            print("data",data)

            if respuesta.status_code == 200 and data.get("status") == True:
                # Store user_id and user info in GlobalState
                from qt_views.global_state import GlobalState
                profile = data.get("profile", {})
                user_id = profile.get("uid")
                if user_id:
                    GlobalState.user_id = int(user_id)
                    print(f"[Login] Set GlobalState.user_id = {GlobalState.user_id}")

                # Store user name from login (not Chrome profile)
                user_name = profile.get("name") or profile.get("username") or profile.get("email") or "Usuario"
                GlobalState.user_name = user_name
                GlobalState.set_profile(profile)
                
                
                print(f"[Login] Set GlobalState.user_name = {GlobalState.user_name}")
                print(f"[Login] Profile data: {profile}")

                dialog = ModernDialog("¡Bienvenido!", "Inicio de sesión exitoso.", "success", self)
                dialog.exec_()
                #self.login_success.emit()
                self.open_dashboard()

            else:
                error_msg = data.get("error")
                dialog = ModernDialog("Error de Autenticación", error_msg, "error", self)
                dialog.exec_()

        except requests.RequestException as e:
            error_msg = f"No se pudo conectar al servidor. Por favor, verifica tu conexión a internet.\n\nDetalle: {str(e)}"
            dialog = ModernDialog("Error de Conexión", error_msg, "error", self)
            dialog.exec_()