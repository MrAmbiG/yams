import sys
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget,
                             QToolBar, QLabel, QLineEdit, QSizePolicy, QStyle,
                             QToolButton, QStackedWidget, QPushButton, QFormLayout,
                             QMessageBox, QHBoxLayout, QListWidget)
from PyQt6.QtCore import Qt, QSize, QProcess
from PyQt6.QtGui import QAction, QFont, QIcon
import database

# Import settings pages
from settings.general import GeneralSettings
from settings.users import UsersSettings
from settings.libraries import LibrariesSettings
from home import HomePage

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

        # Navigation History Stacks
        self.history_back = [] # Stores (widget_instance, data_dict)
        self.history_forward = []

        # Apply Dark Theme (Plex-like)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1f2326;
            }
            QToolBar {
                background-color: #282a2d;
                border-bottom: 1px solid #3e4144;
                spacing: 8px; /* Slightly tighter pacing */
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
            /* Nav Buttons */
            QToolButton#NavButton {
                color: #e0e0e0;
                background-color: transparent;
                border: none;
                padding: 5px;
                border-radius: 4px;
            }
            QToolButton#NavButton:disabled {
                color: #555; /* Dimmed when disabled */
            }
            QToolButton#NavButton:hover {
                background-color: #3e4144;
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
        toolbar.setIconSize(QSize(20, 20)) # Ensure standard icon size
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, toolbar)

        # Left Spacer
        spacer_left = QWidget()
        spacer_left.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer_left)

        # Back Button (Icon)
        self.back_btn = QToolButton()
        self.back_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowBack))
        self.back_btn.setObjectName("NavButton")
        self.back_btn.setToolTip("Back")
        self.back_btn.clicked.connect(self.go_back)
        self.back_btn.setEnabled(False)
        toolbar.addWidget(self.back_btn)

        # Forward Button (Icon)
        self.forward_btn = QToolButton()
        self.forward_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowForward))
        self.forward_btn.setObjectName("NavButton")
        self.forward_btn.setToolTip("Forward")
        self.forward_btn.clicked.connect(self.go_forward)
        self.forward_btn.setEnabled(False)
        toolbar.addWidget(self.forward_btn)

        # Refresh Button (Icon)
        self.refresh_btn = QToolButton()
        self.refresh_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        self.refresh_btn.setObjectName("NavButton")
        self.refresh_btn.setToolTip("Refresh")
        self.refresh_btn.clicked.connect(self.refresh_current_view)
        toolbar.addWidget(self.refresh_btn)

        # Loading Indicator (Hidden by default)
        self.loading_indicator = QLabel("⟳")
        self.loading_indicator.setStyleSheet("""
            color: #e5a00d;
            font-size: 18px;
            font-weight: bold;
            margin-left: 5px;
        """)
        self.loading_indicator.setVisible(False)
        toolbar.addWidget(self.loading_indicator)

        # Brand "yams" (Acts as Home)
        brand_label = QLabel("yams")
        brand_label.setStyleSheet("""
            font-family: 'Segoe Script', 'Brush Script MT', 'Lucida Handwriting', cursive;
            font-size: 16px;
            font-weight: bold;
            color: #e5a00d;
            margin-left: 10px;
            margin-right: 15px;
        """)
        brand_label.setCursor(Qt.CursorShape.PointingHandCursor)
        brand_label.mousePressEvent = self.go_home_click
        toolbar.addWidget(brand_label)

        # Search Bar
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Search...")
        self.search_bar.setFixedWidth(250)
        toolbar.addWidget(self.search_bar)

        # Settings Button (Unicode Gear)
        settings_btn = QToolButton()
        settings_btn.setText("⚙")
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
        self.home_page = HomePage()

        # -- Page 2: Settings --
        self.settings_page = SettingsPage()

        # -- Page 3: Create User --
        self.create_user_page = CreateUserPage(self)

        # Add pages to stack
        self.stacked_widget.addWidget(self.home_page)
        self.stacked_widget.addWidget(self.settings_page)
        self.stacked_widget.addWidget(self.create_user_page)

        # Show Home by default
        self.current_page = self.home_page
        self.stacked_widget.setCurrentWidget(self.home_page)

    def navigate_to(self, widget, add_to_history=True):
        if self.current_page == widget:
            return

        if add_to_history:
            self.history_back.append(self.current_page)
            # Clear forward history on new navigation
            self.history_forward.clear()

        self.current_page = widget
        self.stacked_widget.setCurrentWidget(widget)
        self.update_nav_buttons()

    def go_back(self):
        if self.history_back:
            # Push current to forward
            self.history_forward.append(self.current_page)
            # Pop previous
            prev_widget = self.history_back.pop()

            self.current_page = prev_widget
            self.stacked_widget.setCurrentWidget(prev_widget)
            self.update_nav_buttons()

    def go_forward(self):
        if self.history_forward:
            # Push current to back
            self.history_back.append(self.current_page)
            # Pop next
            next_widget = self.history_forward.pop()

            self.current_page = next_widget
            self.stacked_widget.setCurrentWidget(next_widget)
            self.update_nav_buttons()

    def update_nav_buttons(self):
        self.back_btn.setEnabled(len(self.history_back) > 0)
        self.forward_btn.setEnabled(len(self.history_forward) > 0)

    def refresh_current_view(self):
        # Trigger async scan via separate process (non-blocking GUI)
        if not hasattr(self, 'scan_process'):
             self.scan_process = QProcess()
             self.scan_process.finished.connect(self.on_scan_finished)

        if self.scan_process.state() == QProcess.ProcessState.NotRunning:
             print("Starting background scan process...")
             self.loading_indicator.setVisible(True)

             # Run scanner.py using the same python interpreter
             scanner_script = os.path.join(os.path.dirname(__file__), 'scanner.py')
             self.scan_process.start(sys.executable, [scanner_script])
        else:
             print("Scan process already running.")

    def on_scan_finished(self, exitCode, exitStatus): # Modified to accept exitCode and exitStatus
        print(f"Scan process finished with exit code {exitCode} and status {exitStatus}, refreshing views.")
        self.loading_indicator.setVisible(False)

        if self.current_page == self.settings_page:
            self.settings_page.refresh_users_list()
            self.settings_page.libs_page.refresh_libs_list()

        # If on home page, reloading current page would be good
        if isinstance(self.current_page, HomePage):
            # Hack: toggle page to force redraw if needed, or implement refresh in HomePage
            # For now, this is enough since the DB is updated.
            pass

    # -- Nav Handlers --

    def go_home_click(self, event):
        self.navigate_to(self.home_page)

    def go_home(self, event):
        self.navigate_to(self.home_page)

    def handle_settings_click(self):
        if database.user_exists():
            self.go_actual_settings()
        else:
            self.navigate_to(self.create_user_page)

    def go_actual_settings(self):
        self.settings_page.refresh_users_list()
        self.settings_page.libs_page.refresh_libs_list()
        self.navigate_to(self.settings_page)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()

    # Start scan in background after window load
    window.refresh_current_view()

    window.show()

    sys.exit(app.exec())
