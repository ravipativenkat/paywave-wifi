import sys
import os
import socket

try:
    import qrcode
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Installing required packages...")
    os.system("pip install qrcode[pil] Pillow")
    import qrcode
    from PIL import Image, ImageDraw, ImageFont


# 🔥 Auto-detect local IP (important improvement)
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))  # Google DNS
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"


def generate_shop_qr(shop_id, shop_name="My Shop", server_url="http://localhost:5000"):
    scan_url = f"{server_url}/scan/{shop_id}"
    print(f"Generating QR for: {scan_url}")

    qr = qrcode.QRCode(
        version=2,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(scan_url)
    qr.make(fit=True)

    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    poster_w, poster_h = 500, 650
    poster = Image.new("RGB", (poster_w, poster_h), "#0a0a0f")
    draw = ImageDraw.Draw(poster)

    draw.rounded_rectangle([20, 20, 480, 630], radius=20, fill="#1a1a24", outline="#00e5ff", width=1)

    try:
        font_big = ImageFont.truetype("arial.ttf", 24)
        font_mid = ImageFont.truetype("arial.ttf", 16)
        font_sm = ImageFont.truetype("arial.ttf", 13)
    except:
        font_big = ImageFont.load_default()
        font_mid = ImageFont.load_default()
        font_sm = ImageFont.load_default()

    draw.text((250, 55), "PayWave WiFi", fill="#00e5ff", font=font_big, anchor="mm")
    draw.text((250, 90), "Scan for payment WiFi access", fill="#6b6b8a", font=font_sm, anchor="mm")

    qr_size = 280
    qr_resized = qr_img.resize((qr_size, qr_size))
    qr_x = (poster_w - qr_size) // 2
    poster.paste(qr_resized, (qr_x, 120))

    draw.text((250, 430), shop_name, fill="#f0f0f8", font=font_big, anchor="mm")
    draw.text((250, 465), f"Shop ID: {shop_id}", fill="#6b6b8a", font=font_sm, anchor="mm")

    draw.line([(60, 490), (440, 490)], fill="#2a2a3a", width=1)

    draw.rounded_rectangle([50, 505, 175, 530], radius=8, fill="#0d2020", outline="#00e5ff")
    draw.text((112, 517), "⏱ 5 Minutes", fill="#00e5ff", font=font_sm, anchor="mm")

    draw.rounded_rectangle([188, 505, 313, 530], radius=8, fill="#0d2020", outline="#00e5ff")
    draw.text((250, 517), "🔒 Pay Only", fill="#00e5ff", font=font_sm, anchor="mm")

    draw.rounded_rectangle([325, 505, 450, 530], radius=8, fill="#0d2020", outline="#00e5ff")
    draw.text((387, 517), "🚫 No Browse", fill="#00e5ff", font=font_sm, anchor="mm")

    draw.text((250, 570), scan_url, fill="#3a3a5a", font=font_sm, anchor="mm")
    draw.text((250, 598), "Scan · Connect · Pay · Done", fill="#4a4a6a", font=font_sm, anchor="mm")

    os.makedirs("qr_output", exist_ok=True)
    out_path = f"qr_output/{shop_id}_qr.png"
    poster.save(out_path, "PNG", dpi=(300, 300))

    print(f"✅ QR Code saved: {out_path}")
    print(f"📱 Scan URL: {scan_url}")
    return out_path


if __name__ == "__main__":
    shop_id = sys.argv[1] if len(sys.argv) > 1 else "SHOP001"

    # 🔥 Use CLI argument if provided
    server = None
    for arg in sys.argv:
        if arg.startswith("--server"):
            server = arg.split("=")[1] if "=" in arg else sys.argv[sys.argv.index(arg)+1]

    # 🔥 Auto IP if not provided
    if not server:
        ip = get_local_ip()
        server = f"http://{ip}:5000"

    # Fetch shop name
    shop_name = "My Shop"
    try:
        import urllib.request, json
        with urllib.request.urlopen(f"{server}/api/shop/{shop_id}", timeout=2) as r:
            data = json.loads(r.read())
            shop_name = data.get("name", shop_name)
    except:
        print("(Server not reachable — using default shop name)")

    generate_shop_qr(shop_id, shop_name, server)