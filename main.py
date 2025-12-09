import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget,
                             QToolBar, QLabel, QLineEdit, QSizePolicy, QStyle,
                             QToolButton, QStackedWidget, QPushButton, QFormLayout,
                             QMessageBox, QHBoxLayout, QListWidget)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QFont
import database

# Import settings pages
from settings.general import GeneralSettings
from settings.users import UsersSettings
from settings.libraries import LibrariesSettings

class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()
        # Main horizontal layout to split sidebar and content
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- Left Pane (Sidebar) ---
        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(250)
        self.sidebar.setStyleSheet("""
            QListWidget {
                background-color: #282a2d;
                border: none;
                border-right: 1px solid #3e4144;
                padding-top: 20px;
                outline: none;
            }
            QListWidget::item {
                color: #e0e0e0;
                padding: 15px 20px;
                font-size: 14px;
                border-left: 3px solid transparent;
            }
            QListWidget::item:selected {
                background-color: #3e4144;
                border-left: 3px solid #e5a00d;
                color: #ffffff;
                font-weight: bold;
            }
            QListWidget::item:hover {
                background-color: #323538;
            }
        """)

        # Add Sidebar Items
        self.sidebar.addItem("General")
        self.sidebar.addItem("Users")
        self.sidebar.addItem("Libraries")

        main_layout.addWidget(self.sidebar)

        # --- Right Pane (Content) ---
        content_container = QWidget()
        content_container.setStyleSheet("background-color: #1f2326;")
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(40, 40, 40, 40)

        self.content_stack = QStackedWidget()

        # 1. General Settings Page
        self.general_page = GeneralSettings()

        # 2. Users Settings Page
        self.users_page = UsersSettings()

        # 3. Libraries Page
        self.libs_page = LibrariesSettings()


        self.content_stack.addWidget(self.general_page)
        self.content_stack.addWidget(self.users_page)
        self.content_stack.addWidget(self.libs_page)

        content_layout.addWidget(self.content_stack)
        main_layout.addWidget(content_container)

        # Connect sidebar selection to page switch
        self.sidebar.currentRowChanged.connect(self.content_stack.setCurrentIndex)

        # Select first item by default
        self.sidebar.setCurrentRow(0)

    def refresh_users_list(self):
        # Delegate mapping
        if hasattr(self.users_page, 'refresh_users_list'):
            self.users_page.refresh_users_list()


class CreateUserPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        container = QWidget()
        container.setFixedWidth(400)
        container.setStyleSheet("""
            background-color: #282a2d;
            border-radius: 8px;
            padding: 20px;
        """)
        container_layout = QVBoxLayout(container)

        title = QLabel("Create Admin Account")
        title.setStyleSheet("color: #e5a00d; font-size: 20px; font-weight: bold; margin-bottom: 20px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.addWidget(title)

        form_layout = QFormLayout()

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.username_input.setStyleSheet("padding: 8px; border-radius: 4px; border: 1px solid #555; color: #fff;")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet("padding: 8px; border-radius: 4px; border: 1px solid #555; color: #fff;")

        form_layout.addRow(self.username_input)
        form_layout.addRow(self.password_input)

        container_layout.addLayout(form_layout)

        submit_btn = QPushButton("Create Account")
        submit_btn.setStyleSheet("""
            QPushButton {
                background-color: #e5a00d;
                color: #1f2326;
                font-weight: bold;
                padding: 10px;
                border-radius: 4px;
                margin-top: 10px;
            }
            QPushButton:hover {
                background-color: #ffb700;
            }
        """)
        submit_btn.clicked.connect(self.create_account)
        container_layout.addWidget(submit_btn)

        layout.addWidget(container)

    def create_account(self):
        username = self.username_input.text()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(self, "Error", "Please fill in all fields.")
            return

        if database.create_user(username, password):
            QMessageBox.information(self, "Success", "Account created successfully!")
            # After creation, go to settings
            self.main_window.go_actual_settings()
        else:
            QMessageBox.critical(self, "Error", "Could not create account. Username might be taken.")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("yams")
        self.resize(1000, 700)

        # Apply Dark Theme (Plex-like)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1f2326;
            }
            QToolBar {
                background-color: #282a2d;
                border-bottom: 1px solid #3e4144;
                spacing: 10px;
                padding: 10px;
            }
            QLineEdit {
                background-color: #3e4144;
                color: #e0e0e0;
                border: 1px solid #555;
                border-radius: 15px;
                padding: 4px 15px;
                font-size: 14px;
                selection-background-color: #e5a00d;
            }
            /* Settings Button Style */
            QToolButton#SettingsButton {
                color: #e0e0e0;
                background-color: transparent;
                border: none;
                font-size: 18px;
                padding: 0px 5px;
            }
            QToolButton#SettingsButton:hover {
                background-color: #3e4144;
                border-radius: 4px;
                color: #ffffff;
            }
            QMessageBox {
                background-color: #282a2d;
                color: #e0e0e0;
            }
            QLabel {
                color: #e0e0e0;
            }
        """)

        # --- Top Navigation Bar ---
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, toolbar)

        # Left Spacer
        spacer_left = QWidget()
        spacer_left.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer_left)

        # Brand "yams"
        brand_label = QLabel("yams")
        brand_label.setStyleSheet("""
            font-family: 'Segoe Script', 'Brush Script MT', 'Lucida Handwriting', cursive;
            font-size: 14px;
            font-weight: bold;
            color: #e5a00d;
            margin-right: 5px;
        """)
        # Make brand clickable to go home
        brand_label.setCursor(Qt.CursorShape.PointingHandCursor)
        brand_label.mousePressEvent = self.go_home
        toolbar.addWidget(brand_label)

        # Search Bar
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Search...")
        self.search_bar.setFixedWidth(250)
        toolbar.addWidget(self.search_bar)

        # Settings Button (Unicode Gear)
        settings_btn = QToolButton()
        settings_btn.setText("⚙") # VS Code/Web style gear: ⚙ or 🔧
        settings_btn.setObjectName("SettingsButton")
        settings_btn.setToolTip("Settings")
        settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        settings_btn.clicked.connect(self.handle_settings_click)
        toolbar.addWidget(settings_btn)

        # Right Spacer (Matches Left Spacer to ensure center alignment)
        spacer_right = QWidget()
        spacer_right.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer_right)

        # --- Central Widget (Stacked) ---
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Use QStackedWidget to switch pages
        self.stacked_widget = QStackedWidget(central_widget)

        # Main Layout
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.stacked_widget)

        # -- Page 1: Home --
        self.home_page = QWidget()
        home_layout = QVBoxLayout(self.home_page)
        placeholder_label = QLabel("Welcome to Yams")
        placeholder_label.setStyleSheet("color: #e0e0e0; font-size: 18px;")
        placeholder_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        home_layout.addWidget(placeholder_label)

        # -- Page 2: Settings --
        self.settings_page = SettingsPage()

        # -- Page 3: Create User --
        self.create_user_page = CreateUserPage(self)

        # Add pages to stack
        self.stacked_widget.addWidget(self.home_page)
        self.stacked_widget.addWidget(self.settings_page)
        self.stacked_widget.addWidget(self.create_user_page)

        # Show Home by default
        self.stacked_widget.setCurrentWidget(self.home_page)

    def go_home(self, event):
        self.stacked_widget.setCurrentWidget(self.home_page)

    def handle_settings_click(self):
        if database.user_exists():
            self.go_actual_settings()
        else:
            self.stacked_widget.setCurrentWidget(self.create_user_page)

    def go_actual_settings(self):
        self.settings_page.refresh_users_list()
        self.settings_page.libs_page.refresh_libs_list()
        self.stacked_widget.setCurrentWidget(self.settings_page)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
