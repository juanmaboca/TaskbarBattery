"""TaskbarBattery: connected peripherals and their battery level (Windows).

Created by juanmaboca with the help of Claude.
https://github.com/juanmaboca
Copyright (c) 2026 juanmaboca. MIT License.
"""
import os as _os
import sys as _sys

_base = _os.path.dirname(_sys.executable)
if _os.path.isdir(_os.path.join(_base, "Library", "bin")):  # Python bundled with the app
    _os.add_dll_directory(_os.path.join(_base, "Library", "bin"))
    _os.environ["TCL_LIBRARY"] = _os.path.join(_base, "Library", "lib", "tcl8.6")
    _os.environ["TK_LIBRARY"] = _os.path.join(_base, "Library", "lib", "tk8.6")
import ctypes
import ctypes.wintypes
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import urllib.request
import webbrowser
from tkinter import messagebox

try:
    import hid
    from PIL import Image, ImageDraw, ImageTk
except ImportError:  # first run: install the libraries
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "hidapi", "pillow"],
                       check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        import hid
        from PIL import Image, ImageDraw, ImageTk
    except Exception as e:
        tk.Tk().withdraw()
        messagebox.showerror("TaskbarBattery", f"Could not install the requirements:\n{e}")
        sys.exit(1)

HEADSET_VID = 0x03F0
HEADSET_PIDS = {0x06BE, 0x02CC}  # supported wireless headset


def read_headset(path, command=0x06):
    """command 0x06 = battery, 0x48 = charging. None if there is no reply."""
    dev = hid.device()
    try:
        dev.open_path(path)
        packet = [0x0C, 0x02, 0x03, 0x01, 0x00, command]
        dev.write(packet + [0] * (64 - len(packet)))
        for _ in range(10):  # other messages may arrive first
            r = dev.read(64, 300)
            if len(r) > 6 and r[0] == 0x0C and r[5] == command:
                return r[6] if r[6] <= 100 else None
    except (OSError, ValueError):
        return None
    finally:
        dev.close()
    return None


MOUSE_VID = 0x1532
MOUSE_PIDS = {0x00C4, 0x00C5}  # supported mouse: cable and receiver


def query_mouse(path, command, transaction=0x1F):
    """90-byte feature report. Returns the value or None."""
    report = [0] * 90
    report[1] = transaction  # depends on the model
    report[5], report[6], report[7] = 0x02, 0x07, command
    for byte in report[2:88]:
        report[88] ^= byte
    dev = hid.device()
    try:
        dev.open_path(path)
        if dev.send_feature_report([0] + report) < 0:
            return None
        for _ in range(5):
            time.sleep(0.1)
            r = dev.get_feature_report(0, 91)
            if len(r) >= 91 and r[1] == 0x02 and r[7] == 0x07 and r[8] == command:
                return r[10]
    except (OSError, ValueError):
        return None
    finally:
        dev.close()
    return None


KINDS = (("mouse", "Ratón"), ("keyboard", "Teclado"), ("headset", "Cascos"), ("other", "Otro"))
KEYWORDS = (("headset", ("headset", "headphone", "auricular")),
            ("keyboard", ("keyboard", "keyboard")),
            ("mouse", ("mouse", "mouse")))


def classify(name, info):
    usages = {(d["usage_page"], d["usage"]) for d in info}
    n = name.lower()
    for kind, words in KEYWORDS:
        if any(p in n for p in words):
            return kind
    # Many keyboards also expose a mouse, and many a mouse also a keyboard (for macros):
    # the one on the first USB interface is what the device really is.
    found = []
    for usage, kind in (((1, 2), "mouse"), ((1, 6), "keyboard")):
        numbers = [d.get("interface_number", -1) for d in info
                   if (d["usage_page"], d["usage"]) == usage]
        if numbers:
            found.append((min(numbers), kind))
    return min(found, key=lambda f: f[0])[1] if found else None


# Second mouse family: status is asked with feature report 0x11, reply is bit-inverted
MOUSE2_VIDS = {0x3837, 0x5253}
MOUSE2_PIDS = {0x1000, 0x1001, 0x1009, 0x100A, 0x100B, 0x100C, 0x1020, 0x1021, 0x4150}
MOUSE2_PAGES = {0xFF01, 0xFF0B}


def query_mouse2(path):
    """(percent, charging, model) or None if the mouse does not answer (e.g. asleep)."""
    dev = hid.device()
    try:
        dev.open_path(path)
        if dev.send_feature_report([0x11, 0xF9] + [0xFF] * 19) < 0:
            return None
        for _ in range(5):
            time.sleep(0.05)
            r = dev.get_feature_report(0x11, 65)
            if len(r) >= 13 and r[0] == 0x11 and r[1] == 0xF9:  # echo of the command
                d = [b ^ 0xFF for b in r[2:13]]
                vid, model = d[0] | d[1] << 8, d[2] | d[3] << 8
                # bits 0-2: connection (0 = cable), bit 3: wireless link is up
                connected = d[8] & 8 or (d[8] & 7 == 0 and d[9] > 0)
                if vid in MOUSE2_VIDS and connected and d[9] <= 100:
                    return d[9], d[10] == 1, model
                return None
    except (OSError, ValueError):
        return None
    finally:
        dev.close()
    return None


KEEP_SECONDS = 300  # a sleeping mouse keeps its last level this long
mouse2_last = {}    # (vid, pid) -> (model, percent, time of the reading)


def mouse2_battery(key, info):
    """(battery text or None, model or None)."""
    for d in info:
        if d["usage_page"] in MOUSE2_PAGES:
            status = query_mouse2(d["path"])
            if status:
                percent, charging, model = status
                mouse2_last[key] = (model, percent, time.time())
                return f"{percent} %" + (" +" if charging else ""), model
    model, percent, when = mouse2_last.get(key, (None, 0, 0))
    if time.time() - when < KEEP_SECONDS:
        return f"{percent} %", model
    return None, model


def merge_mice(entries):
    """Cable and receiver of the same mouse become a single item."""
    merged = []
    for entry in entries:
        kind, name, battery, device_id = entry
        for i, other in enumerate(merged):
            if kind == other[0] == "mouse" and (name == other[1] or device_id == other[3]):
                # keep the one with a reading; charging means it is the cable
                rank = lambda e: ("%" in e[2], e[2].endswith("+"))
                if rank(entry) > rank(other):
                    merged[i] = (kind, name, battery, device_id)
                break
        else:
            merged.append(entry)
    return merged


mouse_ok = {}      # pid -> (path, transaction) that answered
mouse_failed = {}  # pid -> when to search again


def mouse_battery(pid, info):
    """Battery text for a mouse of this vendor, or None if not reported."""
    if pid in mouse_ok and mouse_ok[pid][0] not in [d["path"] for d in info]:
        del mouse_ok[pid]  # plugged in again somewhere else: search from scratch
    if pid not in mouse_ok:
        if time.time() < mouse_failed.get(pid, 0):
            return None
        for transaction in (0x1F, 0x3F, 0xFF):
            for d in info:
                if query_mouse(d["path"], 0x80, transaction):
                    mouse_ok[pid] = (d["path"], transaction)
                    break
            if pid in mouse_ok:
                break
        else:
            mouse_failed[pid] = time.time() + 5
            return None
    # the way that worked is remembered, so a sleeping mouse is asked again every round
    path, transaction = mouse_ok[pid]
    level = query_mouse(path, 0x80, transaction)
    if not level:
        return None  # asleep or switched off: asked again in the next round
    charging = query_mouse(path, 0x84, transaction) == 1
    return f"{round(level * 100 / 255)} %" + (" +" if charging else "")


# Third mouse family: battery is asked with a 17-byte vendor report (id 0x08, command 0x04,
# checksum at the end). Message layout from a third party project (MIT), see THIRD_PARTY_LICENSES.txt
# These receivers show up as a keyboard with a generic name, so the models are listed by hand.
MOUSE3_MODELS = {(0x3554, 0xF5D5): "Redragon M916 Pro"}  # (vid, pid) of the receiver -> name
MOUSE3_PAGES = {0xFF04, 0xFF02}
mouse3_ok = {}  # pid -> (path, report size) that answered
mouse3_last = {}  # pid -> (percent, time of the reading)


