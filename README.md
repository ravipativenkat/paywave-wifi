# PayWave WiFi 📶💳

> QR-triggered, 5-minute, payment-only WiFi access system for Indian shops.

---

## What It Does

A customer at a shop has no mobile signal to complete a UPI payment.
They scan the shopkeeper's PayWave QR code → get 5-minute WiFi access →
complete their GPay/PhonePe/Paytm payment → WiFi auto-disconnects.

---

## Project Structure

```
paywave-wifi/
├── backend/
│   └── app.py              ← Flask server (main backend)
├── hotspot/
│   └── hotspot_controller.py  ← WiFi/hotspot management (Windows + Linux)
├── templates/
│   ├── index.html          ← Home/landing page
│   ├── shopkeeper.html     ← Shopkeeper dashboard
│   ├── scan.html           ← Customer scan + WiFi access page
│   └── error.html          ← Error page
├── generate_qr.py          ← QR code image generator (printable)
├── requirements.txt        ← Python dependencies
├── run.bat                 ← Windows one-click start
└── run.sh                  ← Linux/Mac one-click start
```

---

## Quick Start

### Step 1 — Install Python
Download from https://python.org (version 3.8 or higher)

### Step 2 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Run the Server

**Windows:**
```
Double-click run.bat
```

**Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

**Manual:**
```bash
cd backend
python app.py
```

### Step 4 — Open in Browser
- Home page: http://localhost:5000
- Shopkeeper Dashboard: http://localhost:5000/shopkeeper
- Customer Demo: http://localhost:5000/scan/SHOP001

---

## How To Use

### Shopkeeper Setup
1. Open http://localhost:5000/shopkeeper
2. Fill in: Shop Name, Owner Name, WiFi SSID, WiFi Password
3. Click "Register & Generate QR"
4. Click "Print QR Code" → print and stick on counter

### Customer Flow
1. Customer scans QR code with phone camera
2. Page opens with "Get WiFi Access" button
3. Customer taps button → gets WiFi credentials
4. Customer connects to the WiFi network shown
5. Opens GPay/PhonePe/Paytm → completes payment
6. After 5 minutes → WiFi access ends automatically

---

## File-by-File Explanation

### `backend/app.py`
The main Flask server. Handles:
- `/` → Home page
- `/shopkeeper` → Dashboard
- `/scan/<shop_id>` → Customer scan page
- `/api/session/create` → Creates a 5-min session
- `/api/sessions/active` → Lists active sessions
- `/api/shop/register` → Registers a new shop
- Background thread auto-expires sessions every 10 seconds

Database used: SQLite (file: `backend/paywave.db`) — no setup needed, auto-created.

### `hotspot/hotspot_controller.py`
Controls the actual WiFi hotspot and payment-only filtering.
- **Windows**: Uses `netsh` command to create a hosted network
- **Linux/Raspberry Pi**: Uses `iptables` to whitelist payment domains
- Run separately as Administrator (Windows) or sudo (Linux)

### `templates/index.html`
Landing page showing what PayWave WiFi does.

### `templates/shopkeeper.html`
Shopkeeper dashboard with 3 tabs:
- Shop Setup: Register shop + generate QR
- Live Monitor: See active sessions with countdown
- Session History: Past sessions log

### `templates/scan.html`
Customer-facing page. Shows:
- Idle: "Get WiFi Access" button
- Loading: spinner
- Active: 5-minute countdown ring + WiFi credentials + payment apps
- Expired: "Get New Access" option

### `generate_qr.py`
Generates a printable QR code PNG image.
```bash
python generate_qr.py SHOP001
# Output saved to: qr_output/SHOP001_qr.png
```
For a different server (e.g., your local network IP):
```bash
python generate_qr.py SHOP001 --server http://192.168.1.105:5000
```

---

## Real Hotspot Setup (Advanced)

### Windows
Run `hotspot_controller.py` as Administrator:
```
python hotspot/hotspot_controller.py --start
```

### Linux / Raspberry Pi
Install hostapd:
```bash
sudo apt install hostapd dnsmasq
```
Then run the controller:
```bash
sudo python3 hotspot/hotspot_controller.py --start
```
The script applies `iptables` rules that allow only payment domain traffic.

---

## Payment Domains Whitelisted
- Google Pay / Tez
- PhonePe
- Paytm
- BHIM / NPCI UPI
- Amazon Pay
- Razorpay
- PayU
- Major bank UPI gateways

All other traffic (YouTube, Instagram, browsing) is blocked.

---

## Tech Stack
| Layer | Technology |
|---|---|
| Backend | Python + Flask |
| Database | SQLite (auto-created) |
| Frontend | HTML + CSS + Vanilla JS |
| QR Generation | qrcode + Pillow (Python) |
| Hotspot Control | netsh (Windows) / iptables (Linux) |
| Session Timer | Python threading |

---

## For Interview / Presentation

**Problem**: Customers at shops can't pay via UPI due to no mobile signal.

**Solution**: Shopkeeper's router/hotspot gives 5-min WiFi to anyone who scans the PayWave QR. Access is restricted to payment apps only. No password. Auto-expires.

**Innovation**:
- Static QR (print once, works forever)
- Payment-only whitelist (not open WiFi)
- Auto session management
- Real-time shopkeeper dashboard

---

Built with ❤️ for Bharat 🇮🇳
