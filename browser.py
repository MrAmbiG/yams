from PyQt6.QtWidgets import QTreeView, QVBoxLayout, QWidget
from PyQt6.QtCore import QDir
from PyQt6.QtGui import QFileSystemModel

class SimpleFileBrowser(QWidget):
    def __init__(self):
        super().__init__()

        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # File System Model
        self.model = QFileSystemModel()
        self.model.setFilter(QDir.Filter.AllEntries | QDir.Filter.NoDotAndDotDot)
        self.model.setRootPath(QDir.rootPath())

        # Tree View
        self.tree = QTreeView()
        self.tree.setModel(self.model)
        self.tree.setRootIndex(self.model.index(QDir.rootPath()))

        self.tree.setColumnWidth(0, 300)
        self.tree.setAnimated(True)
        self.tree.setIndentation(20)
        self.tree.setSortingEnabled(True)

        layout.addWidget(self.tree)
