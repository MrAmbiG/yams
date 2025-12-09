from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt

class GeneralSettings(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("General settings")
        title.setStyleSheet("color: #e0e0e0; font-size: 24px; font-weight: bold; margin-bottom: 20px;")
        layout.addWidget(title)

        info = QLabel("Server Name: Yams Server\nVersion: 0.1.0")
        info.setStyleSheet("color: #a0a0a0; font-size: 14px;")
        layout.addWidget(info)
