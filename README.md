# T-Dongle S3 Remote Keyboard

This project turns your LILYGO T-Dongle S3 into a Wi-Fi controlled remote keyboard. You can send keystrokes and run macros from a web interface hosted on the dongle itself.

## Features

*   **Remote Keyboard:** Type on your computer from a web browser.
*   **Web-Based Interface:** No client software needed.
*   **Wi-Fi or Hotspot Mode:** Connect it to your Wi-Fi or use it in standalone hotspot mode.
*   **Color LCD Display:** Shows connection status and the URL for the web interface.
*   **RGB LED Status:** The onboard RGB LED provides visual feedback.
*   **Customizable:** Easily configure your Wi-Fi settings and custom actions.

## How it Works

The T-Dongle S3 runs a MicroPython script that does the following:

1.  **Network Connection:**
    *   It first tries to connect to the Wi-Fi network specified in the `config.py` file.
    *   If it can't connect, it creates its own open Wi-Fi hotspot.
2.  **Web Server:**
    *   It starts a web server that you can connect to from your computer, phone, or tablet.
3.  **Web Interface:**
    *   The web server hosts a simple, modern web page with a large input area.
    *   When you type in the input area, the keystrokes are sent to the dongle in real-time.
4.  **HID Keyboard:**
    *   The dongle is configured as a USB Human Interface Device (HID), so it can send the received keystrokes to the computer it's plugged into, just like a regular keyboard.

## Getting Started

### Prerequisites

*   A LILYGO T-Dongle S3
*   Visual Studio Code with the [MicroPython extension](https://marketplace.visualstudio.com/items?itemName=RT-Thread.rt-thread-micropython)
*   A USB-A to USB-C cable or adapter if your computer doesn't have a USB-A port.
*   A [Tailscale](https://tailscale.com/) account (it's free for personal use).

### Installation

1.  **Flash MicroPython:** Follow the official MicroPython instructions to flash the firmware onto your T-Dongle S3. You can find the latest ESP32-S3 firmware [here](https://micropython.org/download/ESP32_GENERIC_S3/).
2.  **Clone the Repository:**
    ```bash
    git clone https://github.com/your-username/T-Dongle-S3-Remote-Keyboard.git
    ```
3.  **Configure Wi-Fi and Tailscale:**
    *   Open the `config.py` file.
    *   Change the `WIFI_SSID` and `WIFI_PASSWORD` to your Wi-Fi network's credentials.
    *   **Get your Tailscale API Key:**
        *   Go to your [Tailscale Admin Console](https://login.tailscale.com/admin/settings/keys).
        *   Click "Generate API key".
        *   Give the key a description (e.g., "T-Dongle S3").
        *   Make sure the key is "Reusable" and has "No expiration".
        *   Click "Generate key".
        *   **Copy the key immediately.** You won't be able to see it again.
    *   Paste the key into the `TAILSCALE_API_KEY` variable in `config.py`.
    *   **Get your Tailnet name:**
        *   Go to your [Tailscale Admin Console](https://login.tailscale.com/admin/settings/general).
        *   Your tailnet name is shown at the top of the page.
    *   Paste the tailnet name into the `TAILSCALE_TAILNET` variable in `config.py`.
4.  **Upload the Code:**
    *   Open the project folder in Visual Studio Code.
    *   Connect your T-Dongle S3 to your computer.
    *   Use the MicroPython extension to upload the files to your device.

## Usage

1.  **Plug it in:** Connect the T-Dongle S3 to the computer you want to control.
2.  **Check the Display:** The screen on the dongle will show you the URL to the web interface.
3.  **Open the Web Interface:** Open the URL in a web browser on another device (like your phone or another computer).
4.  **Start Typing:** Type in the input box on the web page, and the keystrokes will appear on the target computer.