def query_mouse3(path, size):
    """(percent, charging) or None. size is the length of the output report."""
    payload = [0x04] + [0] * 14
    payload.append((85 - (0x08 + sum(payload))) & 0xFF)
    request = [0x08] + payload + [0] * (size - 17)
    dev = hid.device()
    try:
        dev.open_path(path)
        if dev.write(request) < 0:
            return None
        for _ in range(5):
            r = dev.read(64, 300)
            if not r:
                return None
            start = 1 if len(r) >= 17 and r[0] == 0x08 and r[1] == 0x04 else (
                0 if len(r) >= 16 and r[0] == 0x04 else None)
            if start is not None and 1 <= r[start + 5] <= 100:
                return r[start + 5], r[start + 6] != 0
    except (OSError, ValueError):
        return None
    finally:
        dev.close()
    return None


def read_mouse3(pid, info):
    """(percent, charging) of a mouse of the third family, or None if it does not answer."""
    paths = [d["path"] for d in info]
    if pid in mouse3_ok and mouse3_ok[pid][0] not in paths:
        del mouse3_ok[pid]  # plugged in again somewhere else: search from scratch
    if pid not in mouse3_ok:
        if time.time() < mouse_failed.get(("mouse3", pid), 0):
            return None
        for d in info:
            if d["usage_page"] in MOUSE3_PAGES and d["usage"] == 2:
                for size in (17, 33):
                    if query_mouse3(d["path"], size):
                        mouse3_ok[pid] = (d["path"], size)
                        break
            if pid in mouse3_ok:
                break
        else:
            mouse_failed[("mouse3", pid)] = time.time() + 5
            return None
    return query_mouse3(*mouse3_ok[pid])  # None if asleep: asked again in the next round


def mouse3_battery(pid, info):
    """Battery text, or None. A sleeping mouse keeps its last level for a while."""
    status = read_mouse3(pid, info)
    if status:
        mouse3_last[pid] = (status[0], time.time())
        return f"{status[0]} %" + (" +" if status[1] else "")
    percent, when = mouse3_last.get(pid, (0, 0))
    if time.time() - when < KEEP_SECONDS:
        return f"{percent} %"
    return None


def find_headsetcontrol():
    folders = [getattr(sys, "_MEIPASS", ""), os.path.dirname(os.path.abspath(sys.argv[0]))]
    for c in folders:
        path = os.path.join(c, "headsetcontrol.exe")
        if c and os.path.isfile(path):
            return path
    return None


def read_headsetcontrol():
    """Other headsets. Returns {(vid, pid): (name, battery)}."""
    exe = find_headsetcontrol()
    if not exe:
        return {}
    try:
        output = subprocess.run([exe, "-o", "json"], capture_output=True, text=True, timeout=5,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
        headsets = {}
        for d in json.loads(output).get("devices", []):
            b = d.get("battery", {})
            level, state = b.get("level", -1), b.get("status", "")
            if level >= 0:
                text = f"{level} %" + (" +" if state == "BATTERY_CHARGING" else "")
            else:
                text = "no_reply"
            key = (int(d["id_vendor"], 16), int(d["id_product"], 16))
            headsets[key] = (d.get("device") or d.get("product") or "Cascos", text)
        return headsets
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return {}


BLUETOOTH_QUERY = r"""
[Console]::OutputEncoding = [Text.Encoding]::UTF8
Get-PnpDevice -PresentOnly -ErrorAction SilentlyContinue |
  Where-Object { $_.InstanceId -like 'BTH*' } | ForEach-Object {
    $p = Get-PnpDeviceProperty -InstanceId $_.InstanceId -KeyName '{104EA319-6EE2-4701-BD47-8DDBF425BBE5} 2','{83DA6326-97A6-4088-9453-A1923F573B29} 15'
    $nivel = $p[0].Data
    if ($nivel -ne $null -and $p[1].Data -ne $false) { "$($_.InstanceId)`t$($_.FriendlyName)`t$nivel" }
  }
"""


def read_bluetooth():
    """Bluetooth devices whose battery Windows already knows."""
    if sys.platform != "win32":
        return []
    try:
        output = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", BLUETOOTH_QUERY],
            capture_output=True, encoding="utf-8", errors="replace", timeout=40,
            creationflags=subprocess.CREATE_NO_WINDOW).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    items = {}
    for line in output.splitlines():
        parts = line.split("\t")
        if len(parts) != 3 or not parts[2].isdigit():
            continue
        instance, name, level = parts
        name = name.replace(" Hands-Free AG", "").replace(" Hands-Free", "")
        kind = classify(name, set())
        if kind is None:  # hands-free profile = headset
            kind = "headset" if "111e" in instance.lower() else "other"
        items[name] = (kind, name, f"{level} %", f"bt:{name}")
    return list(items.values())


extras = {"headset": {}, "bluetooth": []}  # filled in the background


# Wireless earbuds announce their battery over Bluetooth Low Energy, without pairing.
# Message layout from a third party project (MIT), see THIRD_PARTY_LICENSES.txt
EARBUDS_COMPANY = 0x004C
EARBUDS_MODELS = {0x2002, 0x200F, 0x2013, 0x200E, 0x2014, 0x2024}
EARBUDS_MIN_SIGNAL = -65   # dBm; weaker ones probably belong to someone else
EARBUDS_KEEP = 120         # seconds shown after the last message
EARBUDS_PART_KEEP = 30     # a part missing from the messages for this long is hidden
earbuds_seen = {}          # model -> [time of the last message, {part: (percent, charging, time)}]


def parse_earbuds(data):
    """(model, left, right) from the manufacturer data, or None."""
    if len(data) < 27 or data[0] != 0x07:
        return None
    model = data[3] | data[4] << 8
    if model not in EARBUDS_MODELS:
        return None
    flipped = not data[5] & 0x20  # the pod that is talking decides the order
    high, low = data[6] >> 4, data[6] & 15
    left, right = (high, low) if flipped else (low, high)
    charging = data[7] >> 4

    def part(level, bit):
        return (level * 10, bool(charging & bit)) if level <= 10 else (None, False)

    return model, part(left, 2 if flipped else 1), part(right, 1 if flipped else 2)


def paired_models(keys):
    """Earbud models among the Bluetooth device keys Windows keeps for paired devices."""
    found = set()
    for key in keys:
        match = re.search(r"VID&[0-9a-f]{4}004c_PID&([0-9a-f]{4})", key, re.IGNORECASE)
        if match and int(match.group(1), 16) in EARBUDS_MODELS:
            found.add(int(match.group(1), 16))
    return found


def address_of(instance):
    """Bluetooth address inside the name of a device instance, or None."""
    match = re.search(r"&([0-9A-F]{12})_C[0-9A-F]+$", instance, re.IGNORECASE)
    return match.group(1) if match else None


def read_paired_earbuds():
    """{model: the name the device has in Windows, or None}."""
    try:
        import winreg
    except ImportError:
        return {}
    local = winreg.HKEY_LOCAL_MACHINE
    enum = r"SYSTEM\CurrentControlSet\Enum\BTHENUM"
    names = r"SYSTEM\CurrentControlSet\Services\BTHPORT\Parameters\Devices"

    def subkeys(path):
        try:
            with winreg.OpenKey(local, path) as k:
                return [winreg.EnumKey(k, i) for i in range(winreg.QueryInfoKey(k)[0])]
        except OSError:
            return []

    def value(path, name):
        try:
            with winreg.OpenKey(local, path) as k:
                return winreg.QueryValueEx(k, name)[0]
        except OSError:
            return None

    def device_name(address):
        raw = value(f"{names}\\{address.lower()}", "Name")
        if isinstance(raw, bytes):
            text = raw.split(b"\0")[0].decode("utf-8", "replace").strip()
            if text:
                return text
        for instance in subkeys(f"{enum}\\Dev_{address}"):
            text = value(f"{enum}\\Dev_{address}\\{instance}", "FriendlyName")
            if text:
                return text
        return None

    paired = {}
    for key in subkeys(enum):
        for model in paired_models([key]):
            addresses = filter(None, map(address_of, subkeys(f"{enum}\\{key}")))
            name = next(filter(None, map(device_name, addresses)), None)
            paired[model] = name or paired.get(model)
    return paired


def earbuds_message(data, signal):
    found = parse_earbuds(data) if signal >= EARBUDS_MIN_SIGNAL else None
    if not found:
        return
    model, *levels = found
    now = time.time()
    seen = earbuds_seen.setdefault(model, [now, {}])
    seen[0] = now
    for part, (percent, charging) in enumerate(levels):
        if percent is not None:
            seen[1][part] = (percent, charging, now)


