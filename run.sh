#!/bin/bash
echo ""
echo "========================================"
echo "  PayWave WiFi - Setup and Run"
echo "========================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 is not installed."
    echo "Install it with: sudo apt install python3 python3-pip"
    exit 1
fi

echo "[1/3] Installing dependencies..."
pip3 install -r requirements.txt --quiet

echo "[2/3] Starting PayWave WiFi Server..."
echo ""
echo "  Open your browser at:"
echo "  http://localhost:5000"
echo ""
echo "  Shopkeeper Dashboard:"
echo "  http://localhost:5000/shopkeeper"
echo ""
echo "  Demo Customer Scan:"
echo "  http://localhost:5000/scan/SHOP001"
echo ""
echo "  Press Ctrl+C to stop"
echo ""

cd backend && python3 app.py
