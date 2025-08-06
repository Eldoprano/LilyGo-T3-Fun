


import time
import network
import tft_config
import config
import tailscale
from machine import Pin, SPI
from neopixel import NeoPixel
import socket
import json
import usb_hid

# Initialize the display
tft = tft_config.config(1)

# Initialize the RGB LED
led = NeoPixel(Pin(38), 1)

# Keycode mapping (simplified for common keys)
KEY_MAP = {
    'a': 0x04, 'b': 0x05, 'c': 0x06, 'd': 0x07, 'e': 0x08, 'f': 0x09, 'g': 0x0A, 'h': 0x0B,
    'i': 0x0C, 'j': 0x0D, 'k': 0x0E, 'l': 0x0F, 'm': 0x10, 'n': 0x11, 'o': 0x12, 'p': 0x13,
    'q': 0x14, 'r': 0x15, 's': 0x16, 't': 0x17, 'u': 0x18, 'v': 0x19, 'w': 0x1A, 'x': 0x1B,
    'y': 0x1C, 'z': 0x1D,
    '1': 0x1E, '2': 0x1F, '3': 0x20, '4': 0x21, '5': 0x22, '6': 0x23, '7': 0x24, '8': 0x25,
    '9': 0x26, '0': 0x27,
    '\n': 0x28,  # Enter
    ' ': 0x2C,   # Space
    '-': 0x2D,   # Minus
    '=': 0x2E,   # Equals
    '[': 0x2F,   # Left Bracket
    ']': 0x30,   # Right Bracket
    '\': 0x31,  # Backslash
    '#': 0x32,   # Hash/Tilde
    ';': 0x33,   # Semicolon
    "'": 0x34,  # Quote
    '`': 0x35,   # Grave Accent/Tilde
    ',': 0x36,   # Comma
    '.': 0x37,   # Period
    '/': 0x38,   # Slash
    'capslock': 0x39, # Caps Lock
    'f1': 0x3A, 'f2': 0x3B, 'f3': 0x3C, 'f4': 0x3D, 'f5': 0x3E, 'f6': 0x3F,
    'f7': 0x40, 'f8': 0x41, 'f9': 0x42, 'f10': 0x43, 'f11': 0x44, 'f12': 0x45,
    'printscreen': 0x46, 'scrolllock': 0x47, 'pause': 0x48,
    'insert': 0x49, 'home': 0x4A, 'pageup': 0x4B, 'delete': 0x4C, 'end': 0x4D, 'pagedown': 0x4E,
    'right': 0x4F, 'left': 0x50, 'down': 0x51, 'up': 0x52,
    'numlock': 0x53, '/': 0x54, '*': 0x55, '-': 0x56, '+': 0x57, 'enter': 0x58,
    '1': 0x59, '2': 0x5A, '3': 0x5B, '0': 0x62, '.': 0x63, 
}

# Modifier key bitmasks
MODIFIER_LEFT_CTRL = 0x01
MODIFIER_LEFT_SHIFT = 0x02
MODIFIER_LEFT_ALT = 0x04
MODIFIER_LEFT_GUI = 0x08  # Windows key
MODIFIER_RIGHT_CTRL = 0x10
MODIFIER_RIGHT_SHIFT = 0x20
MODIFIER_RIGHT_ALT = 0x40
MODIFIER_RIGHT_GUI = 0x80

# Keyboard device from boot.py
keyboard = usb_hid.devices[0]



def set_led_color(color):
    led[0] = color
    led.write()

def send_key(key_code, modifier=0):
    # Send a key press report
    report = bytearray(8)
    report[0] = modifier
    report[2] = key_code
    keyboard.send_report(report)

    # Send a key release report (all zeros)
    report[0] = 0
    report[2] = 0
    keyboard.send_report(report)

def perform_action(action):
    if action == "ctrl_alt_del":
        send_key(KEY_MAP['delete'], MODIFIER_LEFT_CTRL | MODIFIER_LEFT_ALT)
    elif action == "win_l":
        send_key(KEY_MAP['l'], MODIFIER_LEFT_GUI)
    elif action == "hello_world":
        for char in "Hello World!\n":
            if char == '\n':
                send_key(KEY_MAP['\n'])
            else:
                send_key(KEY_MAP.get(char.lower()))
            time.sleep(0.1)
    elif action == "open_notepad":
        # This is a Windows-specific action. Adjust for other OS if needed.
        send_key(KEY_MAP['r'], MODIFIER_LEFT_GUI) # Win + R to open Run dialog
        time.sleep(0.1)
        for char in "notepad\n":
            if char == '\n':
                send_key(KEY_MAP['\n'])
            else:
                send_key(KEY_MAP.get(char.lower()))
            time.sleep(0.1)
    else:
        print(f"Unknown action: {action}")