def earbuds_entries():
    entries = []
    for model, name in sorted(read_paired_earbuds().items()):  # never other people's earbuds
        last, parts = earbuds_seen.get(model, (0, {}))
        heard = time.time() - last < EARBUDS_KEEP
        levels = []
        for part in range(2):
            percent, charging, when = parts.get(part, (None, False, 0))
            fresh = heard and last - when < EARBUDS_PART_KEEP
            levels.append((percent, charging) if fresh else (None, False))
        entries.append(("earbuds", name or "Wireless Earbuds", tuple(levels), f"earbuds:{model:04x}"))
    return entries


def start_earbuds_watcher(watcher=None):
    """Returns the running watcher, or None without Bluetooth Low Energy."""
    try:
        from winrt.windows.devices.bluetooth.advertisement import (
            BluetoothLEAdvertisementWatcher, BluetoothLEAdvertisementWatcherStatus)
        if watcher and watcher.status == BluetoothLEAdvertisementWatcherStatus.STARTED:
            return watcher

        def received(_, args):
            try:
                for item in args.advertisement.manufacturer_data:
                    if item.company_id == EARBUDS_COMPANY:
                        earbuds_message(bytes(item.data), args.raw_signal_strength_in_dbm)
            except (OSError, ValueError, TypeError):
                pass

        watcher = BluetoothLEAdvertisementWatcher()
        watcher.add_received(received)
        watcher.start()
        return watcher
    except (ImportError, OSError, RuntimeError):
        return None


def detect():
    """List of (kind, name, battery text, id)."""
    groups = {}
    for d in hid.enumerate():
        g = groups.setdefault((d["vendor_id"], d["product_id"]), {"name": "", "info": []})
        g["name"] = g["name"] or d["product_string"] or ""
        g["info"].append(d)
    result = []
    for (vid, pid), g in groups.items():
        name = g["name"]
        other = extras["headset"].get((vid, pid))
        if other and not (vid == HEADSET_VID and pid in HEADSET_PIDS):
            result.append(("headset", name or other[0], other[1], f"{vid:04x}:{pid:04x}"))
            continue
        known = MOUSE3_MODELS.get((vid, pid))
        if known:
            name = known
        if not name:  # unnamed virtual entries
            continue
        kind = "mouse" if known else classify(name, g["info"])
        if vid == HEADSET_VID and pid in HEADSET_PIDS:
            kind = "headset"
        if kind is None:
            continue
        battery = "unavailable"
        if vid == HEADSET_VID and pid in HEADSET_PIDS:
            battery = "no_reply"
            for d in g["info"]:
                if d["usage_page"] == 0x01C0 and d["usage"] == 1:
                    percent_var = read_headset(d["path"])
                    if percent_var is not None:
                        battery = f"{percent_var} %"
                        if read_headset(d["path"], 0x48) == 1:
                            battery += " +"  # + = charging
        elif known:
            battery = mouse3_battery(pid, g["info"]) or "no_reply"
        elif vid in MOUSE2_VIDS and kind == "mouse":
            # cable and receiver have different product ids, so every one is asked
            text, model = mouse2_battery((vid, pid), g["info"])
            if text:
                battery = text
            elif pid in MOUSE2_PIDS:
                battery = "no_reply"
            if model:
                result.append((kind, name, battery, f"model:{model:04x}"))
                continue
        elif vid == MOUSE_VID:
            mouse_level = mouse_battery(pid, g["info"])
            if mouse_level:
                battery = mouse_level
            elif pid in MOUSE_PIDS:
                battery = "no_reply"
        result.append((kind, name, battery, f"{vid:04x}:{pid:04x}"))
    return merge_mice(result) + extras["bluetooth"] + earbuds_entries()


REGISTRY_KEY = r"Software\TaskbarBattery"  # options are stored here
DEFAULTS = {"visible_devices": {}, "show_percent": True, "separate_same": False, "order": []}


def load_config():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REGISTRY_KEY) as k:
            return {**DEFAULTS, **json.loads(winreg.QueryValueEx(k, "options")[0])}
    except (ImportError, OSError, ValueError, TypeError):
        return {**DEFAULTS, "visible_devices": {}, "order": []}


def save_config(cfg):
    try:
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REGISTRY_KEY) as k:
            winreg.SetValueEx(k, "options", 0, winreg.REG_SZ, json.dumps(cfg))
    except (ImportError, OSError):
        pass


def taskbar_color(x, y, light):
    """Actual taskbar color at that screen point."""
    fallback = "#eeeeee" if light else "#202020"
    if sys.platform != "win32":
        return fallback
    u = ctypes.windll.user32
    dc = u.GetDC(0)
    c = ctypes.windll.gdi32.GetPixel(dc, x, y)
    u.ReleaseDC(0, dc)
    if c in (-1, 0xFFFFFFFF):
        return fallback
    return "#%02x%02x%02x" % (c & 255, (c >> 8) & 255, (c >> 16) & 255)


def is_light_theme():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
            return winreg.QueryValueEx(k, "SystemUsesLightTheme")[0] == 1
    except (ImportError, OSError):
        return False


def taskbar_rects():
    """Rectangles of the taskbar and of the area that starts at the ^ arrow."""
    u = ctypes.windll.user32
    bar = u.FindWindowW("Shell_TrayWnd", None)
    tray = u.FindWindowExW(bar, None, "TrayNotifyWnd", None)
    r1, r2 = ctypes.wintypes.RECT(), ctypes.wintypes.RECT()
    u.GetWindowRect(bar, ctypes.byref(r1))
    u.GetWindowRect(tray, ctypes.byref(r2))
    return r1, r2


class _Guid(ctypes.Structure):
    _fields_ = [("a", ctypes.c_ulong), ("b", ctypes.c_ushort), ("c", ctypes.c_ushort),
                ("d", ctypes.c_ubyte * 8)]


class _Variant(ctypes.Structure):
    _fields_ = [("vt", ctypes.c_ushort), ("r1", ctypes.c_ushort), ("r2", ctypes.c_ushort),
                ("r3", ctypes.c_ushort), ("value", ctypes.c_void_p), ("extra", ctypes.c_void_p)]


def _guid(text):
    g = _Guid()
    ctypes.oledll.ole32.CLSIDFromString(text, ctypes.byref(g))
    return g


def _method(obj, index, *argtypes):
    """Method number `index` of a COM object, called through its table of methods."""
    table = ctypes.cast(ctypes.c_void_p(obj), ctypes.POINTER(ctypes.c_void_p))[0]
    address = ctypes.cast(ctypes.c_void_p(table), ctypes.POINTER(ctypes.c_void_p))[index]
    return ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *argtypes)(address)


def _release(obj):
    if obj:
        _method(obj, 2)(obj)


_automation = {}  # the Windows UI Automation object and the condition, created once per thread


def widgets_button_enabled():
    """True if the Widgets button is switched on in the Windows taskbar settings."""
    if sys.platform != "win32":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced") as k:
            return winreg.QueryValueEx(k, "TaskbarDa")[0] == 1
    except (ImportError, OSError):
        return False


def widgets_button_span():
    """(left, right) of the Widgets button of the taskbar, or None if it is not found.
    The button sits next to the tray and grows with its content, so the block has to move."""
    if not widgets_button_enabled():
        return None
    ole, user = ctypes.windll.ole32, ctypes.windll.user32
    if not _automation:
        ole.CoInitializeEx(None, 0)
        auto = ctypes.c_void_p()
        if ole.CoCreateInstance(ctypes.byref(_guid("{FF48DBA4-60EF-4201-AA87-54103EEF594E}")), None, 1,
                                ctypes.byref(_guid("{30CBE57D-D9D0-452A-AB13-7AC5AC4825EE}")),
                                ctypes.byref(auto)) < 0:
            return None
        text = ctypes.windll.oleaut32.SysAllocString
        text.restype = ctypes.c_void_p
        condition = ctypes.c_void_p()
        # 30011 = the AutomationId property
        if _method(auto.value, 23, ctypes.c_int, _Variant, ctypes.POINTER(ctypes.c_void_p))(
                auto.value, 30011, _Variant(8, 0, 0, 0, text("WidgetsButton"), 0),
                ctypes.byref(condition)) < 0:
            return None
        _automation.update(auto=auto.value, condition=condition.value)
    bar = user.FindWindowW("Shell_TrayWnd", None)
    root, found = ctypes.c_void_p(), ctypes.c_void_p()
    span = None
    try:
        if _method(_automation["auto"], 6, ctypes.wintypes.HWND, ctypes.POINTER(ctypes.c_void_p))(
                _automation["auto"], bar, ctypes.byref(root)) >= 0 and root.value:
            # 4 = look in all the descendants
            _method(root.value, 5, ctypes.c_int, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))(
                root.value, 4, _automation["condition"], ctypes.byref(found))
            if found.value:
                r = ctypes.wintypes.RECT()
                _method(found.value, 43, ctypes.POINTER(ctypes.wintypes.RECT))(
                    found.value, ctypes.byref(r))
                span = (r.left, r.right)
    finally:
        _release(found.value)
        _release(root.value)
    return span


