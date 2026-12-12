import customtkinter as ctk
from tkinter import filedialog
import os
import sys
import json
import ctypes
import subprocess

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("WARP Splinter")
app.geometry("420x550")

icon_path = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "icon.ico")
if os.path.exists(icon_path):
    app.iconbitmap(icon_path)



is_connected = False
xray_process = None
singbox_process = None
app_vars = {}
apps_list = []

BASE_DIR = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
ENGINE_DIR = os.path.join(BASE_DIR, "engine")
XRAY_PATH = os.path.join(ENGINE_DIR, "xray.exe")
XRAY_CONFIG_PATH = os.path.join(ENGINE_DIR, "xray_config.json")
SINGBOX_PATH = os.path.join(ENGINE_DIR, "sing-box.exe")
SINGBOX_CONFIG_PATH = os.path.join(ENGINE_DIR, "config.json")
APPS_FILE = os.path.join(BASE_DIR, "apps.json")

default_apps = [
    {"name": "Discord", "exe": "Discord.exe", "checked": True},
    {"name": "Google Chrome", "exe": "chrome.exe", "checked": False},
    {"name": "Telegram", "exe": "Telegram.exe", "checked": False},
    {"name": "Steam", "exe": "steam.exe", "checked": False}
]

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False

def load_apps():
    global apps_list
    if os.path.exists(APPS_FILE):
        try:
            with open(APPS_FILE, "r", encoding="utf-8") as f:
                apps_list = json.load(f)
                return
        except Exception:
            pass
    apps_list = [dict(item) for item in default_apps]
    save_apps()

def save_apps():
    for item in apps_list:
        exe = item["exe"]
        if exe in app_vars:
            item["checked"] = bool(app_vars[exe].get())
    with open(APPS_FILE, "w", encoding="utf-8") as f:
        json.dump(apps_list, f, indent=2, ensure_ascii=False)

