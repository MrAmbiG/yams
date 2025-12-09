from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
                             QDialog, QLineEdit, QComboBox, QMessageBox, QFileDialog, QFrame)
from PyQt6.QtCore import Qt
import database

class LibraryDialog(QDialog):
    def __init__(self, parent=None, lib_id=None):
        super().__init__(parent)
        self.lib_id = lib_id
        self.setWindowTitle("Add Library" if lib_id is None else "Edit Library")
        self.setFixedWidth(400)
        self.setStyleSheet("""
            QDialog { background-color: #282a2d; color: #e0e0e0; }
            QLabel { color: #e0e0e0; font-size: 14px; }
            QLineEdit {
                padding: 8px; border-radius: 4px; border: 1px solid #555;
                color: #fff; background-color: #3e4144;
            }
            QPushButton {
                padding: 8px; border-radius: 4px; font-weight: bold;
            }
        """)

        layout = QVBoxLayout(self)

        # Name
        layout.addWidget(QLabel("Name"))
        self.name_input = QLineEdit()
        layout.addWidget(self.name_input)

        # Path
        layout.addWidget(QLabel("Folder Path"))
        path_layout = QHBoxLayout()
        self.path_input = QLineEdit()
        self.path_input.setReadOnly(True)
        path_layout.addWidget(self.path_input)

        browse_btn = QPushButton("Browse")
        browse_btn.setStyleSheet("background-color: #555; color: white;")
        browse_btn.clicked.connect(self.browse_folder)
        path_layout.addWidget(browse_btn)

        layout.addLayout(path_layout)

        layout.addSpacing(20)

        # Buttons
        btn_layout = QHBoxLayout()

        if lib_id:
            delete_btn = QPushButton("Delete")
            delete_btn.setStyleSheet("background-color: #d9534f; color: white;")
            delete_btn.clicked.connect(self.delete_lib)
            btn_layout.addWidget(delete_btn)

        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("background-color: #555; color: white;")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Save")
        save_btn.setStyleSheet("background-color: #e5a00d; color: #1f2326;")
        save_btn.clicked.connect(self.save_lib)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

        # Load data if editing
        if lib_id:
            self.load_lib_data()

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Library Folder")
        if folder:
            self.path_input.setText(folder)

    def load_lib_data(self):
        lib = database.get_library(self.lib_id)
        if lib:
            # id, name, path, type
            self.name_input.setText(lib[1])
            self.path_input.setText(lib[2])

    def save_lib(self):
        name = self.name_input.text()
        path = self.path_input.text()
        lib_type = "auto" # Default type, since user removed selection

        if not name or not path:
            QMessageBox.warning(self, "Error", "Name and Path are required")
            return

        if self.lib_id:
            # Update
            if database.update_library(self.lib_id, name, path, lib_type):
                self.accept()
            else:
                QMessageBox.critical(self, "Error", "Failed to update library.")
        else:
            # Create
            if database.create_library(name, path, lib_type):
                self.accept()
            else:
                QMessageBox.critical(self, "Error", "Failed to create library.")

    def delete_lib(self):
        confirm = QMessageBox.question(self, "Confirm Delete",
                                     "Are you sure you want to delete this library?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            database.delete_library(self.lib_id)
            self.accept()

class LibraryRow(QFrame):
    def __init__(self, lib_id, name, path, lib_type, parent_settings):
        super().__init__()
        self.lib_id = lib_id
        self.parent_settings = parent_settings

        self.setStyleSheet("""
            LibraryRow {
                background-color: #282a2d;
                border-radius: 6px;
            }
            LibraryRow:hover {
                background-color: #323538;
            }
        """)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        # Generic Icon
        icon_lbl = QLabel("📁")
        icon_lbl.setStyleSheet("font-size: 24px; background: transparent;")
        layout.addWidget(icon_lbl)

        # Info
        info_layout = QVBoxLayout()
        name_lbl = QLabel(name)
        name_lbl.setStyleSheet("color: #fff; font-weight: bold; font-size: 16px; border: none; background: transparent;")
        path_lbl = QLabel(path)
        path_lbl.setStyleSheet("color: #aaa; font-size: 12px; border: none; background: transparent;")

        info_layout.addWidget(name_lbl)
        info_layout.addWidget(path_lbl)
        layout.addLayout(info_layout)

        layout.addStretch()

        # Edit Icon
        edit_lbl = QLabel("✎")
        edit_lbl.setStyleSheet("color: #e0e0e0; background: transparent; font-size: 16px;")
        layout.addWidget(edit_lbl)

    def mousePressEvent(self, event):
        self.parent_settings.open_lib_dialog(self.lib_id)

class AddLibraryRow(QFrame):
    def __init__(self, parent_settings):
        super().__init__()
        self.parent_settings = parent_settings

        self.setStyleSheet("""
            AddLibraryRow {
                background-color: transparent;
                border: 1px dashed #555;
                border-radius: 6px;
            }
            AddLibraryRow:hover {
                background-color: #282a2d;
                border-color: #e5a00d;
            }
        """)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        icon_lbl = QLabel("➕")
        icon_lbl.setStyleSheet("font-size: 20px; background: transparent; color: #e5a00d;")
        layout.addWidget(icon_lbl)

        text_lbl = QLabel("Add Library")
        text_lbl.setStyleSheet("color: #e5a00d; font-weight: bold; font-size: 16px; border: none; background: transparent;")
        layout.addWidget(text_lbl)

        layout.addStretch()

    def mousePressEvent(self, event):
        self.parent_settings.open_lib_dialog(None)

class LibrariesSettings(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("Libraries")
        title.setStyleSheet("color: #e0e0e0; font-size: 24px; font-weight: bold; margin-bottom: 20px;")
        layout.addWidget(title)

        layout.addWidget(QLabel("Manage media libraries here.", styleSheet="color: #a0a0a0; margin-bottom: 10px;"))

        # Libraries List Container
        self.libs_list_layout = QVBoxLayout()
        self.libs_list_layout.setSpacing(5)
        layout.addLayout(self.libs_list_layout)

        layout.addStretch()

        # Load libraries
        self.refresh_libs_list()

    def refresh_libs_list(self):
        # Clear existing
        while self.libs_list_layout.count():
            child = self.libs_list_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        libs = database.get_all_libraries()
        for lib in libs:
            # id, name, path, type
            row = LibraryRow(lib[0], lib[1], lib[2], lib[3], self)
            self.libs_list_layout.addWidget(row)

        # Add "Add Library" row at the end
        add_row = AddLibraryRow(self)
        self.libs_list_layout.addWidget(add_row)

    def open_lib_dialog(self, lib_id):
        dialog = LibraryDialog(self, lib_id)
        if dialog.exec():
            self.refresh_libs_list()
