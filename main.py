import random
import time
import network
import socket
import st7735
import tft_config
from machine import Pin

# --- Configuration ---
WIFI_SSID = "LilyGo-AP"
WIFI_PASSWORD = "password123"

# --- 1. Initialize WiFi First ---
# We will set up the network BEFORE initializing the display
# to avoid a hardware resource conflict.
ap = network.WLAN(network.AP_IF)
ap.config(essid=WIFI_SSID, password=WIFI_PASSWORD)
ap.active(True)

# Wait for the access point to be active
while not ap.active():
    time.sleep(0.1)

# Get the IP address
ip_address = ap.ifconfig()[0]

# --- 2. Now, Initialize LCD ---
# With WiFi running, we can now safely start the display.
tft = tft_config.config(1)
tft.init(st7735.INITR_GREENTAB5)
tft.fill(st7735.BLACK)

# --- Display IP on LCD ---
tft.text(f"SSID: {WIFI_SSID}", 5, 5, st7735.WHITE)
tft.text(f"IP: {ip_address}", 5, 15, st7735.WHITE)
tft.text("Connect to WiFi", 5, 30, st7735.WHITE)
tft.text(f"and go to {ip_address}", 5, 40, st7735.WHITE)

# --- Simple HTML Page ---
html_page = """HTTP/1.1 200 OK
Content-Type: text/html
Connection: close

<!DOCTYPE html>
<html>
<head>
<title>LilyGo T3 Fun</title>
<style>
  body { font-family: sans-serif; text-align: center; padding-top: 50px; }
  h1 { color: #333; }
</style>
</head>
<body>
<h1>It Works!</h1>
<p>This page is served from your LilyGo T3.</p>
</body>
</html>
"""

# --- Setup Web Server ---
addr = socket.getaddrinfo('0.0.0.0', 80)[0][-1]
s = socket.socket()
s.bind(addr)
s.listen(1)
s.setblocking(False)

# --- Main Loop: Animation and Web Server ---
while True:
    try:
        conn, addr = s.accept()
        request = conn.recv(1024)
        conn.sendall(html_page.encode())
        conn.close()
    except OSError:
        pass

    for _ in range(20):
        x = random.randint(0, tft.width() - 1)
        y = random.randint(55, tft.height() - 1)
        color = st7735.color565(
            random.getrandbits(8),
            random.getrandbits(8),
            random.getrandbits(8)
        )
        tft.pixel(x, y, color)

    time.sleep(0.01)
