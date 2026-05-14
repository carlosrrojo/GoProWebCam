import asyncio
import structlog
from app.camera.client import GoProClient

logger = structlog.get_logger(__name__)

class KeepAliveService:
    def __init__(self, client: GoProClient, interval: float = 3.0):
        self.client = client
        self.interval = interval
        self._running = False
        self._task = None

    async def start(self):
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._run())
        logger.info("keep_alive_started")

    async def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("keep_alive_stopped")

    async def _run(self):
        while self._running:
            success = await self.client.send_keep_alive()
            if not success:
                logger.warning("keep_alive_failed_retry")
            await asyncio.sleep(self.interval)
