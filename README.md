# WARP Splinter

A lightweight Windows GUI tool for **Split Tunneling** Cloudflare WARP traffic on a per-application (`.exe`) basis. Route only the apps you choose (such as Discord, specific browsers, or games) through WARP while keeping the rest of your system traffic direct.

## Features
- **Per-App Routing:** Select specific `.exe` processes to route through the tunnel.
- **Custom Executables:** Easily add any game or application via `+ Add .exe`.
- **Persistent Settings:** Automatically saves your app list and checkbox states in `apps.json`.
- **AmneziaWG / Xray Support:** Works seamlessly with obfuscated Xray WARP configs (`xray_config.json`).

## Prerequisites (Core Engines)
This repository contains only the Python GUI launcher. Before running, download the official core engines and place them into the `engine/` folder:

1. **sing-box** (`sing-box.exe` and `libcronet.dll` if included in the archive) — [Download from SagerNet/sing-box Releases](https://github.com) (`windows-amd64.zip`).
2. **Xray-core** (`xray.exe`) — [Download from XTLS/Xray-core Releases](https://github.com) (`Xray-windows-64.zip`).

Your folder structure should look like this:
``text
WARP-Splinter/
├── engine/
│   ├── sing-box.exe
│   └── xray.exe
├── main.py
└── requirements.txt
``

## Installation & Usage
1. Install Python dependencies:
   ``bash
   pip install -r requirements.txt
   ``
2. Run the app **as Administrator** (required to create the virtual TUN network adapter):
   ``bash
   python main.py
   ``
3. Click **Import Xray JSON** to load your WARP Xray configuration, select the apps you want to tunnel, and click **Connect**.

## Building `.exe`
To compile the launcher into a standalone executable with automatic UAC elevation:
``bash
pip install pyinstaller
pyinstaller --noconsole --onefile --uac-admin --name WARPSplinter main.py
``
Move `WARPSplinter.exe` from `dist/` into the root folder next to `engine/`.
