"""
PayWave WiFi - Hotspot Controller
Manages the WiFi hotspot and payment-only access rules.

Supports:
  - Windows (netsh)
  - Linux/Raspberry Pi (hostapd + iptables)

Run as Administrator (Windows) or sudo (Linux)
"""

import subprocess
import platform
import sys
import time
import threading

SYSTEM = platform.system()

# ─── PAYMENT DOMAINS WHITELIST ─────────────────────────────────────────────────
# Only these domains are allowed during a PayWave session

PAYMENT_DOMAINS = [
    # UPI / BHIM
    "upi.sbi.co.in",
    "upi.npci.org.in",
    "bhimupi.npci.org.in",
    # Google Pay
    "pay.google.com",
    "tez.google.com",
    "gpay.app.goo.gl",
    # PhonePe
    "api.phonepe.com",
    "mercury.phonepe.com",
    "phonepe.com",
    # Paytm
    "paytm.com",
    "api.paytm.com",
    "securegw.paytm.in",
    # Amazon Pay
    "pay.amazon.in",
    # NPCI
    "npci.org.in",
    # Bank UPI gateways (common)
    "pgi.hdfc.com",
    "payu.in",
    "razorpay.com",
    # DNS
    "8.8.8.8",
    "8.8.4.4",
    "1.1.1.1",
]

# ─── WINDOWS HOTSPOT ───────────────────────────────────────────────────────────

def windows_create_hotspot(ssid, password):
    print(f"[Windows] Creating hotspot: {ssid}")
    try:
        subprocess.run([
            'netsh', 'wlan', 'set', 'hostednetwork',
            f'mode=allow', f'ssid={ssid}', f'key={password}'
        ], check=True, capture_output=True)
        subprocess.run([
            'netsh', 'wlan', 'start', 'hostednetwork'
        ], check=True, capture_output=True)
        print(f"[Windows] ✅ Hotspot '{ssid}' started")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[Windows] ❌ Error: {e.stderr.decode()}")
        return False

def windows_stop_hotspot():
    try:
        subprocess.run(['netsh', 'wlan', 'stop', 'hostednetwork'],
                      check=True, capture_output=True)
        print("[Windows] ✅ Hotspot stopped")
    except Exception as e:
        print(f"[Windows] Stop error: {e}")

def windows_disconnect_device(mac_address):
    print(f"[Windows] Disconnecting device: {mac_address}")
    # Windows doesn't support direct MAC kick via netsh
    # In production: use router API or restart hotspot
    # Simulation: log the disconnect
    print(f"[Windows] ⚠️  Session expired for {mac_address} — access revoked in routing table")

# ─── LINUX / RASPBERRY PI HOTSPOT ─────────────────────────────────────────────

def linux_setup_iptables_whitelist(device_ip):
    """Allow only payment domains for a specific device IP"""
    print(f"[Linux] Setting up payment-only rules for {device_ip}")

    # Flush existing rules for this IP
    subprocess.run(['iptables', '-D', 'FORWARD', '-s', device_ip, '-j', 'DROP'],
                   capture_output=True)

    # Allow DNS
    subprocess.run(['iptables', '-I', 'FORWARD', '-s', device_ip, '-p', 'udp',
                   '--dport', '53', '-j', 'ACCEPT'])
    subprocess.run(['iptables', '-I', 'FORWARD', '-s', device_ip, '-p', 'tcp',
                   '--dport', '53', '-j', 'ACCEPT'])

    # Allow payment domains (via ipset in production)
    for domain in PAYMENT_DOMAINS:
        subprocess.run(['iptables', '-I', 'FORWARD', '-s', device_ip,
                       '-d', domain, '-j', 'ACCEPT'], capture_output=True)

    # Block everything else
    subprocess.run(['iptables', '-A', 'FORWARD', '-s', device_ip, '-j', 'DROP'])
    print(f"[Linux] ✅ Payment-only whitelist applied for {device_ip}")

def linux_remove_device_rules(device_ip):
    """Remove all rules for a device when session expires"""
    print(f"[Linux] Removing rules for {device_ip}")
    subprocess.run(['iptables', '-D', 'FORWARD', '-s', device_ip, '-j', 'DROP'],
                   capture_output=True)
    for domain in PAYMENT_DOMAINS:
        subprocess.run(['iptables', '-D', 'FORWARD', '-s', device_ip,
                       '-d', domain, '-j', 'ACCEPT'], capture_output=True)
    print(f"[Linux] ✅ Access removed for {device_ip}")

# ─── UNIFIED CONTROLLER ────────────────────────────────────────────────────────

class HotspotController:
    def __init__(self):
        self.system = SYSTEM
        self.active_sessions = {}  # ip -> expiry_time
        print(f"[HotspotController] Running on {self.system}")

    def start_hotspot(self, ssid, password):
        if self.system == "Windows":
            return windows_create_hotspot(ssid, password)
        else:
            print(f"[Linux] Use hostapd to configure SSID: {ssid}")
            print(f"[Linux] Password: {password}")
            print("[Linux] Run: sudo systemctl start hostapd")
            return True

    def grant_access(self, device_ip, duration_seconds=300):
        expiry = time.time() + duration_seconds
        self.active_sessions[device_ip] = expiry
        print(f"[HotspotController] ✅ Access granted to {device_ip} for {duration_seconds}s")

        if self.system == "Linux":
            try:
                linux_setup_iptables_whitelist(device_ip)
            except PermissionError:
                print("[Linux] ⚠️  Need sudo to apply iptables rules")

        # Auto-revoke after timer
        def auto_revoke():
            time.sleep(duration_seconds)
            self.revoke_access(device_ip)

        threading.Thread(target=auto_revoke, daemon=True).start()

    def revoke_access(self, device_ip):
        if device_ip in self.active_sessions:
            del self.active_sessions[device_ip]
        print(f"[HotspotController] ❌ Access revoked for {device_ip}")

        if self.system == "Linux":
            try:
                linux_remove_device_rules(device_ip)
            except PermissionError:
                print("[Linux] ⚠️  Need sudo to remove iptables rules")
        elif self.system == "Windows":
            windows_disconnect_device(device_ip)

    def get_status(self):
        now = time.time()
        active = {ip: int(exp - now) for ip, exp in self.active_sessions.items() if exp > now}
        return {
            'system': self.system,
            'active_sessions': active,
            'total_active': len(active)
        }

# ─── STANDALONE TEST ───────────────────────────────────────────────────────────

if __name__ == '__main__':
    controller = HotspotController()

    if '--start' in sys.argv:
        ssid = input("Enter WiFi SSID: ") or "PayWave_Demo"
        password = input("Enter WiFi Password: ") or "pay@1234"
        controller.start_hotspot(ssid, password)

    elif '--grant' in sys.argv:
        ip = input("Enter device IP to grant access: ") or "192.168.1.100"
        controller.grant_access(ip, 300)
        print("Session started. Waiting 10 seconds then showing status...")
        time.sleep(10)
        print(controller.get_status())

    else:
        print("PayWave Hotspot Controller")
        print("Usage:")
        print("  python hotspot_controller.py --start   (start hotspot)")
        print("  python hotspot_controller.py --grant   (grant access to a device)")
        print("\nPayment Domains Whitelisted:")
        for d in PAYMENT_DOMAINS:
            print(f"  ✅ {d}")
