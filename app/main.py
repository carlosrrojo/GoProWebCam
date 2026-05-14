import sys
import asyncio
import structlog
from PyQt6.QtWidgets import QApplication
from qasync import QEventLoop
from app.ui.main_window import MainWindow
from app.camera.client import GoProClient
from app.camera.keep_alive import KeepAliveService
from app.streaming.gst_player import GStreamerPlayer
from app.services.connection_manager import ConnectionManager

# Configure logging
structlog.configure(
    processors=[
        structlog.dev.ConsoleRenderer()
    ]
)
logger = structlog.get_logger()

class GoProApp:
    def __init__(self, window: MainWindow):
        self.window = window
        self.conn_manager = ConnectionManager()
        self.keep_alive = None
        self.player = GStreamerPlayer()

        # Connect signals
        self.window.controls_panel.connect_clicked.connect(self.on_connect_clicked)
        self.window.controls_panel.start_stream_clicked.connect(self.on_start_stream_clicked)
        self.window.controls_panel.stop_stream_clicked.connect(self.on_stop_stream_clicked)

        # Connect manager callbacks
        self.conn_manager.on_connected(self.on_camera_found)
        self.conn_manager.on_disconnected(self.on_camera_lost)

    def on_connect_clicked(self):
        asyncio.create_task(self.conn_manager.try_connect())

    def on_camera_found(self, model: str):
        self.window.log(f"Camera found: {model}")
        self.window.update_status(f"Found {model}", connected=True)
        self.window.controls_panel.set_connected(True)
        
        # Start Keep Alive
        if self.conn_manager.client:
            self.keep_alive = KeepAliveService(self.conn_manager.client)
            asyncio.create_task(self.keep_alive.start())

    def on_camera_lost(self):
        self.window.log("Camera connection lost.")
        self.window.update_status("Connection lost", connected=False)
        self.window.controls_panel.set_connected(False)
        self.window.controls_panel.set_streaming(False)
        if self.player:
            self.player.stop()
        if self.keep_alive:
            asyncio.create_task(self.keep_alive.stop())

    def on_start_stream_clicked(self):
        asyncio.create_task(self.start_streaming())

    async def start_streaming(self):
        if not self.conn_manager.client:
            return
            
        self.window.log("Requesting webcam mode...")
        self.window.update_status("Starting stream...")
        success = await self.conn_manager.client.start_webcam()
        
        if success:
            self.window.log("Webcam mode started successfully. Waiting for RTSP server...")
            await asyncio.sleep(2.0)
            rtsp_url = f"rtsp://{self.conn_manager.camera_ip}:554/live"
            self.window.log(f"Connecting to RTSP: {rtsp_url}")
            xid = self.window.video_widget.get_window_id()
            self.player.build_pipeline(rtsp_url, xid, error_callback=self.window.log)
            self.player.play()
            
            self.window.controls_panel.set_streaming(True)
            self.window.update_status("Streaming live", connected=True)
        else:
            self.window.update_status("Failed to start webcam mode.", connected=True)

    def on_stop_stream_clicked(self):
        asyncio.create_task(self.stop_streaming())

    async def stop_streaming(self):
        if self.player:
            self.player.stop()
            
        if self.conn_manager.client:
            await self.conn_manager.client.stop_webcam()
            
        self.window.controls_panel.set_streaming(False)
        self.window.update_status("Stream stopped", connected=True)

    async def shutdown(self):
        if self.keep_alive:
            await self.keep_alive.stop()
        if self.conn_manager.client:
            await self.conn_manager.client.close()
        if self.player:
            self.player.stop()

def main():
    app = QApplication(sys.argv)
    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    window = MainWindow()
    window.show()

    gopro_app = GoProApp(window)
    window.log("System initialized. Monitoring for GoPro via USB/mDNS...")

    # Start automatic monitoring in background
    loop.create_task(gopro_app.conn_manager.start_monitoring())

    with loop:
        try:
            loop.run_forever()
        except KeyboardInterrupt:
            pass
        finally:
            loop.run_until_complete(gopro_app.shutdown())

if __name__ == "__main__":
    main()
