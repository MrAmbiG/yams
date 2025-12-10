from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QTreeWidget, QTreeWidgetItem, QScrollArea, QFrame, QGridLayout, QLayout, QSizePolicy)
from PyQt6.QtCore import Qt, QSize, QPoint, QRect
from PyQt6.QtGui import QIcon, QPixmap, QColor, QPainter

class FlowLayout(QLayout):
    """
    Standard PyQt Flow Layout (Auto-wrap/Responsive Grid)
    Mimics CSS flex-wrap or grid auto-fill.
    """
    def __init__(self, parent=None, margin=0, spacing=-1):
        super(FlowLayout, self).__init__(parent)
        if parent is not None:
            self.setContentsMargins(margin, margin, margin, margin)
        self.setSpacing(spacing)
        self.itemList = []

    def __del__(self):
        item = self.takeAt(0)
        while item:
            item = self.takeAt(0)

    def addItem(self, item):
        self.itemList.append(item)

    def count(self):
        return len(self.itemList)

    def itemAt(self, index):
        if index >= 0 and index < len(self.itemList):
            return self.itemList[index]
        return None

    def takeAt(self, index):
        if index >= 0 and index < len(self.itemList):
            return self.itemList.pop(index)
        return None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        height = self.doLayout(QRect(0, 0, width, 0), True)
        return height

    def setGeometry(self, rect):
        super(FlowLayout, self).setGeometry(rect)
        self.doLayout(rect, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for item in self.itemList:
            size = size.expandedTo(item.minimumSize())
        size += QSize(2 * self.contentsMargins().top(), 2 * self.contentsMargins().top())
        return size

    def doLayout(self, rect, testOnly):
        x = rect.x()
        y = rect.y()
        lineHeight = 0
        spacing = self.spacing()

        for item in self.itemList:
            wid = item.widget()
            spaceX = spacing + wid.style().layoutSpacing(QSizePolicy.ControlType.PushButton, QSizePolicy.ControlType.PushButton, Qt.Orientation.Horizontal)
            spaceY = spacing + wid.style().layoutSpacing(QSizePolicy.ControlType.PushButton, QSizePolicy.ControlType.PushButton, Qt.Orientation.Vertical)

            nextX = x + item.sizeHint().width() + spaceX
            if nextX - spaceX > rect.right() and lineHeight > 0:
                x = rect.x()
                y = y + lineHeight + spaceY
                nextX = x + item.sizeHint().width() + spaceX
                lineHeight = 0

            if not testOnly:
                item.setGeometry(QRect(QPoint(x, y), item.sizeHint()))

            x = nextX
            lineHeight = max(lineHeight, item.sizeHint().height())

        return y + lineHeight - rect.y()

class MediaCard(QFrame):
    """A simple placeholder card for media items (thumbnail + title)"""
    def __init__(self, title, color="#3e4144", width=150, height=200):
        super().__init__()
        self.setFixedSize(width, height)
        self.setStyleSheet(f"""
            MediaCard {{
                background-color: {color};
                border-radius: 8px;
            }}
            MediaCard:hover {{
                background-color: #505356;
            }}
        """)

        layout = QVBoxLayout(self)

        # Placeholder Image Area (Top 80%)
        img_placeholder = QLabel()
        img_placeholder.setStyleSheet("background-color: rgba(0,0,0,0.2); border-radius: 4px;")
        img_placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        img_placeholder.setText("IMG")
        layout.addWidget(img_placeholder, stretch=4)

        # Title Area (Bottom 20%)
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: #e0e0e0; font-weight: bold; font-size: 12px; background: transparent;")
        title_lbl.setWordWrap(True)
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_lbl, stretch=1)

# Import database
import database

