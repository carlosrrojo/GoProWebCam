from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStatusBar, QLabel
from PyQt6.QtCore import Qt
from app.ui.video_widget import VideoWidget
from app.ui.controls_panel import ControlsPanel
from app.ui.style import STYLE_SHEET

import structlog

# Configure logging
logger = structlog.get_logger()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GoPro USB Streamer Pro")
        self.resize(1100, 700)
        self.setStyleSheet(STYLE_SHEET)
        
        self.init_ui()
        self.init_statusbar()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QHBoxLayout()
        
        # Left side: Video
        self.video_widget = VideoWidget()
        layout.addWidget(self.video_widget, stretch=4)
        
        # Right side: Controls & Logs
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        
        self.controls_panel = ControlsPanel()
        right_layout.addWidget(self.controls_panel)
        
        right_layout.addWidget(QLabel("System Logs:"))
        from PyQt6.QtWidgets import QTextEdit
        self.log_console = QTextEdit()
        self.log_console.setReadOnly(True)
        self.log_console.setStyleSheet("background-color: #1A1A1A; color: #00FF00; font-family: monospace; font-size: 11px;")
        right_layout.addWidget(self.log_console)
        
        right_panel.setLayout(right_layout)
        layout.addWidget(right_panel, stretch=1)
        
        central_widget.setLayout(layout)

    def log(self, message: str):
        self.log_console.append(message)
        logger.info(message)

    def init_statusbar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        self.status_label = QLabel("Disconnected")
        self.status_bar.addPermanentWidget(self.status_label)
        
        self.camera_info_label = QLabel("")
        self.status_bar.addWidget(self.camera_info_label)

    def update_status(self, message: str, connected: bool = False):
        self.status_label.setText("Connected" if connected else "Disconnected")
        self.camera_info_label.setText(message)
