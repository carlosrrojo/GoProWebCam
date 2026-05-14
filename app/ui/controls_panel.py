from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QComboBox, QGroupBox
from PyQt6.QtCore import pyqtSignal

class ControlsPanel(QWidget):
    connect_clicked = pyqtSignal()
    start_stream_clicked = pyqtSignal()
    stop_stream_clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Connection Group
        conn_group = QGroupBox("Connection")
        conn_layout = QVBoxLayout()
        self.connect_btn = QPushButton("Detect Camera")
        self.connect_btn.setObjectName("connectBtn")
        self.connect_btn.clicked.connect(self.connect_clicked.emit)
        conn_layout.addWidget(self.connect_btn)
        conn_group.setLayout(conn_layout)
        layout.addWidget(conn_group)
        
        # Streaming Group
        stream_group = QGroupBox("Streaming")
        stream_layout = QVBoxLayout()
        self.start_btn = QPushButton("Start Stream")
        self.start_btn.setObjectName("startBtn")
        self.start_btn.setEnabled(False)
        self.start_btn.clicked.connect(self.start_stream_clicked.emit)
        
        self.stop_btn = QPushButton("Stop Stream")
        self.stop_btn.setObjectName("stopBtn")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_stream_clicked.emit)
        
        stream_layout.addWidget(self.start_btn)
        stream_layout.addWidget(self.stop_btn)
        stream_group.setLayout(stream_layout)
        layout.addWidget(stream_group)
        
        # Settings Group
        settings_group = QGroupBox("Settings")
        settings_layout = QVBoxLayout()
        settings_layout.addWidget(QLabel("Preset:"))
        self.preset_combo = QComboBox()
        self.preset_combo.addItems(["Webcam (1080p)", "Webcam (720p)"])
        settings_layout.addWidget(self.preset_combo)
        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)
        
        layout.addStretch()
        self.setLayout(layout)

    def set_connected(self, connected: bool):
        self.start_btn.setEnabled(connected)
        self.connect_btn.setText("Connected" if connected else "Detect Camera")
        self.connect_btn.setEnabled(not connected)

    def set_streaming(self, streaming: bool):
        self.start_btn.setEnabled(not streaming)
        self.stop_btn.setEnabled(streaming)
