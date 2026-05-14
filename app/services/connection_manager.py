import asyncio
import structlog
from typing import Optional, Callable
from app.camera.client import GoProClient
from app.utils.networking import find_gopro_interface, get_gopro_ip
from app.camera.discovery import discover_gopro_mdns

logger = structlog.get_logger(__name__)

class ConnectionManager:
    def __init__(self):
        self.camera_ip = None
        self.client: Optional[GoProClient] = None
        self._on_connected_callbacks = []
        self._on_disconnected_callbacks = []
        self._is_connected = False
        self._monitor_task = None

    def on_connected(self, callback: Callable[[str], None]):
        self._on_connected_callbacks.append(callback)

    def on_disconnected(self, callback: Callable[[], None]):
        self._on_disconnected_callbacks.append(callback)

    async def start_monitoring(self):
        if self._monitor_task:
            return
        self._monitor_task = asyncio.create_task(self._monitor_loop())

    async def _monitor_loop(self):
        while True:
            if not self._is_connected:
                await self.try_connect()
            else:
                # Check health
                if self.client:
                    success = await self.client.send_keep_alive()
                    if not success:
                        logger.warning("camera_health_check_failed")
                        self._handle_disconnect()
            await asyncio.sleep(5.0)

    async def try_connect(self) -> bool:
        logger.debug("attempting_camera_discovery")
        # Try USB
        iface, iface_ip = find_gopro_interface()
        ip = get_gopro_ip(iface_ip)
        
        if ip:
            logger.info("usb_interface_detected", interface=iface, ip=ip)
        else:
            logger.debug("usb_interface_not_found_trying_mdns")
            ip = await asyncio.to_thread(discover_gopro_mdns, timeout=2.0)
            
        if ip:
            logger.info("camera_ip_resolved", ip=ip)
            client = GoProClient(ip)
            info = await client.get_info()
            if info:
                self.camera_ip = ip
                self.client = client
                self._is_connected = True
                model = info.get("info", {}).get("model_name", "GoPro")
                logger.info("camera_ready", model=model)
                for cb in self._on_connected_callbacks:
                    cb(model)
                return True
            else:
                logger.warning("camera_info_failed", ip=ip)
        else:
            from app.utils.networking import check_mtp_mode
            if check_mtp_mode():
                logger.warning("gopro_found_in_mtp_mode", 
                               hint="Change USB Connection to 'GoPro Connect' or 'Webcam' in Camera Preferences")
            else:
                logger.debug("no_camera_discovered")
        return False

    def _handle_disconnect(self):
        self._is_connected = False
        self.client = None
        for cb in self._on_disconnected_callbacks:
            cb()
        logger.info("camera_disconnected")
