import asyncio
import structlog
from app.utils.networking import find_gopro_interface, get_gopro_ip
from app.camera.discovery import discover_gopro_mdns
from app.camera.client import GoProClient

# Configure logging
structlog.configure(
    processors=[
        structlog.processors.JSONRenderer()
    ]
)
logger = structlog.get_logger()

async def main():
    print("Searching for GoPro camera...")
    
    # 1. Try USB Interface detection
    iface, iface_ip = find_gopro_interface()
    camera_ip = get_gopro_ip(iface_ip)
    
    if camera_ip:
        print(f"Found GoPro via USB interface {iface} at {camera_ip}")
    else:
        print("No GoPro USB interface detected. Trying mDNS...")
        # 2. Try mDNS
        camera_ip = discover_gopro_mdns(timeout=3.0)
        if camera_ip:
            print(f"Found GoPro via mDNS at {camera_ip}")
    
    if not camera_ip:
        print("Could not find GoPro camera. Please ensure it is connected via USB and 'USB Connection' is set to 'GoPro Connect' or 'MTP'.")
        return

    # 3. Verify connection via HTTP
    client = GoProClient(camera_ip)
    print(f"Connecting to {camera_ip}...")
    
    info = await client.get_info()
    if info:
        print("\n--- Camera Found ---")
        model = info.get("info", {}).get("model_name", "Unknown")
        firmware = info.get("info", {}).get("firmware_version", "Unknown")
        serial = info.get("info", {}).get("serial_number", "Unknown")
        print(f"Model: {model}")
        print(f"IP: {camera_ip}")
        print(f"Firmware: {firmware}")
        print(f"Serial: {serial}")
        
        # Enable Wired USB
        print("\nEnabling Wired USB control...")
        success = await client.enable_usb_control()
        if success:
            print("Wired USB control enabled.")
        else:
            print("Failed to enable Wired USB control.")
    else:
        print("Failed to retrieve camera info.")
    
    await client.close()

if __name__ == "__main__":
    asyncio.run(main())
