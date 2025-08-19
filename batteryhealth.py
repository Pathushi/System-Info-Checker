import psutil
from plyer import notification
import time
import csv
import platform
import os
import tkinter as tk
from tkinter import ttk

LOW_BATTERY_THRESHOLD = 20  # User can change this value

def get_system_info():
    cpu = platform.processor()
    cpu_cores = f"{psutil.cpu_count(logical=False)} physical, {psutil.cpu_count(logical=True)} logical"
    cpu_freq = f"{psutil.cpu_freq().current:.2f} MHz"
    ram = psutil.virtual_memory()
    ram_info = f"{ram.total // (1024 ** 3)} GB total, {ram.available // (1024 ** 3)} GB available"
    disk = psutil.disk_usage('/')
    disk_info = f"{disk.total // (1024 ** 3)} GB total, {disk.free // (1024 ** 3)} GB free"
    python_ver = platform.python_version()
    os_ver = f"{platform.system()} {platform.release()}"
    cpu_info = platform.processor()
    if "Intel" in cpu_info:
        cpu_gen = "Intel (see model for details)"
    elif "AMD" in cpu_info:
        cpu_gen = "AMD (see model for details)"
    else:
        cpu_gen = "Unknown"
    return {
        "CPU": cpu,
        "CPU Cores": cpu_cores,
        "CPU Frequency": cpu_freq,
        "RAM": ram_info,
        "Storage": disk_info,
        "Python Version": python_ver,
        "OS": os_ver,
        "CPU Generation": cpu_gen
    }

def get_battery_status():
    battery = psutil.sensors_battery()
    percent = battery.percent
    charging = battery.power_plugged
    status = "Charging ⚡" if charging else "Not Charging 🔋"
    full = "Battery Full ✅" if charging and percent == 100 else ""
    return percent, charging, status, full

def log_battery(percent, charging):
    with open("battery_log.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), percent, charging])

def update_gui():
    percent, charging, status, full = get_battery_status()
    battery_label.config(text=f"Battery: {percent}%", foreground="#007acc")
    status_label.config(text=f"Status: {status}", foreground="#444")
    full_label.config(text=full, foreground="#228B22")
    log_battery(percent, charging)
    if not charging and percent < LOW_BATTERY_THRESHOLD:
        notification.notify(
            title="Low Battery Warning ⚠️",
            message=f"Battery is at {percent}%",
            timeout=5
        )
    # Schedule next update in 5 minutes (300000 ms)
    root.after(300000, update_gui)

def show_system_info():
    info = get_system_info()
    for key, value in info.items():
        system_labels[key].config(text=f"{key}: {value}")

def refresh_system_info():
    show_system_info()

def main_gui():
    global root, battery_label, status_label, full_label, system_labels
    root = tk.Tk()
    root.title("Battery Health & System Info Checker")
    root.geometry("420x480")
    try:
        root.iconbitmap(default='battery.ico')
    except Exception:
        pass

    # Header
    header = tk.Label(root, text="Battery Health & System Info Checker", font=("Segoe UI", 16, "bold"), bg="#e6f2ff", pady=10)
    header.pack(fill="x")

    # Battery Info Frame
    battery_frame = tk.Frame(root, bg="#f7fafc", bd=2, relief="groove", padx=10, pady=10)
    battery_frame.pack(fill="x", padx=16, pady=(16, 8))

    battery_label = tk.Label(battery_frame, font=("Segoe UI", 14, "bold"), bg="#f7fafc")
    battery_label.pack(anchor="w", pady=2)
    status_label = tk.Label(battery_frame, font=("Segoe UI", 12), bg="#f7fafc")
    status_label.pack(anchor="w", pady=2)
    full_label = tk.Label(battery_frame, font=("Segoe UI", 12), bg="#f7fafc")
    full_label.pack(anchor="w", pady=2)

    # System Info Frame
    sys_frame = tk.Frame(root, bg="#f0f4f8", bd=2, relief="groove", padx=10, pady=10)
    sys_frame.pack(fill="x", padx=16, pady=(8, 16))

    sys_title = tk.Label(sys_frame, text="System Information", font=("Segoe UI", 14, "bold"), bg="#f0f4f8")
    sys_title.pack(anchor="w", pady=(0, 8))

    system_labels = {}
    for key in ["CPU", "CPU Cores", "CPU Frequency", "RAM", "Storage", "Python Version", "OS", "CPU Generation"]:
        lbl = tk.Label(sys_frame, font=("Segoe UI", 12), bg="#f0f4f8", anchor="w", justify="left")
        lbl.pack(fill="x", pady=2)
        system_labels[key] = lbl

    # Refresh Button
    refresh_btn = ttk.Button(sys_frame, text="Refresh System Info", command=refresh_system_info)
    refresh_btn.pack(anchor="e", pady=(10, 0))

    show_system_info()
    update_gui()
    root.mainloop()

if __name__ == "__main__":
    main_gui()