def is_fullscreen(own):
    u = ctypes.windll.user32
    v = u.GetForegroundWindow()
    window_class = ctypes.create_unicode_buffer(64)
    u.GetClassNameW(v, window_class, 64)
    if v == own or window_class.value in ("Progman", "WorkerW", "Shell_TrayWnd"):
        return False
    r = ctypes.wintypes.RECT()
    u.GetWindowRect(v, ctypes.byref(r))
    return (r.left <= 0 and r.top <= 0 and r.right >= u.GetSystemMetrics(0)
            and r.bottom >= u.GetSystemMetrics(1))


def fullscreen_app_running():
    """True when Windows reports an app in full screen (a game, a presentation).
    It covers exclusive full screen, which the size of the window alone cannot show."""
    if sys.platform != "win32":
        return False
    state = ctypes.c_int()
    try:
        if ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(state)) != 0:
            return False
    except (OSError, AttributeError):
        return False
    return state.value in (2, 3, 4)  # busy (full screen app), Direct3D full screen, presentation


SCALE = 4  # draw big, then shrink to smooth the edges


def make_icon(kind, color, background):
    """24x24 icon (bolt: 12x24) with smooth edges."""
    width = 12 if kind == "bolt" else 24
    im = Image.new("RGBA", (width * 4 * SCALE, 24 * 4 * SCALE))
    d = ImageDraw.Draw(im)
    k = 4 * SCALE

    def p(*v):
        return [n * k for n in v]

    g = round(1.8 * k)  # stroke width
    if kind == "mouse":
        d.rounded_rectangle(p(5.5, 2, 18.5, 22), radius=6.5 * k, outline=color, width=g)
        d.rounded_rectangle(p(11, 5.5, 13, 10.5), radius=k, fill=color)
    elif kind == "headset":
        d.arc(p(3, 3, 21, 23), 180, 360, fill=color, width=g)
        d.line(p(3.9, 12.5, 3.9, 16), fill=color, width=g)
        d.line(p(20.1, 12.5, 20.1, 16), fill=color, width=g)
        d.rounded_rectangle(p(3, 13, 8.5, 21.5), radius=2.4 * k, fill=color)
        d.rounded_rectangle(p(15.5, 13, 21, 21.5), radius=2.4 * k, fill=color)
    elif kind == "keyboard":
        d.rounded_rectangle(p(2, 6, 22, 18), radius=2.5 * k, outline=color, width=g)
        for x in (6, 10, 14, 18):
            d.ellipse(p(x - 1, 9, x + 1, 11), fill=color)
        d.line(p(8, 14.5, 16, 14.5), fill=color, width=g)
    elif kind == "other":  # Bluetooth symbol
        d.line(p(7, 7, 17, 17, 12, 21, 12, 3, 17, 7, 7, 17), fill=color, width=g, joint="curve")
    elif kind == "battery":
        d.rounded_rectangle(p(2, 7, 19, 17), radius=2.5 * k, outline=color, width=g)
        d.rounded_rectangle(p(20, 10, 22.5, 14), radius=k, fill=color)
        d.rectangle(p(5, 10, 13, 14), fill=color)
    elif kind == "bolt":
        d.polygon(p(7, 3, 1.5, 13.5, 5.5, 13.5, 4.5, 21, 10.5, 10, 6.5, 10), fill="#ffc933")
    elif kind == "earbuds":
        for cx, stem in ((7, 8), (17, 14)):
            d.ellipse(p(cx - 4, 3, cx + 4, 11), fill=color)
            d.rounded_rectangle(p(stem, 6, stem + 2.4, 21), radius=1.2 * k, fill=color)
    else:  # cross
        for line in (p(7.5, 7.5, 16.5, 16.5), p(16.5, 7.5, 7.5, 16.5)):
            d.line(line, fill="#ff4d4f", width=round(2.4 * k))
            for x, y in (line[:2], line[2:]):
                r = 1.2 * k
                d.ellipse([x - r, y - r, x + r, y + r], fill="#ff4d4f")
    im = im.resize((width, 24), Image.LANCZOS)
    # blend with the taskbar color
    base = Image.new("RGBA", im.size, background)
    base.alpha_composite(im)
    return base.convert("RGB")


def visible(cfg, e):
    return cfg["visible_devices"].get(e[3], e[2] != "unavailable")  # default: only with battery


KIND_ORDER = ("mouse", "headset", "earbuds", "keyboard", "other")


def ordered(cfg, found):
    """The user's order; devices never moved go after it, grouped by kind."""
    saved = cfg["order"]

    def key(e):
        if e[3] in saved:
            return 0, saved.index(e[3])
        return 1, KIND_ORDER.index(e[0]) if e[0] in KIND_ORDER else len(KIND_ORDER)

    return sorted(found, key=key)


def place_device(cfg, found, device_id, index):
    """Puts a device at that position of the list."""
    ids = [e[3] for e in ordered(cfg, found)]
    ids.remove(device_id)
    ids.insert(index, device_id)
    # unplugged devices keep their saved place at the end
    cfg["order"] = ids + [d for d in cfg["order"] if d not in ids]


def round_corners(window):
    """Rounded corners like Windows 11."""
    window.update_idletasks()
    if sys.platform == "win32":
        h = ctypes.windll.user32.GetAncestor(window.winfo_id(), 2)
        v = ctypes.c_int(3)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(h, 33, ctypes.byref(v), 4)


def refresh_icon(color, background):
    k = 4
    im = Image.new("RGB", (18 * k, 18 * k), background)
    d = ImageDraw.Draw(im)
    d.arc([3 * k, 3 * k, 15 * k, 15 * k], 20, 320, fill=color, width=2 * k - 2)
    d.polygon([11 * k, 6.5 * k, 16 * k, 7 * k, 15.5 * k, 2 * k], fill=color)
    return im.resize((18, 18), Image.LANCZOS)


LANGUAGES = {"es": "Español", "en": "English", "fr": "Français",
             "de": "Deutsch", "it": "Italiano", "pt": "Português"}
