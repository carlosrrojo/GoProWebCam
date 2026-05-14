STYLE_SHEET = """
QMainWindow {
    background-color: #121212;
}

QWidget {
    color: #E0E0E0;
    font-family: 'Segoe UI', 'Roboto', 'Arial';
    font-size: 14px;
}

QGroupBox {
    border: 2px solid #333333;
    border-radius: 8px;
    margin-top: 20px;
    padding-top: 10px;
    font-weight: bold;
    color: #BB86FC;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 5px;
}

QPushButton {
    background-color: #1F1F1F;
    border: 1px solid #333333;
    border-radius: 6px;
    padding: 10px;
    color: #E0E0E0;
    min-width: 120px;
}

QPushButton:hover {
    background-color: #2D2D2D;
    border-color: #BB86FC;
}

QPushButton:pressed {
    background-color: #3D3D3D;
}

QPushButton:disabled {
    color: #555555;
    background-color: #1A1A1A;
    border-color: #222222;
}

QPushButton#connectBtn {
    background-color: #3700B3;
    font-weight: bold;
}

QPushButton#startBtn {
    background-color: #03DAC6;
    color: #000000;
    font-weight: bold;
}

QPushButton#stopBtn {
    background-color: #CF6679;
    color: #000000;
    font-weight: bold;
}

QComboBox {
    background-color: #1F1F1F;
    border: 1px solid #333333;
    border-radius: 4px;
    padding: 5px;
    color: #E0E0E0;
}

QStatusBar {
    background-color: #1E1E1E;
    color: #999999;
}

QLabel {
    color: #B0B0B0;
}
"""