def start_web_server(ip_address):
    addr = (ip_address, config.WEB_SERVER_PORT)
    s = socket.socket()
    s.bind(addr)
    s.listen(1)

    print('listening on', addr)

    while True:
        cl, addr = s.accept()
        print('client connected from', addr)
        request = cl.recv(1024)
        request = str(request)
        print('request:', request)

        if request.find('/key') == 6:
            # Key press request
            cl.send('HTTP/1.0 200 OK\r\nContent-type: application/json\r\n\r\n')
            cl.send('{"status":"ok"}')
            # Get the key from the request body
            body_start = request.find('{')
            if body_start != -1:
                json_body = request[body_start:]
                try:
                    data = json.loads(json_body)
                    key = data.get('key')
                    if key:
                        print(f"Received key: {key}")
                        modifier = 0
                        if data.get('shift'):
                            modifier |= MODIFIER_LEFT_SHIFT
                        if data.get('ctrl'):
                            modifier |= MODIFIER_LEFT_CTRL
                        if data.get('alt'):
                            modifier |= MODIFIER_LEFT_ALT
                        if data.get('meta'): # Windows/Command key
                            modifier |= MODIFIER_LEFT_GUI

                        key_code = KEY_MAP.get(key.lower())
                        if key_code:
                            send_key(key_code, modifier)
                        else:
                            print(f"Key not mapped: {key}")
                except ValueError:
                    print("Invalid JSON received")
        elif request.find('/action') == 6:
            # Action request
            cl.send('HTTP/1.0 200 OK\r\nContent-type: application/json\r\n\r\n')
            cl.send('{"status":"ok"}')
            body_start = request.find('{')
            if body_start != -1:
                json_body = request[body_start:]
                try:
                    data = json.loads(json_body)
                    action = data.get('action')
                    if action:
                        print(f"Received action: {action}")
                        perform_action(action)
                except ValueError:
                    print("Invalid JSON received")
                except ValueError:
                    print("Invalid JSON received")
        else:
            # Serve the index.html file
            try:
                with open('www/index.html', 'r') as f:
                    response = f.read()
                cl.send('HTTP/1.0 200 OK\r\nContent-type: text/html\r\n\r\n')
                cl.send(response)
            except OSError:
                cl.send('HTTP/1.0 404 Not Found\r\nContent-type: text/html\r\n\r\n')
                cl.send('<h1>404 Not Found</h1>')

        cl.close()

def main():
    # Clear the screen
    tft.fill(0)

    # Set LED to connecting color
    set_led_color(config.LED_WIFI_CONNECTING)
    tft.text("Connecting to Wi-Fi...", 0, 0, tft.WHITE)

    # Connect to Wi-Fi
    sta_if = network.WLAN(network.STA_IF)
    sta_if.active(True)
    sta_if.connect(config.WIFI_SSID, config.WIFI_PASSWORD)

    # Wait for connection
    max_wait = 10
    while max_wait > 0:
        if sta_if.isconnected():
            break
        max_wait -= 1
        time.sleep(1)

    if sta_if.isconnected():
        # Connected to Wi-Fi
        set_led_color(config.LED_WIFI_CONNECTED)
        ip_address = sta_if.ifconfig()[0]
        tft.fill(0)
        tft.text("Connected!", 0, 0, tft.GREEN)

        # Get public URL from Tailscale
        tft.text("Getting public URL...", 0, 20, tft.WHITE)
        funnel_url = tailscale.get_funnel_url(config.TAILSCALE_API_KEY, config.TAILSCALE_DEVICE_NAME)

        if funnel_url:
            tft.text("Public URL:", 0, 40, tft.WHITE)
            tft.text(funnel_url, 0, 60, tft.YELLOW)
        else:
            tft.text("Could not get public URL", 0, 40, tft.RED)
            tft.text("URL:", 0, 60, tft.WHITE)
            tft.text(f"http://{ip_address}", 0, 80, tft.YELLOW)

    else:
        # Hotspot mode
        set_led_color(config.LED_HOTSPOT_MODE)
        tft.fill(0)
        tft.text("Hotspot Mode", 0, 0, tft.YELLOW)
        ap_if = network.WLAN(network.AP_IF)
        ap_if.active(True)
        ap_if.config(essid=config.HOTSPOT_SSID, password=config.HOTSPOT_PASSWORD)
        ip_address = ap_if.ifconfig()[0]
        tft.text("Connect to:", 0, 20, tft.WHITE)
        tft.text(config.HOTSPOT_SSID, 0, 40, tft.CYAN)
        tft.text("URL:", 0, 60, tft.WHITE)
        tft.text(f"http://{ip_address}", 0, 80, tft.YELLOW)

    return ip_address

if __name__ == "__main__":
    ip_address = main()
    start_web_server(ip_address)


