from PyQt5.QtWidgets import QFrame, QLabel, QPushButton, QVBoxLayout, QWidget
from PyQt5.QtWidgets import QFrame, QPushButton, QVBoxLayout
from .user_profile import UserProfileWidget
from .Header_global import HeaderGlobal
from PyQt5.QtWidgets import QLabel
from PyQt5.QtWidgets import QLabel
from qt_views.global_state import GlobalState

class Header(QFrame):
    def __init__(self, on_logout, on_profile_click=None, profile_tooltip=""):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.header = HeaderGlobal()
        self.welcome_label = QLabel()
        self.welcome_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: 500;
                color: #2c3e50;
                padding-left: 10px;
            }
        """)
        layout.addWidget(self.header)
       
        

        # -------------------------
        # PERFIL (COMPONENTE EXTERNO)
        # -------------------------

        self.user_profile = UserProfileWidget()
        self.user_profile.set_clickable(bool(on_profile_click))
        self.user_profile.setToolTip(profile_tooltip)
        if on_profile_click:
            self.user_profile.clicked.connect(on_profile_click)
        self.header.add_right_widget(self.user_profile)
        

        # -------------------------
        # BOTÓN LOGOUT
        # -------------------------
        logout_button = QPushButton("Cerrar Sesión")
        logout_button.setStyleSheet("""
            QPushButton {
                background-color: #c0392b; 
                color: white;
                padding: 8px 14px; 
                border-radius: 10px;
            }
            QPushButton:hover { background-color: #a93226; }
        """)
        logout_button.clicked.connect(on_logout)

        self.header.add_right_widget(logout_button)
    def refresh_profile(self):
        
        if hasattr(self.user_profile, "refresh"):
            self.user_profile.refresh()
            
    

      