class MediaSectionPage(QWidget):
    """
    Generic Page Template:
    - Title
    - "Recently Added" Section (Flow Layout / Responsive)
    - "All Content" Section (Flow Layout / Responsive)
    """
    def __init__(self, title, item_type="Media"):
        super().__init__()

        # Determine DB Type
        db_type = 'video' # Default
        t_low = title.lower()
        if 'music' in t_low or 'audio' in t_low: db_type = 'audio'
        elif 'photo' in t_low or 'image' in t_low or 'face' in t_low or 'place' in t_low or 'album' in t_low: db_type = 'image'
        elif 'book' in t_low or 'comic' in t_low or 'novel' in t_low: db_type = 'book'
        elif 'movie' in t_low or 'serial' in t_low or 'video' in t_low: db_type = 'video'

        # Main Layout (Scrollable Page)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background-color: transparent; border: none;")

        content_widget = QWidget()
        content_widget.setStyleSheet("background-color: #1f2326;")
        self.content_layout = QVBoxLayout(content_widget)
        self.content_layout.setContentsMargins(30, 30, 30, 30)
        self.content_layout.setSpacing(20)

        # Page Title
        page_title = QLabel(title)
        page_title.setStyleSheet("color: #e0e0e0; font-size: 32px; font-weight: bold;")
        self.content_layout.addWidget(page_title)

        # --- Recently Added Section ---
        self.add_section_header(f"Recently Added {item_type}")

        recent_container = QWidget()
        recent_layout = FlowLayout(recent_container, spacing=15)

        # Fetch Recent Items
        recent_items = database.get_recent_media(db_type, limit=11)
        if not recent_items:
            recent_layout.addWidget(QLabel("No items found. Add a library in Settings.", styleSheet="color: #777;"))
        else:
            for item in recent_items:
                # item: (id, filename, path)
                card = MediaCard(item[1], color="#445566")
                card.setToolTip(item[2]) # Screen tip shows full path
                recent_layout.addWidget(card)

        self.content_layout.addWidget(recent_container)

        # --- All Content Grid ---
        self.add_section_header(f"All {item_type}")

        grid_container = QWidget()
        grid_layout = FlowLayout(grid_container, spacing=15)

        # Fetch All Items
        all_items = database.get_all_media(db_type)
        if not all_items:
             grid_layout.addWidget(QLabel("No items found.", styleSheet="color: #777;"))
        else:
            for item in all_items:
                card = MediaCard(item[1])
                card.setToolTip(item[2])
                grid_layout.addWidget(card)

        self.content_layout.addWidget(grid_container)

        self.content_layout.addStretch() # Push everything up

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)

    def add_section_header(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet("color: #e5a00d; font-size: 20px; font-weight: bold; margin-top: 20px;")
        self.content_layout.addWidget(lbl)

class HomePage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # --- Left Sidebar (Tree) ---
        self.sidebar = QTreeWidget()
        self.sidebar.setHeaderHidden(True)
        self.sidebar.setFixedWidth(250)
        self.sidebar.setIndentation(20)
        self.sidebar.setStyleSheet("""
            QTreeWidget {
                background-color: #282a2d;
                border: none;
                border-right: 1px solid #3e4144;
                color: #e0e0e0;
                font-size: 14px;
                padding-top: 10px;
                outline: none;
            }
            QTreeWidget::item {
                padding: 8px 10px;
                border-left: 3px solid transparent;
            }
            QTreeWidget::item:hover {
                background-color: #323538;
            }
            QTreeWidget::item:selected {
                background-color: #3e4144;
                border-left: 3px solid #e5a00d;
                font-weight: bold;
                color: #ffffff;
            }
        """)

        layout.addWidget(self.sidebar)

        # --- Content Area ---
        self.content_stack = QWidget() # Will hold the layouts
        self.content_layout = QVBoxLayout(self.content_stack) # Use a layout we can replace content in
        self.content_layout.setContentsMargins(0,0,0,0)

        # Default Welcome Page
        self.welcome_widget = QLabel("Select a library from the left.")
        self.welcome_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.welcome_widget.setStyleSheet("color: #777; font-size: 18px;")
        self.content_layout.addWidget(self.welcome_widget)

        layout.addWidget(self.content_stack)

        # Populate Tree
        self.populate_sidebar()

        # Connect Selection
        self.sidebar.itemClicked.connect(self.on_item_clicked)

    def populate_sidebar(self):
        # Helper to create items
        def add_item(parent, text, data_key=None):
            if parent is None:
                item = QTreeWidgetItem(self.sidebar)
            else:
                item = QTreeWidgetItem(parent)
            item.setText(0, text)
            # Store the simple page title/type in the item's data for now
            # In a real app, this would be an ID or object
            if data_key:
                item.setData(0, Qt.ItemDataRole.UserRole, data_key)
            else:
                 item.setData(0, Qt.ItemDataRole.UserRole, text)
            return item

        # Video
        video = add_item(None, "Video")
        add_item(video, "Movies")
        add_item(video, "Serials")
        video.setExpanded(True)

        # Audio
        audio = add_item(None, "Audio")
        add_item(audio, "Music")
        add_item(audio, "Audiobooks")
        audio.setExpanded(True)

        # Images
        images = add_item(None, "Images")
        add_item(images, "Photos", "Photos")
        add_item(images, "Albums", "Albums")
        add_item(images, "Faces", "Faces")
        add_item(images, "Places", "Places")
        images.setExpanded(True)

        # Books
        books = add_item(None, "Books")

        textbooks = add_item(books, "Textbooks") # Sub-parent
        add_item(textbooks, "Comics")
        add_item(textbooks, "Novels")
        add_item(textbooks, "Graphic Novels")

        add_item(books, "Audiobooks (Books)") # Distinguish from Audio -> Audiobooks

        books.setExpanded(True)
        textbooks.setExpanded(True)

    def on_item_clicked(self, item, column):
        page_title = item.data(0, Qt.ItemDataRole.UserRole)

        # Logic to decide what page to show
        # For now, we use our generic MediaSectionPage for everything

        # Clear current content
        if self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        # Create new page
        new_page = MediaSectionPage(page_title, item_type=page_title[:-1] if page_title.endswith('s') else page_title)
        self.content_layout.addWidget(new_page)
