from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QSizePolicy
from PyQt5.QtGui import QPixmap, QImage, QPainter, QPainterPath, QFontMetrics
from PyQt5.QtCore import Qt
from qt_views.global_state import GlobalState
from PyQt5.QtWidgets import QHBoxLayout
from PyQt5.QtCore import Qt, pyqtSignal
import base64
import os

def get_profile_display_name(profile, path=None):
    """
    Retorna el nombre a mostrar de un perfil.
    Prioridad: display_name > name > nombre de carpeta de path
    """
    if not isinstance(profile, dict):
        return "Usuario"

    display_name = profile.get("display_name") or profile.get("name")
    if display_name:
        return str(display_name)
    
    if path is None:
        path = profile.get("path")

    if path:
        return os.path.basename(path)

    return "Usuario"


class UserProfileWidget(QWidget):
    clicked = pyqtSignal()
    def __init__(self, parent=None, clickable=False):
        super().__init__(parent)
        print("PROFILE:", GlobalState.selected_profile)
        
        self._clickable = clickable
        self.setFixedSize(140, 160)
        self.setToolTip("")  # inicial
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignCenter)

        # 🔲 Card morada
        self.card = QWidget()
        self.card.setObjectName("card")
        self.card.setAttribute(Qt.WA_StyledBackground, True)
        self.card.setStyleSheet("""
            QWidget#card {
                background-color: #7a1b6d;
                border-radius: 18px;
            }
        """)

        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(0, 0, 0, 8)
        card_layout.setSpacing(3)
        card_layout.setAlignment(Qt.AlignTop | Qt.AlignHCenter)

        # 🔹 Avatar fijo 100x100
        self.avatar_size = 100

        self.avatar = QLabel()
        self.avatar.setFixedSize(self.avatar_size, self.avatar_size)
        self.avatar.setAlignment(Qt.AlignCenter)
        self.avatar.setStyleSheet("""
            QLabel {
                background-color: white;
                border-radius: 18px;
                border: 3px solid #7a1b6d;
            }
        """)

        # 🔹 Nombre (FIX clave aquí)
        self.name_label = QLabel("Perfil")
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setFixedWidth(90)  # 🔥 MISMO ANCHO QUE AVATAR
        self.name_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.name_label.setWordWrap(False)

        self.name_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: 600;
                color: white;
                padding-bottom: 4px;
            }
        """)
        label_container = QWidget()
        label_layout = QHBoxLayout(label_container)
        label_layout.setContentsMargins(0, 0, 0, 0)
        label_layout.setAlignment(Qt.AlignCenter)
        label_layout.addWidget(self.name_label)

        # Luego en el card_layout en vez de self.name_label directamente:
        
        card_layout.addWidget(self.avatar)
        card_layout.addWidget(label_container)
        self.name_label.setFixedWidth(90)  # un poco más pequeño que el avatar
        self.name_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setWordWrap(False)

        layout.addWidget(self.card)

        # 🔥 tiempo real
        if hasattr(GlobalState, "profile_changed"):
            GlobalState.profile_changed.connect(self.refresh)

        self._load_previous_profile_as_default()
        self.refresh()

    # -------------------------
    def set_tooltip(self, text):
        self.setToolTip(text)
    def set_elided_text(self, text):
        max_width = self.name_label.width()
        metrics = QFontMetrics(self.name_label.font())
        
        elided = metrics.elidedText(text, Qt.ElideRight, max_width)

        self.name_label.setText(elided)
        self.name_label.setToolTip(text)  # opcional pero recomendado

    # -------------------------
    def refresh(self):
        profile = GlobalState.selected_profile
        display_name = GlobalState.user_name or "Usuario"

        avatar_b64 = None
        if isinstance(profile, dict):
            avatar_b64 = profile.get("avatar")
            display_name = (
                profile.get("display_name")
                or profile.get("name")
                or display_name
            )

        if avatar_b64:
            try:
                image_data = base64.b64decode(avatar_b64)
                image = QImage.fromData(image_data)

                if image.isNull():
                    raise ValueError("Invalid image")

                pixmap = QPixmap.fromImage(image)
                pixmap = pixmap.scaled(
                    self.avatar_size,
                    self.avatar_size,
                    Qt.KeepAspectRatioByExpanding,
                    Qt.SmoothTransformation
                )

                rounded = self.get_rounded_pixmap(pixmap, self.avatar_size, 25)

                self.avatar.clear()
                self.avatar.setPixmap(rounded)

            except Exception as e:
                print(f"Error loading avatar: {e}")
                self.set_default_avatar()
        else:
            self.set_default_avatar()

        self.set_elided_text(display_name)

    # -------------------------
    def set_default_avatar(self):
        self.avatar.clear()
        self.avatar.setText("👤")
    def set_clickable(self, value: bool):
        self._clickable = value
        if value:
            self.setCursor(Qt.PointingHandCursor)
        else:
            self.unsetCursor()
    def mousePressEvent(self, event):
        if self._clickable:
            self.clicked.emit()
        super().mousePressEvent(event)
    def load_from_global_state(self):
        if hasattr(GlobalState, "selected_profile"):
            self.refresh()

    # -------------------------
    def get_rounded_pixmap(self, pixmap, size, radius):
        result = QPixmap(size, size)
        result.fill(Qt.transparent)

        painter = QPainter(result)
        painter.setRenderHint(QPainter.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(0, 0, size, size, radius, radius)
        painter.setClipPath(path)

        src_x = (pixmap.width() - size) // 2
        src_y = (pixmap.height() - size) // 2

        painter.drawPixmap(0, 0, pixmap, src_x, src_y, size, size)
        painter.end()

        return result
    def _resolve_initial_profile(self):
        """
        Retorna el perfil que debería cargarse al inicio,
        priorizando el último perfil usado si corresponde al usuario actual.
        """
        last_profile_data = getattr(GlobalState, "last_used_profile_data", None)
        last_profile_path = getattr(GlobalState, "last_used_profile_path", None)
        current_user_id = getattr(GlobalState, "current_user_id", None)

        # Prioridad: último perfil usado
        if last_profile_data and last_profile_path:
            profile_user_id = last_profile_data.get("user_id")
            if not profile_user_id or profile_user_id == current_user_id:
                return last_profile_data, last_profile_path

        # Si no hay perfil previo válido, usar selected_profile
        profile = getattr(GlobalState, "selected_profile", None)
        if profile and isinstance(profile, dict):
            profile_user_id = profile.get("user_id")
            if not profile_user_id or profile_user_id == current_user_id:
                return profile, getattr(profile, "path", None)

        # Ningún perfil válido, devolver None
        return None, None

    def _load_previous_profile_as_default(self):
        profile, path = self._resolve_initial_profile()
        if profile:
            GlobalState.selected_profile = profile
            GlobalState.user_name = get_profile_display_name(profile, path)
            self.refresh()
            