from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import sqlite3
import uuid
import time
import threading
import os
import random
import string

app = Flask(__name__, template_folder='../templates', static_folder='../static')
CORS(app)

DB_PATH = os.path.join(os.path.dirname(__file__), 'paywave.db')

# ─── DATABASE SETUP ────────────────────────────────────────────────────────────

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS shops (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            owner TEXT NOT NULL,
            wifi_ssid TEXT NOT NULL,
            wifi_password TEXT NOT NULL,
            created_at REAL
        )
    ''')

    # 🔥 Added access_code column
    c.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            shop_id TEXT NOT NULL,
            device_ip TEXT,
            access_code TEXT,
            started_at REAL,
            expires_at REAL,
            is_active INTEGER DEFAULT 1,
            FOREIGN KEY(shop_id) REFERENCES shops(id)
        )
    ''')

    c.execute("SELECT COUNT(*) FROM shops")
    if c.fetchone()[0] == 0:
        c.execute('''
            INSERT INTO shops (id, name, owner, wifi_ssid, wifi_password, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', ('SHOP001', 'Sri Lakshmi General Store', 'Ravi Kumar', 'PayWave_Shop001', 'shop@1234', time.time()))

    conn.commit()
    conn.close()


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# ─── SESSION EXPIRY THREAD ─────────────────────────────────────────────────────

def expire_sessions():
    while True:
        try:
            conn = get_db()
            c = conn.cursor()
            now = time.time()
            c.execute('''
                UPDATE sessions SET is_active = 0
                WHERE is_active = 1 AND expires_at < ?
            ''', (now,))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Session expiry error: {e}")
        time.sleep(10)

# 🔥 Generate access code
def generate_access_code():
    return ''.join(random.choices(string.digits, k=6))

# ─── ROUTES ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/shopkeeper')
def shopkeeper_dashboard():
    return render_template('shopkeeper.html')

@app.route('/scan/<shop_id>')
def scan_page(shop_id):
    conn = get_db()
    shop = conn.execute('SELECT * FROM shops WHERE id = ?', (shop_id,)).fetchone()
    conn.close()
    if not shop:
        return render_template('error.html', message="Shop not found!"), 404
    return render_template('scan.html', shop=dict(shop))

# ─── API ENDPOINTS ─────────────────────────────────────────────────────────────

@app.route('/api/shop/<shop_id>', methods=['GET'])
def get_shop(shop_id):
    conn = get_db()
    shop = conn.execute('SELECT id, name, owner, wifi_ssid FROM shops WHERE id = ?', (shop_id,)).fetchone()
    conn.close()
    if not shop:
        return jsonify({'error': 'Shop not found'}), 404
    return jsonify(dict(shop))

@app.route('/api/session/create', methods=['POST'])
def create_session():
    data = request.json
    shop_id = data.get('shop_id')
    device_ip = request.remote_addr

    conn = get_db()
    shop = conn.execute('SELECT * FROM shops WHERE id = ?', (shop_id,)).fetchone()

    if not shop:
        conn.close()
        return jsonify({'error': 'Shop not found'}), 404

    # Check existing active session
    existing = conn.execute('''
        SELECT * FROM sessions 
        WHERE device_ip = ? AND shop_id = ? AND is_active = 1 AND expires_at > ?
    ''', (device_ip, shop_id, time.time())).fetchone()

    if existing:
        remaining = int(existing['expires_at'] - time.time())
        conn.close()
        return jsonify({
            'session_id': existing['id'],
            'remaining_seconds': remaining,
            'access_code': existing['access_code'],
            'wifi_ssid': shop['wifi_ssid'],
            'wifi_password': shop['wifi_password'],
            'already_active': True
        })

    # 🔥 Create new session with access code
    session_id = str(uuid.uuid4())[:8].upper()
    access_code = generate_access_code()
    started_at = time.time()
    expires_at = started_at + 300

    conn.execute('''
        INSERT INTO sessions (id, shop_id, device_ip, access_code, started_at, expires_at, is_active)
        VALUES (?, ?, ?, ?, ?, ?, 1)
    ''', (session_id, shop_id, device_ip, access_code, started_at, expires_at))

    conn.commit()

    wifi_ssid = shop['wifi_ssid']
    wifi_password = shop['wifi_password']
    conn.close()

    return jsonify({
        'session_id': session_id,
        'access_code': access_code,
        'wifi_ssid': wifi_ssid,
        'wifi_password': wifi_password,
        'expires_at': expires_at,
        'duration_seconds': 300,
        'already_active': False
    })

@app.route('/api/session/<session_id>', methods=['GET'])
def get_session(session_id):
    conn = get_db()
    session = conn.execute('SELECT * FROM sessions WHERE id = ?', (session_id,)).fetchone()
    conn.close()

    if not session:
        return jsonify({'error': 'Session not found'}), 404

    remaining = max(0, int(session['expires_at'] - time.time()))

    return jsonify({
        **dict(session),
        'remaining_seconds': remaining,
        'is_expired': remaining == 0
    })

if __name__ == '__main__':
    init_db()
    t = threading.Thread(target=expire_sessions, daemon=True)
    t.start()

    print("\n✅ PayWave WiFi Server running at http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)