def import_xray_json():
    file_path = filedialog.askopenfilename(
        title="Select Xray AWG JSON file",
        filetypes=[("JSON files", "*.json")]
    )
    if file_path:
        os.makedirs(ENGINE_DIR, exist_ok=True)
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        with open(XRAY_CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        status_label.configure(text="Xray config imported!", text_color="#2ecc71")

def build_singbox_config(selected_exes):
    config = {
        "log": {"level": "warning"},
        "dns": {
            "servers": [
                {"tag": "cloudflare", "type": "udp", "server": "1.1.1.1", "detour": "xray-warp"},
                {"tag": "local", "type": "local"}
            ],
            "rules": [
                {"process_name": selected_exes, "server": "cloudflare"}
            ],
            "final": "local"
        },
        "inbounds": [
            {
                "type": "tun",
                "tag": "tun-in",
                "address": ["172.19.0.1/30"],
                "auto_route": True,
                "strict_route": False
            }
        ],
        "outbounds": [
            {
                "type": "socks",
                "tag": "xray-warp",
                "server": "127.0.0.1",
                "server_port": 10808
            },
            {
                "type": "direct",
                "tag": "direct"
            }
        ],
        "route": {
            "auto_detect_interface": True,
            "default_domain_resolver": "local",
            "rules": [
                {"process_name": ["xray.exe", "sing-box.exe"], "outbound": "direct"},
                {"protocol": "dns", "action": "hijack-dns"},
                {"process_name": selected_exes, "outbound": "xray-warp"}
            ],
            "final": "direct"
        }
    }
    with open(SINGBOX_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

def add_app_checkbox(display_name, exe_name, checked=False):
    if exe_name in app_vars:
        return
    var = ctk.BooleanVar(value=checked)
    cb = ctk.CTkCheckBox(
        apps_frame,
        text=f"{display_name} ({exe_name})",
        variable=var,
        command=save_apps,
        font=("Arial", 13)
    )
    cb.pack(anchor="w", pady=5, padx=10)
    app_vars[exe_name] = var

def add_custom_exe():
    file_path = filedialog.askopenfilename(
        title="Select .exe file",
        filetypes=[("Executable files", "*.exe")]
    )
    if file_path:
        exe_name = os.path.basename(file_path)
        display_name = os.path.splitext(exe_name)[0]
        if exe_name not in app_vars:
            apps_list.append({"name": display_name, "exe": exe_name, "checked": True})
            add_app_checkbox(display_name, exe_name, checked=True)
            save_apps()

def stop_engines():
    global xray_process, singbox_process
    if singbox_process:
        singbox_process.terminate()
        singbox_process = None
    if xray_process:
        xray_process.terminate()
        xray_process = None

def toggle_connection():
    global is_connected, xray_process, singbox_process
    if not is_connected:
        if not is_admin():
            status_label.configure(text="Run as Administrator required!", text_color="#e74c3c")
            return

        if not os.path.exists(XRAY_PATH) or not os.path.exists(SINGBOX_PATH):
            status_label.configure(text="Missing xray.exe or sing-box.exe!", text_color="#e74c3c")
            return

        if not os.path.exists(XRAY_CONFIG_PATH):
            status_label.configure(text="Import Xray JSON first!", text_color="#f39c12")
            return

        selected = [exe for exe, var in app_vars.items() if var.get()]
        if not selected:
            status_label.configure(text="Select at least one app!", text_color="#f39c12")
            return

        save_apps()

        try:
            build_singbox_config(selected)
            flags = subprocess.CREATE_NO_WINDOW
            xray_process = subprocess.Popen(
                [XRAY_PATH, "run", "-c", XRAY_CONFIG_PATH],
                cwd=ENGINE_DIR,
                creationflags=flags
            )
            singbox_process = subprocess.Popen(
                [SINGBOX_PATH, "run", "-c", SINGBOX_CONFIG_PATH],
                cwd=ENGINE_DIR,
                creationflags=flags
            )
            is_connected = True
            status_label.configure(text=f"Status: Connected ({len(selected)} apps)", text_color="#2ecc71")
            connect_btn.configure(text="Disconnect", fg_color="#e74c3c", hover_color="#c0392b")
        except Exception as e:
            stop_engines()
            status_label.configure(text="Engine start error!", text_color="#e74c3c")
            print("Error:", e)
    else:
        stop_engines()
        is_connected = False
        status_label.configure(text="Status: Disconnected", text_color="#e74c3c")
        connect_btn.configure(text="Connect", fg_color="#3498db", hover_color="#2980b9")

def on_closing():
    save_apps()
    stop_engines()
    app.destroy()

app.protocol("WM_DELETE_WINDOW", on_closing)

title_label = ctk.CTkLabel(app, text="WARP Split Tunneling", font=("Arial", 20, "bold"))
title_label.pack(pady=(20, 5))

status_label = ctk.CTkLabel(app, text="Status: Disconnected", font=("Arial", 14), text_color="#e74c3c")
status_label.pack(pady=5)

apps_frame = ctk.CTkScrollableFrame(app, width=340, height=210, label_text="Select Apps to Route")
apps_frame.pack(pady=10)

load_apps()
for item in apps_list:
    add_app_checkbox(item["name"], item["exe"], checked=item.get("checked", False))

btn_row = ctk.CTkFrame(app, fg_color="transparent")
btn_row.pack(pady=5)

add_btn = ctk.CTkButton(btn_row, text="+ Add .exe", command=add_custom_exe, width=155, fg_color="#34495e", hover_color="#2c3e50")
add_btn.pack(side="left", padx=5)

import_btn = ctk.CTkButton(btn_row, text="Import Xray JSON", command=import_xray_json, width=155, fg_color="#8e44ad", hover_color="#732d91")
import_btn.pack(side="left", padx=5)

connect_btn = ctk.CTkButton(app, text="Connect", command=toggle_connection, width=320, height=45, font=("Arial", 15, "bold"))
connect_btn.pack(pady=15)

if not is_admin():
    status_label.configure(text="Warning: Not running as Admin!", text_color="#f39c12")

app.mainloop()
