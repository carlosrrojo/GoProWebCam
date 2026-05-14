from zeroconf import Zeroconf, ServiceBrowser, ServiceListener
import structlog
import socket
import time
from typing import Optional

logger = structlog.get_logger(__name__)

class GoProListener(ServiceListener):
    def __init__(self):
        self.found_ip = None

    def update_service(self, zc: Zeroconf, type_: str, name: str) -> None:
        pass

    def remove_service(self, zc: Zeroconf, type_: str, name: str) -> None:
        pass

    def add_service(self, zc: Zeroconf, type_: str, name: str) -> None:
        info = zc.get_service_info(type_, name)
        if info:
            for addr in info.addresses:
                self.found_ip = socket.inet_ntoa(addr)
                logger.info("gopro_mdns_found", name=name, ip=self.found_ip)

def discover_gopro_mdns(timeout=5.0) -> Optional[str]:
    """
    Discover GoPro using mDNS (_gopro-web._tcp.local.)
    """
    zeroconf = Zeroconf()
    listener = GoProListener()
    browser = ServiceBrowser(zeroconf, "_gopro-web._tcp.local.", listener)
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        if listener.found_ip:
            break
        time.sleep(0.5)
        
    zeroconf.close()
    return listener.found_ip
