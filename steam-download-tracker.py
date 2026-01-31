import os
import re
import sys
import time
import string
from dataclasses import dataclass
from typing import List, Optional, Tuple

def search_steam() -> str:
    if sys.platform == 'win32':
        try:
            import winreg
            for root, key, val in [
                (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
            ]:
                try:
                    with winreg.OpenKey(root, key) as k:
                        path, _ = winreg.QueryValueEx(k, val)
                        if path and os.path.isdir(path): return path
                except OSError: continue
        except Exception: pass
    for disk in [f"{d}:\\" for d in string.ascii_uppercase if os.path.exists(f"{d}:\\")]:
        for root, dirs, files in os.walk(disk):
            if "Steam.exe" in files:
                return root
    raise FileNotFoundError("Steam не найден на компьютере")


RATE_RE = re.compile(r"Current download rate:\s*([0-9]*\.?[0-9]+)\s*Mbps", re.I)
APP_RE = re.compile(r"AppID\s+(\d+)\s+(state|update) changed\s*:\s*(.*)$", re.I)

def read_tail(path: str, max_bytes: int = 512_000) -> str:
    with open(path, "rb") as f:
        f.seek(max(0, f.seek(0, 2)-max_bytes))
        return f.read().decode('utf-8', errors='replace')

def mbps_to_mib(mbps: float) -> float:
    return (mbps*1_000_000/8)/(1024*1024)

def get_active_appids(steam_root: str) -> List[str]:
    d = os.path.join(steam_root, "steamapps", "downloading")
    return sorted([n for n in os.listdir(d) if n.isdigit() and os.path.isdir(os.path.join(d,n))]) if os.path.isdir(d) else []

def parse_status(tail: str) -> dict:
    s = {}
    for line in reversed(tail.splitlines()):
        m = APP_RE.search(line)
        if m and m.group(1) not in s: s[m.group(1)] = m.group(3).strip()
    return s

def normalize(st: Optional[str], mbps: Optional[float]) -> str:
    s = (st or "").lower()
    if any(x in s for x in ["suspend", "paused", "stopping"]):
        return "PAUSED"
    if mbps and mbps > 0 and "update running" in s:
        return "DOWNLOADING"
    if any(x in s for x in ["queued", "required", "started"]):
        return "QUEUED"
    return "IDLE"

def appid_to_name(steam_root: str, appid: str) -> str:
    acf = os.path.join(steam_root, "steamapps", f"appmanifest_{appid}.acf")
    if not os.path.isfile(acf): return f"App {appid}"
    try:
        with open(acf, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if line.startswith('"name"'):
                    parts = re.findall(r'"([^\"]*)"', line)
                    if len(parts) >= 2: return parts[1]
    except Exception:
        return f"App {appid}"
    return f"App {appid}"

@dataclass
class Snapshot:
    mbps: Optional[float]
    mib_s: Optional[float]
    apps: List[Tuple[str,str,str]]

def get_snapshot(steam_root: str) -> Snapshot:
    log = os.path.join(steam_root, "logs", "content_log.txt")
    tail = read_tail(log) if os.path.isfile(log) else ""
    mbps = next((float(RATE_RE.search(l).group(1)) for l in reversed(tail.splitlines()) if RATE_RE.search(l)), None)
    mib = mbps_to_mib(mbps) if mbps else None
    status_map = parse_status(tail)
    apps = [(appid_to_name(steam_root, a), a, normalize(status_map.get(a), mbps)) for a in get_active_appids(steam_root)]
    return Snapshot(mbps, mib, apps)


def main():
    steam_root = os.environ.get("STEAM_PATH") or search_steam()
    print(f"Steam найден: {steam_root}\nМониторинг загрузки 5 минут с интервалом в 1 минуту\n")
    for i in range(1,6):
        snap = get_snapshot(steam_root)
        spd = f"{snap.mbps:.2f} Mbps ({snap.mib_s:.2f} MiB/s)" if snap.mbps else "нет данных"
        if not snap.apps: print(f"[{i}/5] Нет активных загрузок")
        else:
            print(f"[{i}/5] Загрузки: {len(snap.apps)}")
            for name, appid, st in snap.apps:
                s = spd if st=="DOWNLOADING" else "—"
                print(f"{name:40} | {st:16} | {s}")
        if i!=5: time.sleep(60)

if __name__=="__main__": main()