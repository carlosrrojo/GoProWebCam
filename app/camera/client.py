import httpx
import structlog
from typing import Optional, Dict, Any

logger = structlog.get_logger(__name__)

class GoProClient:
    def __init__(self, base_url: str):
        self.base_url = f"http://{base_url}"
        self.client = httpx.AsyncClient(timeout=5.0)

    async def get_info(self) -> Dict[str, Any]:
        """Get camera information."""
        try:
            response = await self.client.get(f"{self.base_url}/gopro/camera/info")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error("get_info_failed", error=str(e))
            return {}

    async def enable_usb_control(self) -> bool:
        """Enable wired USB control."""
        try:
            response = await self.client.get(f"{self.base_url}/gopro/camera/control/wired_usb?p=1")
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error("enable_usb_control_failed", error=str(e))
            return False

    async def send_keep_alive(self) -> bool:
        """Send keep alive signal to prevent camera from sleeping."""
        try:
            response = await self.client.get(f"{self.base_url}/gopro/camera/keep_alive")
            response.raise_for_status()
            return True
        except Exception as e:
            logger.debug("keep_alive_failed", error=str(e))
            return False

    async def start_webcam(self) -> bool:
        """Start webcam mode."""
        try:
            # Note: Resolution and other params can be added here
            response = await self.client.get(f"{self.base_url}/gopro/webcam/start")
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error("start_webcam_failed", error=str(e))
            return False

    async def stop_webcam(self) -> bool:
        """Stop webcam mode."""
        try:
            response = await self.client.get(f"{self.base_url}/gopro/webcam/stop")
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error("stop_webcam_failed", error=str(e))
            return False

    async def close(self):
        await self.client.aclose()
