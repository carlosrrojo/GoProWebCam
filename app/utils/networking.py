import subprocess
import psutil
import socket
import struct
import netifaces
import structlog

logger = structlog.get_logger(__name__)

GOPRO_BASE_IP = "172.2"
GOPRO_WIFI_IP = "10.5.5.9"

def find_gopro_interface():
    """
    Find the network interface that belongs to a GoPro camera.
    GoPro usually assigns an IP in the 172.2x.x.x range to the USB Ethernet adapter.
    """
    interfaces = netifaces.interfaces()
    logger.debug("scanning_interfaces", count=len(interfaces))
    
    for iface in interfaces:
        # Ignore loopback and docker bridges
        if iface == 'lo' or iface.startswith('docker') or iface.startswith('br-') or iface.startswith('veth'):
            continue
            
        addrs = netifaces.ifaddresses(iface)
        if netifaces.AF_INET in addrs:
            for addr_info in addrs[netifaces.AF_INET]:
                ip = addr_info['addr']
                logger.debug("checking_interface", interface=iface, ip=ip)
                if ip.startswith(GOPRO_BASE_IP):
                    logger.info("found_gopro_interface", interface=iface, ip=ip)
                    return iface, ip
                if ip.startswith("10.5.5."):
                    logger.info("found_gopro_wifi_interface", interface=iface, ip=ip)
                    return iface, GOPRO_WIFI_IP
    
    return None, None

def get_gopro_ip(interface_ip):
    """
    If the host IP is 172.2x.y.52, the camera is usually at 172.2x.y.51.
    For WiFi, the camera is at 10.5.5.9.
    """
    if not interface_ip:
        return None
        
    if interface_ip == GOPRO_WIFI_IP:
        return GOPRO_WIFI_IP

    parts = interface_ip.split('.')
    if len(parts) != 4:
        return None
        
    if interface_ip.startswith(GOPRO_BASE_IP):
        # The camera is always at .51 in the same subnet
        parts[3] = "51"
        return ".".join(parts)
        
    return interface_ip

def check_mtp_mode():
    """
    Checks if a GoPro is connected via USB but in MTP mode.
    Returns True if GoPro is found in MTP mode.
    """
    try:
        # Check for GoPro Vendor ID: 0x2672
        output = subprocess.check_output(["lsusb", "-d", "2672:"], stderr=subprocess.STDOUT).decode()
        if "GoPro" in output:
            return True
    except:
        pass
    return False