# orden: es, en, fr, de, it, pt
TEXTS = {
    "created_by": ("Creado por", "Created by", "Créé par", "Erstellt von", "Creato da", "Criado por"),
    "customize": ("Personalizar", "Customize", "Personnaliser", "Anpassen", "Personalizza", "Personalizar"),
    "exit": ("Salir", "Exit", "Quitter", "Beenden", "Esci", "Sair"),
    "peripherals": ("Periféricos", "Peripherals", "Périphériques", "Geräte", "Periferiche", "Periféricos"),
    "show_percent": ("Mostrar porcentaje", "Show percentage", "Afficher le pourcentage", "Prozent anzeigen", "Mostra percentuale", "Mostrar percentagem"),
    "separate_same": ("Separar los del mismo tipo", "Separate devices of the same type", "Séparer les appareils du même type", "Geräte gleichen Typs trennen", "Separa i dispositivi dello stesso tipo", "Separar os do mesmo tipo"),
    "none_found": ("No se detecta ninguno", "None detected", "Aucun détecté", "Keine gefunden", "Nessuno rilevato", "Nenhum detetado"),
    "nothing": ("Nada que mostrar", "Nothing to show", "Rien à afficher", "Nichts anzuzeigen", "Niente da mostrare", "Nada para mostrar"),
    "charging": ("cargando", "charging", "en charge", "lädt", "in carica", "a carregar"),
    "left": ("Izquierdo", "Left", "Gauche", "Links", "Sinistro", "Esquerdo"),
    "right": ("Derecho", "Right", "Droit", "Rechts", "Destro", "Direito"),
    "left_short": ("I", "L", "G", "L", "S", "E"),
    "right_short": ("D", "R", "D", "R", "D", "D"),
    "not_detected": ("no detectado", "not detected", "non détecté", "nicht erkannt", "non rilevato", "não detetado"),
    "unavailable": ("batería no disponible", "battery not available", "batterie indisponible", "Akkustand nicht verfügbar", "batteria non disponibile", "bateria indisponível"),
    "no_reply": ("sin respuesta", "No data", "pas de réponse", "keine Antwort", "nessuna risposta", "sem resposta"),
    "mouse": ("Ratón", "Mouse", "Souris", "Maus", "Mouse", "Rato"),
    "keyboard": ("Teclado", "Keyboard", "Clavier", "Tastatur", "Tastiera", "Teclado"),
    "headset": ("Cascos", "Headset", "Casque", "Headset", "Cuffie", "Auscultadores"),
    "other": ("Otro", "Other", "Autre", "Sonstiges", "Altro", "Outro"),
    "settings": ("Ajustes", "Settings", "Paramètres", "Einstellungen", "Impostazioni", "Definições"),
    "language": ("Idioma", "Language", "Langue", "Sprache", "Lingua", "Idioma"),
    "check_updates": ("Buscar actualizaciones", "Check for updates", "Rechercher des mises à jour", "Nach Updates suchen", "Cerca aggiornamenti", "Procurar atualizações"),
    "checking": ("Buscando…", "Checking…", "Recherche…", "Suche läuft…", "Ricerca in corso…", "A procurar…"),
    "up_to_date": ("Tienes la última versión", "You have the latest version", "Vous avez la dernière version", "Du hast die neueste Version", "Hai l'ultima versione", "Tem a versão mais recente"),
    "check_failed": ("No se pudo comprobar", "Could not check", "Vérification impossible", "Prüfung fehlgeschlagen", "Controllo non riuscito", "Não foi possível verificar"),
    "new_version": ("Nueva versión disponible", "New version available", "Nouvelle version disponible", "Neue Version verfügbar", "Nuova versione disponibile", "Nova versão disponível"),
    "your_version": ("Tienes la", "You have", "Vous avez la", "Du hast", "Hai la", "Tem a"),
    "update": ("Actualizar", "Update", "Mettre à jour", "Aktualisieren", "Aggiorna", "Atualizar"),
    "cancel": ("Cancelar", "Cancel", "Annuler", "Abbrechen", "Annulla", "Cancelar"),
    "never": ("No volver a mostrar", "Don't show again", "Ne plus afficher", "Nicht mehr anzeigen", "Non mostrare più", "Não mostrar novamente"),
    "downloading": ("Descargando…", "Downloading…", "Téléchargement…", "Wird heruntergeladen…", "Download in corso…", "A transferir…"),
    "download_failed": ("No se pudo descargar", "Download failed", "Échec du téléchargement", "Download fehlgeschlagen", "Download non riuscito", "Falha na transferência"),
    "no_devices": ("¿No ves tus periféricos?", "Can't see your peripherals?", "Vous ne voyez pas vos périphériques ?", "Siehst du deine Geräte nicht?", "Non vedi le tue periferiche?", "Não vê os seus periféricos?"),
    "request": ("Solicítalo", "Request it", "Demandez-le", "Anfragen", "Richiedilo", "Peça-o"),
    "open_issue": ("Abrir una incidencia", "Open an issue", "Ouvrir un ticket", "Ticket öffnen", "Apri una segnalazione", "Abrir uma ocorrência"),
    "fill_form": ("Rellenar un formulario", "Fill in a form", "Remplir un formulaire", "Formular ausfüllen", "Compila un modulo", "Preencher um formulário"),
    "autostart": ("Iniciar con Windows", "Start with Windows", "Lancer avec Windows", "Mit Windows starten", "Avvia con Windows", "Iniciar com o Windows"),
}
APP_NAME = "TaskbarBattery"
SHORTCUT_NAME = "Taskbar Battery"  # name of the shortcuts, as shown in Windows search
AUTHOR = "juanmaboca"
AUTHOR_URL = "https://github.com/juanmaboca"
VERSION = "1.5.1"  # keep in step with setup.nsi and the release tag
REPOSITORY = "juanmaboca/TaskbarBattery"
ISSUES_URL = f"https://github.com/{REPOSITORY}/issues/new"
FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSe3339d8Bv6rwXhhfcAYB4wbrLg5tgpSAel3VeUTxV3ca1liw/viewform"
INSTALLER = "TaskbarBattery-Setup.exe"
UPDATE_PREFIX = "TaskbarBattery-update-"
current_language = "en"


def t(key):
    return TEXTS[key][list(LANGUAGES).index(current_language)]


def version_tuple(text):
    parts = [int(n) for n in text.strip().lstrip("vV").split(".")]
    return tuple(parts + [0] * (3 - len(parts)))


def latest_release():
    """Newer published version as a dict, or None. Raises OSError / ValueError."""
    request = urllib.request.Request(f"https://api.github.com/repos/{REPOSITORY}/releases/latest",
                                     headers={"User-Agent": APP_NAME})
    with urllib.request.urlopen(request, timeout=10) as reply:
        data = json.load(reply)
    if version_tuple(data.get("tag_name", "")) <= version_tuple(VERSION):
        return None
    prefix = f"https://github.com/{REPOSITORY}/releases/download/"
    for asset in data.get("assets", []):
        url = asset.get("browser_download_url", "")
        if asset.get("name") == INSTALLER and url.startswith(prefix):
            notes = (data.get("body") or "").replace("\r", "").replace("**", "").replace("`", "")
            return {"version": data["tag_name"].lstrip("vV"), "url": url,
                    "digest": asset.get("digest") or "", "notes": notes.strip()}
    return None


def notes_for(notes, language):
    """Release notes may have one "## Language" section each; without them, all is shown."""
    sections, current = {}, None
    for line in notes.split("\n"):
        title = line.strip().lstrip("#").strip().casefold()
        code = next((c for c, name in LANGUAGES.items() if name.casefold() == title), None)
        if line.startswith("#") and code:
            current = sections.setdefault(code, [])
        elif current is not None:
            current.append(line)
    chosen = sections.get(language) or sections.get("en")
    return "\n".join(chosen).strip() if chosen else notes


def download_installer(release):
    """Saves the new installer in a temporary folder and returns its path."""
    path = os.path.join(tempfile.mkdtemp(prefix=UPDATE_PREFIX), INSTALLER)
    checksum = hashlib.sha256()
    request = urllib.request.Request(release["url"], headers={"User-Agent": APP_NAME})
    with urllib.request.urlopen(request, timeout=30) as reply, open(path, "wb") as f:
        for block in iter(lambda: reply.read(65536), b""):
            checksum.update(block)
            f.write(block)
    if release["digest"].startswith("sha256:") and release["digest"][7:] != checksum.hexdigest():
        raise ValueError("damaged download")
    return path


def delete_downloads():
    """Removes installers left in the temporary folder by earlier updates."""
    folder = tempfile.gettempdir()
    for name in os.listdir(folder):
        if name.startswith(UPDATE_PREFIX):
            shutil.rmtree(os.path.join(folder, name), ignore_errors=True)


