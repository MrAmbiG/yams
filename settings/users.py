from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
                             QToolButton, QDialog, QLineEdit, QCheckBox, QMessageBox, QFrame)
from PyQt6.QtCore import Qt
import database

class UserDialog(QDialog):
    def __init__(self, parent=None, user_id=None):
        super().__init__(parent)
        self.user_id = user_id
        self.setWindowTitle("Add User" if user_id is None else "Edit User")
        self.setFixedWidth(400)
        self.setStyleSheet("""
            QDialog { background-color: #282a2d; color: #e0e0e0; }
            QLabel { color: #e0e0e0; font-size: 14px; }
            QLineEdit {
                padding: 8px; border-radius: 4px; border: 1px solid #555;
                color: #fff; background-color: #3e4144;
            }
            QCheckBox { color: #e0e0e0; font-size: 14px; }
            QPushButton {
                padding: 8px; border-radius: 4px; font-weight: bold;
            }
        """)

        layout = QVBoxLayout(self)

        # Username
        layout.addWidget(QLabel("Username"))
        self.username_input = QLineEdit()
        layout.addWidget(self.username_input)

        # Password
        layout.addWidget(QLabel("Password" + (" (Leave blank to keep unchanged)" if user_id else "")))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password_input)

        # Is Admin
        self.admin_cb = QCheckBox("Administrator")
        layout.addWidget(self.admin_cb)

        layout.addSpacing(20)

        # Buttons
        btn_layout = QHBoxLayout()

        if user_id:
            delete_btn = QPushButton("Delete User")
            delete_btn.setStyleSheet("background-color: #d9534f; color: white;")
            delete_btn.clicked.connect(self.delete_user)
            btn_layout.addWidget(delete_btn)

        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("background-color: #555; color: white;")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Save")
        save_btn.setStyleSheet("background-color: #e5a00d; color: #1f2326;")
        save_btn.clicked.connect(self.save_user)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

        # Load data if editing
        if user_id:
            self.load_user_data()

    def load_user_data(self):
        user = database.get_user(self.user_id)
        if user:
            self.username_input.setText(user[1])
            self.admin_cb.setChecked(bool(user[2]))

    def save_user(self):
        username = self.username_input.text()
        password = self.password_input.text()
        is_admin = self.admin_cb.isChecked()

        if not username:
            QMessageBox.warning(self, "Error", "Username is required")
            return

        if self.user_id:
            # Update
            if database.update_user(self.user_id, username, password if password else None, is_admin):
                self.accept()
            else:
                QMessageBox.critical(self, "Error", "Failed to update user. Username might be taken.")
        else:
            # Create
            if not password:
                QMessageBox.warning(self, "Error", "Password is required for new users")
                return

            if database.create_user(username, password, is_admin):
                self.accept()
            else:
                QMessageBox.critical(self, "Error", "Failed to create user. Username might be taken.")

    def delete_user(self):
        confirm = QMessageBox.question(self, "Confirm Delete",
                                     "Are you sure you want to delete this user?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            database.delete_user(self.user_id)
            self.accept()

class UserRow(QFrame):
    def __init__(self, user_id, username, is_admin, parent_settings):
        super().__init__()
        self.user_id = user_id
        self.parent_settings = parent_settings

        self.setStyleSheet("""
            UserRow {
                background-color: #282a2d;
                border-radius: 6px;
            }
            UserRow:hover {
                background-color: #323538;
            }
        """)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        # Avatar (Letter)
        avatar = QLabel(username[0].upper())
        avatar.setFixedSize(40, 40)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setStyleSheet("""
            background-color: #e5a00d;
            color: #1f2326;
            font-weight: bold;
            font-size: 20px;
            border-radius: 20px;
        """)
        layout.addWidget(avatar)

        # Info
        info_layout = QVBoxLayout()
        name_lbl = QLabel(username)
        name_lbl.setStyleSheet("color: #fff; font-weight: bold; font-size: 16px; border: none; background: transparent;")
        role_lbl = QLabel("Admin" if is_admin else "User")
        role_lbl.setStyleSheet("color: #aaa; font-size: 12px; border: none; background: transparent;")

        info_layout.addWidget(name_lbl)
        info_layout.addWidget(role_lbl)
        layout.addLayout(info_layout)

        layout.addStretch()

        # Edit Icon
        edit_lbl = QLabel("✎")
        edit_lbl.setStyleSheet("color: #e0e0e0; background: transparent; font-size: 16px;")
        layout.addWidget(edit_lbl)

    def mousePressEvent(self, event):
        self.parent_settings.open_user_dialog(self.user_id)


class UsersSettings(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("Users")
        title.setStyleSheet("color: #e0e0e0; font-size: 24px; font-weight: bold; margin-bottom: 20px;")
        layout.addWidget(title)

        desc = QLabel("Manage accounts and access.")
        desc.setStyleSheet("color: #a0a0a0; font-size: 14px; margin-bottom: 10px;")
        layout.addWidget(desc)

        # Users List Container
        self.users_list_layout = QVBoxLayout()
        self.users_list_layout.setSpacing(5)
        layout.addLayout(self.users_list_layout)

        # Add User Button
        add_user_btn = QPushButton("Add User")
        add_user_btn.setFixedWidth(120)
        add_user_btn.setStyleSheet("""
            QPushButton {
                background-color: #e5a00d;
                color: #1f2326;
                font-weight: bold;
                padding: 8px;
                border-radius: 4px;
                margin-top: 20px;
            }
            QPushButton:hover {
                background-color: #ffb700;
            }
        """)
        add_user_btn.clicked.connect(lambda: self.open_user_dialog(None))
        layout.addWidget(add_user_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        layout.addStretch()

        # Load users
        self.refresh_users_list()

    def refresh_users_list(self):
        # Clear existing items
        while self.users_list_layout.count():
            child = self.users_list_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        users = database.get_all_users()
        for user in users:
            uid, username, is_admin = user
            row = UserRow(uid, username, is_admin, self)
            self.users_list_layout.addWidget(row)

    def open_user_dialog(self, user_id):
        dialog = UserDialog(self, user_id)
        if dialog.exec():
            # If changed, refresh list
            self.refresh_users_list()