def default_language():
    """El elegido al instalar; si no, el de Windows."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REGISTRY_KEY) as k:
            code = winreg.QueryValueEx(k, "installer_language")[0]
            if code in LANGUAGES:
                return code
    except (ImportError, OSError):
        pass
    if sys.platform == "win32":
        primary = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
        return {0x0A: "es", 0x0C: "fr", 0x07: "de", 0x10: "it", 0x16: "pt"}.get(primary, "en")
    return "en"


def flag_icon(code):
    """Bandera pequeña dibujada (Windows no muestra las banderas emoji)."""
    im = Image.new("RGB", (240, 160), "white")
    d = ImageDraw.Draw(im)
    box = lambda color, *xy: d.rectangle(xy, fill=color)
    if code == "es":
        box("#aa151b", 0, 0, 240, 160); box("#f1bf00", 0, 40, 240, 119)
    elif code == "fr":
        box("#002395", 0, 0, 79, 160); box("#ed2939", 160, 0, 240, 160)
    elif code == "it":
        box("#009246", 0, 0, 79, 160); box("#ce2b37", 160, 0, 240, 160)
    elif code == "de":
        box("#000000", 0, 0, 240, 53); box("#dd0000", 0, 54, 240, 106); box("#ffce00", 0, 107, 240, 160)
    elif code == "pt":
        box("#006600", 0, 0, 95, 160); box("#ff0000", 96, 0, 240, 160)
        d.ellipse([66, 50, 126, 110], fill="#ffcc00")
        d.ellipse([80, 64, 112, 96], fill="#ffffff")
    else:  # en: bandera britanica
        box("#012169", 0, 0, 240, 160)
        for color, w in (("white", 34), ("#c8102e", 14)):
            d.line([0, 0, 240, 160], fill=color, width=w)
            d.line([0, 160, 240, 0], fill=color, width=w)
        box("white", 94, 0, 146, 160); box("white", 0, 54, 240, 106)
        box("#c8102e", 104, 0, 136, 160); box("#c8102e", 0, 64, 240, 96)
    d.rectangle([0, 0, 239, 159], outline="#888888", width=6)
    return im.resize((24, 16), Image.LANCZOS)


def autostart_path(name=SHORTCUT_NAME):
    return os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu",
                        "Programs", "Startup", name + ".lnk")


def set_autostart(enabled):
    path = autostart_path()
    if not enabled:
        for old in (path, autostart_path(APP_NAME)):  # earlier versions had no space in the name
            if os.path.exists(old):
                os.remove(old)
        return
    script = os.path.abspath(sys.argv[0])
    env = {**os.environ, "BM_LINK": path, "BM_TARGET": sys.executable, "BM_ARGS": f'"{script}"',
           "BM_ICON": os.path.join(os.path.dirname(script), "bolt.ico")}
    code = ("$a=(New-Object -ComObject WScript.Shell).CreateShortcut($env:BM_LINK);"
            "$a.TargetPath=$env:BM_TARGET;$a.Arguments=$env:BM_ARGS;"
            "if(Test-Path $env:BM_ICON){$a.IconLocation=$env:BM_ICON};$a.Save()")
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", code], env=env,
                   check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def paint(c, found, color, background, cfg):
    """Draws the chosen items. Returns (width, tooltip text of each item)."""
    c.delete("all")
    c.config(bg=background)
    c.images = []  # tkinter needs the references to be kept

    def place(x, kind, tag):
        photo = ImageTk.PhotoImage(make_icon(kind, color, background), master=c)
        c.images.append(photo)
        c.create_image(x, 16, image=photo, anchor="w", tags=tag)
        return x + photo.width()

    texts = {}
    x = 6
    previous = None
    for kind, name, battery, _id in ordered(cfg, found):
        if not visible(cfg, (kind, name, battery, _id)):
            continue
        # a line between kinds; between devices of one kind only if chosen
        if previous and (previous != kind or cfg["separate_same"]):
            c.create_line(x + 2, 8, x + 2, 24, fill="#777777")
            x += 12
        previous = kind
        tag = f"e{len(texts)}"
        if kind == "earbuds":
            lines = [name]
            for label, (percent, charging) in zip(("left", "right"), battery):
                value = t("no_reply") if percent is None else f"{percent} %"
                lines.append(f"{t(label)}: {value}" + (f" ({t('charging')})" if charging else ""))
            texts[tag] = "\n".join(lines)
            start = x
            x = place(x, "earbuds", tag) + 4
            for label, (percent, charging) in zip(("left_short", "right_short"), battery):
                if cfg["show_percent"]:
                    letter = t(label) + " "
                    text = letter if percent is None else f"{letter}{percent}%"
                    item = c.create_text(x, 15, text=text, anchor="w", fill=color,
                                         font=("Segoe UI Semibold", 10), tags=tag)
                    x = c.bbox(item)[2] + 1
                    if percent is None:
                        x = place(x, "cross", tag)
                if charging:
                    x = place(x, "bolt", tag)
                x += 7 if cfg["show_percent"] else 1
            area = c.create_rectangle(start, 0, x, 32, fill=background, outline="", tags=tag)
            c.tag_lower(area)
            continue
        if "%" in battery:
            detail = battery.replace(" +", f" ({t('charging')})")
        else:
            detail = t(battery) if battery else ""
        detail = detail[:1].upper() + detail[1:]
        texts[tag] = f"{name}\n{detail}" if detail else name
        start = x
        x = place(x, kind, tag) + 4
        if "%" in battery:
            if cfg["show_percent"]:
                label_id = c.create_text(x, 15, text=battery.split()[0] + "%", anchor="w",
                                  fill=color, font=("Segoe UI Semibold", 10), tags=tag)
                x = c.bbox(label_id)[2] + 1
            if battery.endswith("+"):
                x = place(x, "bolt", tag)
            x += 6
        elif cfg["show_percent"]:
            x = place(x - 4, "cross", tag) + 4
        else:
            x += 4
        # hit area behind, so hover does not require touching a line
        area = c.create_rectangle(start, 0, x, 32, fill=background, outline="", tags=tag)
        c.tag_lower(area)
    if not texts:  # nothing selected: leave something to right-click
        x = place(x, "battery", "e0") + 6
        texts["e0"] = t("nothing")
    return x, texts


def already_running():
    """True if another copy holds the lock. Windows releases it when the app closes."""
    if sys.platform != "win32":
        return False
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    already_running.lock = kernel.CreateMutexW(None, False, "TaskbarBattery_single_instance")
    return ctypes.get_last_error() == 183  # ERROR_ALREADY_EXISTS


def main():
    if already_running():
        return
    windows = sys.platform == "win32"
    if windows:
        import ctypes.wintypes
        ctypes.windll.user32.SetProcessDPIAware()
    window = tk.Tk()
    window.overrideredirect(True)
    window.attributes("-topmost", True)
    canvas = tk.Canvas(window, height=32, width=200, highlightthickness=0)
    canvas.pack()
    global current_language
    icon_file = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "bolt.ico")
    if windows and os.path.isfile(icon_file):
        window.iconbitmap(default=icon_file)
    cfg = load_config()
    hit_window = tk.Toplevel(window)
    hit_window.overrideredirect(True)
    hit_window.attributes("-topmost", True)
    hit_window.attributes("-alpha", 0.01)
    state = {"width": 200, "texts": {}, "background": None, "painted": None,
              "devices": [], "tooltip": None, "pending": None, "hover": None, "options": None,
              "widgets": None, "hidden": False}
    wake = threading.Event()
    current_language = cfg.get("language") or default_language()
    if current_language not in LANGUAGES:
        current_language = "en"

    def read_loop():  # in the background so the window does not freeze
        while True:
            try:
                state["devices"] = detect()
            except (OSError, ValueError):
                pass
            wake.wait(1)
            wake.clear()

    wake_extras = threading.Event()

    def read_extras_loop():  # slow tasks, kept apart
        last_bt = 0
        watcher = None
        while True:
            watcher = start_earbuds_watcher(watcher)
            extras["headset"] = read_headsetcontrol()
            if wake_extras.is_set() or time.time() - last_bt > 60:
                wake_extras.clear()
                extras["bluetooth"] = read_bluetooth()
                last_bt = time.time()
            wake_extras.wait(10)

    def read_widgets_loop():  # where the Widgets button is, so the block does not cover it
        misses = 0
        while True:
            try:
                span = None if state["hidden"] else widgets_button_span()
            except (OSError, ValueError, TypeError, AttributeError):
                span = None
            if span:
                state["widgets"], misses = span, 0
            else:
                misses += 1
                # Windows hides the button from the automation for a while when its content
                # changes: the last place is kept, unless the button was switched off
                if misses >= 10 or not widgets_button_enabled():
                    state["widgets"] = None
            time.sleep(2)

    def hide_tooltip():
        if state["pending"]:
            window.after_cancel(state["pending"])
            state["pending"] = None
        if state["tooltip"]:
            state["tooltip"].destroy()
            state["tooltip"] = None

    def fade_in(a, x, y, step=1):
        if a.winfo_exists() and step <= 8:  # fades in while sliding up
            a.attributes("-alpha", step / 8)
            a.geometry(f"+{x}+{y + 8 - step}")
            window.after(16, fade_in, a, x, y, step + 1)

    def show_tooltip(animate=True):
        hide_tooltip()
        tag = state["hover"]
        box = canvas.bbox(tag) if tag else None
        if not box:
            return
        a = tk.Toplevel(window)
        a.overrideredirect(True)
        a.attributes("-topmost", True)
        a.attributes("-alpha", 0.0 if animate else 1.0)
        light = is_light_theme()
        tk.Label(a, text=state["texts"].get(tag, ""), bg="#f9f9f9" if light else "#2c2c2c",
                 fg="#1a1a1a" if light else "#ffffff", font=("Segoe UI", 9), padx=10, pady=6,
                 justify="center").pack()
        round_corners(a)
        center = canvas.winfo_rootx() + (box[0] + box[2]) // 2
        x = min(center - a.winfo_reqwidth() // 2, a.winfo_screenwidth() - a.winfo_reqwidth() - 4)
        y = canvas.winfo_rooty() - a.winfo_reqheight() - 10
        a.geometry(f"+{x}+{y}")
        state["tooltip"] = a
        if animate:
            fade_in(a, x, y)

    def on_motion(e):
        new_tag = None
        for item in canvas.find_overlapping(e.x, e.y, e.x, e.y):
            for t in canvas.gettags(item):
                if t in state["texts"]:
                    new_tag = t
        if new_tag != state["hover"]:
            state["hover"] = new_tag
            hide_tooltip()
            if new_tag:  # delay before showing, like Windows
                state["pending"] = window.after(400, show_tooltip)

    def on_leave(_):
        state["hover"] = None
        hide_tooltip()

    def refresh():
        light = is_light_theme()
        color = "#000000" if light else "#ffffff"
        background = state["background"] or taskbar_color(0, 0, light)
        if windows and canvas.winfo_viewable():  # sample a pixel next to the block
            background = taskbar_color(window.winfo_x() - 3, window.winfo_y() + 16, light)
        elif not windows:
            background = taskbar_color(0, 0, light)
        state["background"] = background
        snapshot = (color, background, list(state["devices"]), json.dumps(cfg, sort_keys=True))
        if snapshot != state["painted"]:  # redraw only when something changes
            state["painted"] = snapshot
            if windows:  # pixels in the taskbar color become transparent
                window.attributes("-transparentcolor", background)
            hit_window.config(bg=background)  # same color as the taskbar, so it cannot be seen
            state["width"], state["texts"] = paint(canvas, state["devices"], color, background, cfg)
            canvas.config(width=state["width"])
            window.config(bg=background)  # any leftover area is transparent too
            if windows and window.winfo_viewable():
                position()  # resize the window together with the drawing
            if state["tooltip"]:
                show_tooltip(animate=False)
        window.after(200, refresh)

    def force_update():
        mouse_failed.clear()
        wake_extras.set()
        wake.set()

    def open_settings():
        if state["options"] and state["options"].winfo_exists():
            state["options"].lift()
            return
        o = state["options"] = tk.Toplevel(window)
        o.withdraw()
        o.title(t("customize"))
        o.attributes("-topmost", True)
        o.resizable(False, False)
        frame = tk.Frame(o, padx=24, pady=18)
        frame.pack()
        header = tk.Frame(frame)
        header.pack(fill="x")
        tk.Label(header, text=t("peripherals"), font=("Segoe UI Semibold", 10)).pack(side="left")
        window_color = "#%02x%02x%02x" % tuple(c // 256 for c in o.winfo_rgb(o.cget("bg")))
        photo = ImageTk.PhotoImage(refresh_icon("#1a1a1a", window_color), master=o)
        button = tk.Button(header, image=photo, command=force_update, relief="flat", bd=0,
                           highlightthickness=0, bg=window_color, activebackground=window_color)
        button.image = photo
        button.pack(side="right", padx=(30, 0))
        items_list = tk.Frame(frame)
        items_list.pack(fill="x", pady=6)

        def toggle_device(device_id, v):
            cfg["visible_devices"][device_id] = v.get()
            save_config(cfg)

        def toggle_percent():
            cfg["show_percent"] = percent_var.get()
            save_config(cfg)

        def toggle_separate():
            cfg["separate_same"] = separate_var.get()
            save_config(cfg)

        rows = []  # [device id, row widget], top to bottom
        dragging = []  # the row being dragged, if any

        def paint_row(line, color):
            for widget in (line, *line.winfo_children()):
                widget.config(bg=color)

        def start_drag(row):
            dragging[:] = [row]
            paint_row(row[1], "#cce4f7")

        def drag(e):
            if not dragging:
                return
            row = dragging[0]
            # new position: how many of the other rows are above the pointer
            index = sum(e.y_root > other.winfo_rooty() + other.winfo_height() // 2
                        for _, other in (r for r in rows if r is not row))
            if index != rows.index(row):
                rows.remove(row)
                rows.insert(index, row)
                for _, line in rows:
                    line.pack_forget()
                for _, line in rows:
                    line.pack(fill="x", pady=1)
                items_list.update_idletasks()

        def drop(_):
            if not dragging:
                return
            device_id, line = dragging.pop()
            paint_row(line, window_color)
            index = [r[0] for r in rows].index(device_id)
            place_device(cfg, state["devices"], device_id, index)
            save_config(cfg)

        tk.Frame(frame, height=1, bg="#cccccc").pack(fill="x", pady=(14, 12))
        percent_var = tk.BooleanVar(o, cfg["show_percent"])
        tk.Checkbutton(frame, text=t("show_percent"), variable=percent_var,
                       command=toggle_percent).pack(anchor="w")
        separate_var = tk.BooleanVar(o, cfg["separate_same"])
        tk.Checkbutton(frame, text=t("separate_same"), variable=separate_var,
                       command=toggle_separate).pack(anchor="w", pady=(6, 0))

        def place_above():
            o.update_idletasks()
            right = window.winfo_x() + window.winfo_width()
            x = max(0, right - o.winfo_reqwidth())
            y = max(0, window.winfo_y() - o.winfo_reqheight() - 45)  # 45: title bar
            o.geometry(f"+{x}+{y}")

        def fill_list(previous=None):
            if not o.winfo_exists():
                return
            current = [(e[1], e[3], visible(cfg, e)) for e in ordered(cfg, state["devices"])]
            # order alone does not rebuild: dragging already moved the rows
            if dragging:
                current = previous
            elif previous is None or sorted(current) != sorted(previous):  # plugged or unplugged
                for child in items_list.winfo_children():
                    child.destroy()
                rows.clear()
                for name, device_id, checked in current:
                    v = tk.BooleanVar(o, checked)
                    line = tk.Frame(items_list)
                    line.pack(fill="x", pady=1)
                    row = [device_id, line]
                    rows.append(row)
                    handle = tk.Label(line, text="\u2261", font=("Segoe UI", 13),
                                      fg="#666666", cursor="fleur", padx=4)
                    handle.pack(side="left")
                    handle.bind("<ButtonPress-1>", lambda _, r=row: start_drag(r))
                    handle.bind("<B1-Motion>", drag)
                    handle.bind("<ButtonRelease-1>", drop)
                    tk.Checkbutton(line, text=name, variable=v,
                                   command=lambda i=device_id, v=v: toggle_device(i, v)).pack(
                                       side="left", padx=(4, 0))
                if not current:
                    tk.Label(items_list, text=t("none_found")).pack(anchor="w")
                place_above()
            o.after(500, fill_list, current)

        fill_list()
        o.deiconify()

    def open_preferences():
        previous = state.get("preferences")
        if previous and previous.winfo_exists():
            previous.lift()
            return
        p = state["preferences"] = tk.Toplevel(window)
        p.title(t("settings"))
        p.attributes("-topmost", True)
        p.resizable(False, False)
        frame = tk.Frame(p, padx=18, pady=12)
        frame.pack()
        tk.Label(frame, text=t("language"), font=("Segoe UI Semibold", 10)).pack(anchor="w")
        choice = tk.StringVar(p, current_language)
        p.flags = {code: ImageTk.PhotoImage(flag_icon(code), master=p) for code in LANGUAGES}
        selector = tk.Menubutton(frame, text="  " + LANGUAGES[current_language] + "   \u25be",
                                 image=p.flags[current_language], compound="left", relief="flat",
                                 bd=0, highlightthickness=0, padx=10, pady=5, anchor="w", width=180)
        options = tk.Menu(selector, tearoff=0)
        # English first; LANGUAGES keeps the order used by TEXTS
        for code, label in sorted(LANGUAGES.items(), key=lambda item: item[0] != "en"):
            options.add_radiobutton(label="  " + label, image=p.flags[code], compound="left",
                                    value=code, variable=choice,
                                    command=lambda: change_language(choice.get()))
        selector.config(menu=options)
        selector.pack(anchor="w", pady=(4, 0))
        auto = tk.BooleanVar(p, os.path.exists(autostart_path()))

        def toggle_autostart():
            try:
                set_autostart(auto.get())
            except (OSError, subprocess.SubprocessError):
                auto.set(os.path.exists(autostart_path()))

        tk.Checkbutton(frame, text=t("autostart"), variable=auto,
                       command=toggle_autostart).pack(anchor="w", pady=(10, 0))
        result = tk.Label(frame, text=f"{APP_NAME} {VERSION}", fg="#666666")

        def checked(release, error):
            if not p.winfo_exists():
                return
            check.config(state="normal")
            if error:
                result.config(text=t("check_failed"))
            elif release:
                result.config(text=t("new_version"))
                show_update(release)
            else:
                result.config(text=t("up_to_date"))

        def check_now():
            check.config(state="disabled")
            result.config(text=t("checking"))
            in_background(latest_release, checked)

        check = tk.Button(frame, text=t("check_updates"), command=check_now, padx=8)
        check.pack(anchor="w", pady=(10, 2))
        result.pack(anchor="w")
        missing = tk.Frame(frame)
        missing.pack(anchor="w", pady=(12, 0))
        tk.Label(missing, text=t("no_devices")).pack(side="left")
        request = tk.Label(missing, text=t("request"), fg="#0067c0", cursor="hand2",
                           font=("Segoe UI", 9, "underline"))
        request.pack(side="left", padx=(4, 0))
        choices = tk.Menu(request, tearoff=0)
        choices.add_command(label=t("open_issue"), command=lambda: webbrowser.open(ISSUES_URL))
        if FORM_URL:
            choices.add_command(label=t("fill_form"), command=lambda: webbrowser.open(FORM_URL))
        request.bind("<Button-1>", lambda e: choices.tk_popup(e.x_root, e.y_root))
        credit = tk.Label(frame, text=f"{t('created_by')} {AUTHOR}", fg="#0067c0",
                          cursor="hand2", font=("Segoe UI", 9, "underline"))
        credit.pack(anchor="w", pady=(6, 0))
        credit.bind("<Button-1>", lambda _: webbrowser.open(AUTHOR_URL))
        p.update_idletasks()
        x = max(0, window.winfo_x() + window.winfo_width() - p.winfo_reqwidth())
        y = max(0, window.winfo_y() - p.winfo_reqheight() - 45)
        p.geometry(f"+{x}+{y}")

    def in_background(task, done):
        """Runs task in a thread; done(result, error) is called back in the window thread."""
        box = []

        def work():
            try:
                box.append((task(), None))
            except Exception as error:  # network, disk or unexpected reply
                box.append((None, error))

        def wait():
            if box:
                done(*box[0])
            else:
                window.after(200, wait)

        threading.Thread(target=work, daemon=True).start()
        wait()

    def show_update(release):
        previous = state.get("update")
        if previous and previous.winfo_exists():
            previous.lift()
            return
        u = state["update"] = tk.Toplevel(window)
        u.title(t("new_version"))
        u.attributes("-topmost", True)
        u.resizable(False, False)
        frame = tk.Frame(u, padx=18, pady=14)
        frame.pack()
        tk.Label(frame, text=f"{APP_NAME} {release['version']}",
                 font=("Segoe UI Semibold", 13)).pack(anchor="w")
        tk.Label(frame, text=f"{t('your_version')} {VERSION}").pack(anchor="w")
        box = tk.Frame(frame)
        box.pack(pady=10)
        notes = tk.Text(box, width=52, height=10, wrap="word", font=("Segoe UI", 9),
                        relief="solid", bd=1, padx=8, pady=6)
        bar = tk.Scrollbar(box, command=notes.yview)
        notes.config(yscrollcommand=bar.set)
        notes.insert("1.0", notes_for(release["notes"], current_language))
        notes.config(state="disabled")
        notes.pack(side="left")
        bar.pack(side="left", fill="y")
        status = tk.Label(frame, text="")
        status.pack(anchor="w")
        buttons = tk.Frame(frame)
        buttons.pack(fill="x")

        def never():
            cfg["skipped_version"] = release["version"]
            save_config(cfg)
            u.destroy()

        def done(path, error):
            if not error:
                try:
                    # silent: the installer closes this copy, replaces it and opens the new one
                    subprocess.Popen([path, "/S"])
                    window.destroy()
                    return
                except OSError:
                    pass
            if u.winfo_exists():
                status.config(text=t("download_failed"))
                update.config(state="normal")

        def start():
            update.config(state="disabled")
            status.config(text=t("downloading"))
            in_background(lambda: download_installer(release), done)

        update = tk.Button(buttons, text=t("update"), command=start, padx=12)
        update.pack(side="right")
        tk.Button(buttons, text=t("cancel"), command=u.destroy, padx=12).pack(side="right", padx=8)
        tk.Button(buttons, text=t("never"), command=never, relief="flat", bd=0).pack(side="left")
        u.update_idletasks()
        # to the left of where the other windows open (340 px leaves them free)
        x = max(0, window.winfo_x() + window.winfo_width() - 340 - u.winfo_reqwidth())
        y = max(0, window.winfo_y() - u.winfo_reqheight() - 45)
        u.geometry(f"+{x}+{y}")

    def check_at_start():
        def done(release, error):  # silent if offline
            if release and release["version"] != cfg.get("skipped_version"):
                show_update(release)

        in_background(latest_release, done)

    def change_language(code):
        global current_language
        current_language = cfg["language"] = code
        save_config(cfg)
        build_menu()
        for key, reopen in (("options", open_settings), ("preferences", open_preferences)):
            if state.get(key) and state[key].winfo_exists():
                state[key].destroy()
                reopen()

    def position():
        bar, tray = taskbar_rects()
        # +3: gap to the ^ arrow (higher = closer); right edge is fixed, block grows leftwards
        edge = tray.left
        widgets = state["widgets"]
        if widgets and tray.left - 40 <= widgets[1] <= tray.left + 5:  # the button next to the tray
            edge = min(edge, widgets[0])
        x = edge - state["width"] + 3
        y = bar.top + (bar.bottom - bar.top - 32) // 2
        window.geometry(f"{state['width']}x32+{x}+{y}")
        hit_window.geometry(f"{state['width'] - 4}x32+{x}+{y}")

    def keep_on_top():
        own = ctypes.windll.user32.GetAncestor(window.winfo_id(), 2)
        if (is_fullscreen(own) or fullscreen_app_running()) and not state["settings_open"]():
            state["hidden"] = True
            window.withdraw()
            hit_window.withdraw()
            hide_tooltip()
        else:
            state["hidden"] = False
            window.deiconify()
            position()
            window.lift()
            hit_window.deiconify()
            hit_window.lift()
            if state["tooltip"]:
                state["tooltip"].lift()
        window.after(500, keep_on_top)

    def raise_block():
        """The taskbar rises over the block when it gets the focus (a click on the clock or the
        network icon, a right click). Put it back on top at once, without taking the focus."""
        if not state["hidden"]:
            for w in (window, hit_window):
                handle = ctypes.windll.user32.GetAncestor(w.winfo_id(), 2)
                # -1 = always on top; 0x13 = do not move, do not resize, do not activate
                ctypes.windll.user32.SetWindowPos(ctypes.c_void_p(handle), ctypes.c_void_p(-1),
                                                  0, 0, 0, 0, 0x13)
        window.after(100, raise_block)

    state["settings_open"] = lambda: any(bool(state.get(k) and state[k].winfo_exists())
                                         for k in ("options", "update"))
    menu = tk.Menu(window, tearoff=0)

    def build_menu():
        menu.delete(0, "end")
        menu.add_command(label=t("customize"), command=open_settings)
        menu.add_command(label=t("settings"), command=open_preferences)
        menu.add_command(label=t("exit"), command=window.destroy)

    build_menu()

    def open_menu(e):
        on_leave(e)
        menu.tk_popup(e.x_root, e.y_root - 60)

    hit_window.bind("<Motion>", on_motion)
    hit_window.bind("<Leave>", on_leave)
    hit_window.bind("<Button-3>", open_menu)
    threading.Thread(target=read_loop, daemon=True).start()
    threading.Thread(target=read_extras_loop, daemon=True).start()
    if windows:
        threading.Thread(target=read_widgets_loop, daemon=True).start()
    refresh()
    window.after(3000, check_at_start)
    # later, so an installer that has just updated the app has already exited
    window.after(30000, lambda: threading.Thread(target=delete_downloads, daemon=True).start())
    if windows:
        keep_on_top()
        raise_block()
    else:
        window.geometry("+100+200")
        hit_window.geometry("200x32+100+200")
        window.after(1000, hit_window.lift)
    window.mainloop()


if __name__ == "__main__":
    main()
