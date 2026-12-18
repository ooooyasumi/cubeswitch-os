#!/usr/bin/env python3
"""
CubeSwitch OS — a Nintendo Switch-inspired SDL2 desktop frontend for MustardOS (muOS).

Designed for 720x720 handhelds running muOS 2606.0+.
"""
import bisect
import ctypes
from settings_panel import SettingsPanel
import json
import math
import os
import sys
import threading
import time

# ============================================================
# 1. Native SDL2 / SDL2_image / SDL2_ttf / SDL2_mixer ctypes
# ============================================================

def _load_lib(names):
    for n in names:
        try:
            return ctypes.CDLL(n)
        except OSError:
            continue
    raise RuntimeError(f"Could not load library from {names}")


SDL = _load_lib(["libSDL2-2.0.so.0", "libSDL2.so", "libSDL2.dylib"])
IMG = _load_lib(["libSDL2_image-2.0.so.0", "libSDL2_image.so", "libSDL2_image.dylib"])
TTF = _load_lib(["libSDL2_ttf-2.0.so.0", "libSDL2_ttf.so", "libSDL2_ttf.dylib"])
try:
    MIX = _load_lib(["libSDL2_mixer-2.0.so.0", "libSDL2_mixer.so", "libSDL2_mixer.dylib"])
except RuntimeError:
    MIX = None

c_int = ctypes.c_int
c_uint8 = ctypes.c_uint8
c_uint16 = ctypes.c_uint16
c_uint32 = ctypes.c_uint32
c_int16 = ctypes.c_int16
c_int32 = ctypes.c_int32
c_char_p = ctypes.c_char_p
c_void_p = ctypes.c_void_p


class SDL_Rect(ctypes.Structure):
    _fields_ = [("x", c_int), ("y", c_int), ("w", c_int), ("h", c_int)]


class SDL_Color(ctypes.Structure):
    _fields_ = [("r", c_uint8), ("g", c_uint8), ("b", c_uint8), ("a", c_uint8)]


class SDL_Keysym(ctypes.Structure):
    _fields_ = [("scancode", c_int), ("sym", c_int32), ("mod", c_uint16), ("unused", c_uint32)]


class SDL_KeyboardEvent(ctypes.Structure):
    _fields_ = [
        ("type", c_uint32), ("timestamp", c_uint32), ("windowID", c_uint32),
        ("state", c_uint8), ("repeat", c_uint8), ("padding2", c_uint8), ("padding3", c_uint8),
        ("keysym", SDL_Keysym),
    ]


class SDL_ControllerButtonEvent(ctypes.Structure):
    _fields_ = [
        ("type", c_uint32), ("timestamp", c_uint32), ("which", c_int32),
        ("button", c_uint8), ("state", c_uint8), ("padding1", c_uint8), ("padding2", c_uint8),
    ]


class SDL_ControllerAxisEvent(ctypes.Structure):
    _fields_ = [
        ("type", c_uint32), ("timestamp", c_uint32), ("which", c_int32),
        ("axis", c_uint8), ("padding1", c_uint8), ("padding2", c_uint8), ("padding3", c_uint8),
        ("value", c_int16), ("padding4", c_uint16),
    ]


class SDL_JoyHatEvent(ctypes.Structure):
    _fields_ = [
        ("type", c_uint32), ("timestamp", c_uint32), ("which", c_int32),
        ("hat", c_uint8), ("value", c_uint8), ("padding1", c_uint8), ("padding2", c_uint8),
    ]


class SDL_JoyButtonEvent(ctypes.Structure):
    _fields_ = [
        ("type", c_uint32), ("timestamp", c_uint32), ("which", c_int32),
        ("button", c_uint8), ("state", c_uint8), ("padding1", c_uint8), ("padding2", c_uint8),
    ]


class SDL_JoyAxisEvent(ctypes.Structure):
    _fields_ = [
        ("type", c_uint32), ("timestamp", c_uint32), ("which", c_int32),
        ("axis", c_uint8), ("padding1", c_uint8), ("padding2", c_uint8), ("padding3", c_uint8),
        ("value", c_int16), ("padding4", c_uint16),
    ]


class SDL_Event(ctypes.Union):
    _fields_ = [
        ("type", c_uint32),
        ("key", SDL_KeyboardEvent),
        ("cbutton", SDL_ControllerButtonEvent),
        ("caxis", SDL_ControllerAxisEvent),
        ("jhat", SDL_JoyHatEvent),
        ("jbutton", SDL_JoyButtonEvent),
        ("jaxis", SDL_JoyAxisEvent),
        ("padding", c_uint8 * 56),
    ]


# Signatures
SDL.SDL_Init.argtypes = [c_uint32]
SDL.SDL_Init.restype = c_int
SDL.SDL_Quit.argtypes = []
SDL.SDL_SetHint.argtypes = [c_char_p, c_char_p]
SDL.SDL_SetHint.restype = c_int
SDL.SDL_CreateWindow.argtypes = [c_char_p, c_int, c_int, c_int, c_int, c_uint32]
SDL.SDL_CreateWindow.restype = c_void_p
SDL.SDL_DestroyWindow.argtypes = [c_void_p]
SDL.SDL_CreateRenderer.argtypes = [c_void_p, c_int, c_uint32]
SDL.SDL_CreateRenderer.restype = c_void_p
SDL.SDL_DestroyRenderer.argtypes = [c_void_p]
SDL.SDL_SetRenderDrawBlendMode.argtypes = [c_void_p, c_int]
SDL.SDL_SetRenderDrawColor.argtypes = [c_void_p, c_uint8, c_uint8, c_uint8, c_uint8]
SDL.SDL_RenderClear.argtypes = [c_void_p]
SDL.SDL_RenderPresent.argtypes = [c_void_p]
SDL.SDL_RenderFillRect.argtypes = [c_void_p, ctypes.POINTER(SDL_Rect)]
SDL.SDL_RenderDrawRect.argtypes = [c_void_p, ctypes.POINTER(SDL_Rect)]
SDL.SDL_RenderDrawLine.argtypes = [c_void_p, c_int, c_int, c_int, c_int]
SDL.SDL_RenderCopy.argtypes = [c_void_p, c_void_p, ctypes.POINTER(SDL_Rect), ctypes.POINTER(SDL_Rect)]
SDL.SDL_RenderSetClipRect.argtypes = [c_void_p, ctypes.POINTER(SDL_Rect)]
SDL.SDL_CreateTextureFromSurface.argtypes = [c_void_p, c_void_p]
SDL.SDL_CreateTextureFromSurface.restype = c_void_p
SDL.SDL_SetTextureBlendMode.argtypes = [c_void_p, c_int]
SDL.SDL_SetTextureAlphaMod.argtypes = [c_void_p, c_uint8]
SDL.SDL_SetTextureColorMod.argtypes = [c_void_p, c_uint8, c_uint8, c_uint8]
SDL.SDL_QueryTexture.argtypes = [c_void_p, c_void_p, c_void_p, ctypes.POINTER(c_int), ctypes.POINTER(c_int)]
SDL.SDL_DestroyTexture.argtypes = [c_void_p]
SDL.SDL_FreeSurface.argtypes = [c_void_p]
SDL.SDL_PollEvent.argtypes = [ctypes.POINTER(SDL_Event)]
SDL.SDL_PollEvent.restype = c_int
SDL.SDL_GetTicks.argtypes = []
SDL.SDL_GetTicks.restype = c_uint32
SDL.SDL_Delay.argtypes = [c_uint32]
SDL.SDL_InitSubSystem.argtypes = [c_uint32]
SDL.SDL_InitSubSystem.restype = c_int
SDL.SDL_ShowCursor.argtypes = [c_int]
SDL.SDL_NumJoysticks.argtypes = []
SDL.SDL_NumJoysticks.restype = c_int
SDL.SDL_IsGameController.argtypes = [c_int]
SDL.SDL_IsGameController.restype = c_int
SDL.SDL_GameControllerOpen.argtypes = [c_int]
SDL.SDL_GameControllerOpen.restype = c_void_p
SDL.SDL_JoystickOpen.argtypes = [c_int]
SDL.SDL_JoystickOpen.restype = c_void_p
SDL.SDL_GameControllerAddMappingsFromRW.argtypes = [c_void_p, c_int]
SDL.SDL_GameControllerAddMappingsFromRW.restype = c_int
SDL.SDL_RWFromFile.argtypes = [c_char_p, c_char_p]
SDL.SDL_RWFromFile.restype = c_void_p

IMG.IMG_Init.argtypes = [c_int]
IMG.IMG_Init.restype = c_int
IMG.IMG_Quit.argtypes = []
IMG.IMG_Load.argtypes = [c_char_p]
IMG.IMG_Load.restype = c_void_p

TTF.TTF_Init.argtypes = []
TTF.TTF_Init.restype = c_int
TTF.TTF_Quit.argtypes = []
TTF.TTF_OpenFont.argtypes = [c_char_p, c_int]
TTF.TTF_OpenFont.restype = c_void_p
TTF.TTF_CloseFont.argtypes = [c_void_p]
TTF.TTF_RenderUTF8_Blended.argtypes = [c_void_p, c_char_p, SDL_Color]
TTF.TTF_RenderUTF8_Blended.restype = c_void_p
TTF.TTF_SizeUTF8.argtypes = [c_void_p, c_char_p, ctypes.POINTER(c_int), ctypes.POINTER(c_int)]
TTF.TTF_SizeUTF8.restype = c_int

if MIX:
    MIX.Mix_OpenAudio.argtypes = [c_int, c_uint16, c_int, c_int]
    MIX.Mix_OpenAudio.restype = c_int
    MIX.Mix_CloseAudio.argtypes = []
    MIX.Mix_LoadWAV_RW.argtypes = [c_void_p, c_int]
    MIX.Mix_LoadWAV_RW.restype = c_void_p
    MIX.Mix_PlayChannelTimed.argtypes = [c_int, c_void_p, c_int, c_int]
    MIX.Mix_PlayChannelTimed.restype = c_int
    MIX.Mix_VolumeChunk.argtypes = [c_void_p, c_int]
    MIX.Mix_FreeChunk.argtypes = [c_void_p]

# SDL Constants
SDL_INIT_VIDEO = 0x00000020
SDL_INIT_AUDIO = 0x00000010
SDL_INIT_JOYSTICK = 0x00000200
SDL_INIT_GAMECONTROLLER = 0x00002000
SDL_WINDOWPOS_CENTERED = 0x2FFF0000
SDL_RENDERER_ACCELERATED = 0x00000002
SDL_RENDERER_PRESENTVSYNC = 0x00000004
SDL_BLENDMODE_BLEND = 1
IMG_INIT_JPG = 1
IMG_INIT_PNG = 2
AUDIO_S16LSB = 0x8010

SDL_QUIT = 0x100
SDL_KEYDOWN = 0x300
SDL_KEYUP = 0x301
SDL_JOYAXISMOTION = 0x600
SDL_JOYHATMOTION = 0x602
SDL_JOYBUTTONDOWN = 0x603
SDL_JOYBUTTONUP = 0x604
SDL_CONTROLLERAXISMOTION = 0x650
SDL_CONTROLLERBUTTONDOWN = 0x651
SDL_CONTROLLERBUTTONUP = 0x652

# ============================================================
# 2. Nintendo Switch Basic Black Design Tokens (720x720)
# ============================================================

WIN_W, WIN_H = 720, 720

COL_BG = (48, 48, 48)
COL_SURFACE = (60, 60, 60)
COL_SURFACE_HI = (71, 71, 71)
COL_PANEL = (40, 40, 40)
COL_DIVIDER = (110, 110, 110)
COL_TEXT = (244, 244, 244)
COL_SUBTEXT = (190, 190, 190)
COL_CYAN = (54, 218, 238)
COL_GOLD = (255, 208, 76)

HEADER_CY = 56
FOOTER_Y = 646
FOOTER_CY = 683
APP_COLS = 3
APP_ROWS = 3

HOME_MAX_GAMES = 10
HOME_ROW_H = 256
HOME_ROW_Y = 193
HOME_GAP = 18
HOME_MIN_W = 156
HOME_MAX_W = 356

LIB_MARGIN_X = 30
LIB_TOP_Y = 102
LIB_BOT_Y = FOOTER_Y - 46

# Four zoom levels: list + preview, dense icon grid, three-column grid, horizontal cover strip.
LIST_ZOOM = 0
LIB_ZOOM_LEVELS = [
    {"list": True, "row_h": 40, "gap_x": 0, "gap_y": 0},
    {"row_h": 82,  "min_w": 54,  "max_w": 126, "gap_x": 10, "gap_y": 14},
    {"row_h": 148, "columns": 3, "gap_x": 18, "gap_y": 22},
    {"carousel": True},
]
LIB_ZOOM_VERSION = 3
CAROUSEL_ZOOM = len(LIB_ZOOM_LEVELS) - 1
CAROUSEL_GAP = 20
CAROUSEL_MAX_W = 480
CAROUSEL_MAX_H = 360
CAROUSEL_CY = 365


def fit_cover(game, max_w, max_h):
    aspect = game.get('aspect') or 1.0
    if not game.get('cover') or aspect <= 0:
        aspect = 1.0
    h = min(max_h, max_w / aspect)
    return max(1, round(h * aspect)), max(1, round(h))


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("CUBESWITCH_DATA", "/mnt/mmc/MUOS/cubeswitch")
ROMS_ROOT = os.environ.get("CUBESWITCH_ROMS", "/mnt/mmc/ROMS")
SAVE_ROOT = os.environ.get("CUBESWITCH_SAVES", "/mnt/mmc/MUOS/save/file")
CMD_OUT = os.environ.get("CUBESWITCH_CMD", "/tmp/cubeswitch_cmd")

# Runtime-only memory: /run is tmpfs, so reboot/shutdown clears these selections.
FILTER_MEMORY_PATH = os.environ.get("CUBESWITCH_SESSION", "/run/muos/cubeswitch_filter_memory.json")
FILTER_MODES = ("all", "fav", "recent", "save")
SORT_MODES = ("default", "name", "sys")

FONT_CANDIDATES = [
    "/opt/muos/share/font/internal/Chinese (Simplified)/Noto Sans SC.ttf",
    "/opt/muos/share/emulator/scummvm/Extra/fonts/fonts-cjk/NotoSansSC-Regular.otf",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
]


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def lerp(a, b, t):
    return a + (b - a) * t


# muOS "Save State Launch" (visual/launch_swap) values and native launch_flag table.
# Values mirror muxshare.c: 0=Press A, 1=Hold A, 2=Load State (always), 3=Start Fresh (always).
MANUAL_RA_LOAD = "/tmp/ra_no_load"


def read_launch_swap():
    try:
        with open("/opt/muos/config/visual/launch_swap", "r", encoding="utf-8") as f:
            raw = f.readline(16).strip()
        mode = int(raw)
    except (OSError, ValueError):
        return 0
    return mode if 0 <= mode <= 3 else 0


def launch_flag(mode, held):
    """Return 1 when the launch should skip loading the save state."""
    if mode < 0 or mode > 3:
        mode = 0
    # Rows are in native launch[mode][held ? 0 : 1] order.
    return (
        (1, 0),  # 0 Press A: short press loads, hold skips auto-load
        (0, 1),  # 1 Hold A: short press skips auto-load, hold loads
        (0, 0),  # 2 Load State: always loads
        (1, 1),  # 3 Start Fresh: always skips auto-load
    )[mode][0 if held else 1]


def write_ra_no_load(skip_load):
    """Create/remove /tmp/ra_no_load so Pickles passes --fresh and RetroArch skips auto-load."""
    try:
        if skip_load:
            with open(MANUAL_RA_LOAD, "w", encoding="utf-8") as f:
                f.write("1")
        else:
            if os.path.exists(MANUAL_RA_LOAD):
                os.remove(MANUAL_RA_LOAD)
    except OSError:
        pass


def read_battery():
    for p in ("/sys/class/power_supply/axp2202-battery/capacity",
              "/sys/class/power_supply/battery/capacity",
              "/sys/class/power_supply/BAT0/capacity"):
        if os.path.exists(p):
            try:
                cap = int(open(p).read().strip())
                st_p = os.path.join(os.path.dirname(p), "status")
                chg = False
                if os.path.exists(st_p):
                    st_val = open(st_p).read().strip().lower()
                    # Exact match! "discharging" contains "charging", so NEVER use `in`!
                    chg = (st_val == "charging")
                return clamp(cap, 0, 100), chg
            except Exception:
                pass
    return 100, False


def is_wifi_connected():
    for p in ("/run/muos/network/state", "/sys/class/net/wlan0/operstate"):
        if os.path.exists(p):
            try:
                v = open(p).read().strip().lower()
                if v in ("up", "connected", "1"):
                    return True
            except Exception:
                pass
    return False


def get_local_ip():
    try:
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.2)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "未连接"


def get_storage_info(path="/mnt/mmc"):
    try:
        import shutil
        u = shutil.disk_usage(path if os.path.exists(path) else "/")
        used_gb = u.used / (1024 ** 3)
        total_gb = u.total / (1024 ** 3)
        free_gb = u.free / (1024 ** 3)
        pct = int(round(u.used * 100.0 / max(1, u.total)))
        return used_gb, total_gb, free_gb, pct
    except Exception:
        return 0.0, 0.0, 0.0, 0


def read_brightness_pct():
    for p in ("/opt/muos/config/settings/general/brightness",):
        if os.path.exists(p):
            try:
                val = int(open(p).read().strip())
                return clamp(int(round(val * 100.0 / 255.0)), 5, 100)
            except Exception:
                pass
    return 50


def set_brightness_pct(pct):
    pct = clamp(int(pct), 5, 100)
    raw = clamp(int(round(pct * 255.0 / 100.0)), 12, 255)
    try:
        import subprocess
        subprocess.Popen(["/opt/muos/script/device/bright.sh", str(raw)],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def read_volume_state():
    p = "/run/muos/cubeswitch_vol"
    if os.path.exists(p):
        try:
            parts = open(p).read().strip().split()
            v = clamp(int(parts[0]), 0, 100)
            m = (len(parts) > 1 and parts[1] == "1")
            return v, m
        except Exception:
            pass
    try:
        import subprocess
        out = subprocess.check_output(["/opt/muos/script/device/audio.sh", "I"], timeout=1.0).decode().strip()
        v = clamp(int(out.replace("%", "").strip()), 0, 100)
        return v, (v == 0)
    except Exception:
        return 70, False


def set_volume_pct(pct):
    pct = clamp(int(pct), 0, 100)
    try:
        import subprocess
        subprocess.Popen(["/opt/muos/script/device/audio.sh", str(pct)],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def read_rgb_enabled():
    p = "/opt/muos/config/settings/general/rgb"
    if os.path.exists(p):
        try:
            return open(p).read().strip() == "1"
        except Exception:
            pass
    return True


def set_rgb_enabled(enabled):
    val = "1" if enabled else "0"
    try:
        open("/opt/muos/config/settings/general/rgb", "w").write(val)
        if os.path.exists("/opt/muos/script/device/rgb.sh"):
            import subprocess
            subprocess.Popen(["/opt/muos/script/device/rgb.sh"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def discover_apps():
    apps = []
    seen = set()
    app_meta = {
        'PortMaster': ('PortMaster', '安装和管理移植游戏', 'app_ports.png'),
        'RetroArch': ('RetroArch', '模拟器核心与高级设置', 'app_retro.png'),
        'PPSSPP': ('PPSSPP', 'PSP 模拟器', 'app_psp.png'),
        'ScummVM': ('ScummVM', '经典冒险游戏引擎', 'app_pointer.png'),
        'vTree Gold': ('文件管理器', '浏览和管理 TF 卡文件', 'app_folder.png'),
        '2048 Plus': ('2048 Plus', '数字益智游戏', 'app_puzzle.png'),
        'Scrappy': ('Scrappy', '下载游戏封面和预览图', 'app_photo.png'),
    }
    for root in ("/mnt/mmc/MUOS/application", "/opt/muos/share/application"):
        if not os.path.isdir(root):
            continue
        for name in sorted(os.listdir(root)):
            if name.startswith(".") or name in seen or name == "CubeSwitch":
                continue
            d = os.path.join(root, name)
            if not os.path.isdir(d):
                continue
            launcher = os.path.join(d, "mux_launch.sh")
            if os.path.exists(launcher):
                label, desc, icon = app_meta.get(name, (name, "第三方应用程序", "ui_apps.png"))
                apps.append({"id": name, "label": label, "desc": desc, "dir": d, "icon": icon})
                seen.add(name)
    apps.append({"id": "terminal", "label": "终端", "desc": "打开 Linux 命令行", "dir": "__TERMINAL__", "icon": "app_terminal.png"})
    return apps


# ============================================================
# 3. Renderer Helpers & LRU Texture Caches
# ============================================================

class TexCache:
    def __init__(self, renderer, max_items=56, async_decode=False):
        self.ren = renderer
        self.max_items = max_items
        self.cache = {}
        self.async_decode = async_decode
        self._lock = threading.Lock()
        self._cv = threading.Condition(self._lock)
        self._wanted = {}
        self._urgent_seq = 0
        self._pf_seq = 0
        self._in_flight = None
        self._ready = {}
        self._missing = set()
        self._stop = False
        self._worker = None
        if async_decode:
            self._worker = threading.Thread(target=self._worker_loop, daemon=True)
            self._worker.start()

    def _upload_surface(self, path, surf):
        if not surf:
            return None
        tex = SDL.SDL_CreateTextureFromSurface(self.ren, surf)
        SDL.SDL_FreeSurface(surf)
        if not tex:
            return None
        SDL.SDL_SetTextureBlendMode(tex, SDL_BLENDMODE_BLEND)
        w, h = c_int(0), c_int(0)
        SDL.SDL_QueryTexture(tex, None, None, ctypes.byref(w), ctypes.byref(h))
        item = (tex, w.value, h.value)
        if path in self.cache:
            old = self.cache.pop(path)
            SDL.SDL_DestroyTexture(old[0])
        self.cache[path] = item
        while len(self.cache) > self.max_items:
            old = self.cache.pop(next(iter(self.cache)))
            SDL.SDL_DestroyTexture(old[0])
        return item

    def _worker_loop(self):
        while True:
            with self._cv:
                while not self._stop and not self._wanted:
                    self._cv.wait(timeout=0.5)
                if self._stop:
                    return
                # Decode by cursor-centred priority: urgent (3,x) > ring order (2,-rank) > legacy (1,x)
                path = max(self._wanted, key=self._wanted.__getitem__)
                self._wanted.pop(path, None)
                if path in self._missing or path in self._ready:
                    continue
                self._in_flight = path
            surf = None
            try:
                if os.path.exists(path):
                    surf = IMG.IMG_Load(path.encode("utf-8"))
            except Exception:
                surf = None
            with self._lock:
                self._in_flight = None
                if self._stop:
                    if surf:
                        SDL.SDL_FreeSurface(surf)
                    return
                if not surf:
                    if len(self._missing) > 4096:
                        self._missing.clear()
                    self._missing.add(path)
                else:
                    if path in self._ready:
                        SDL.SDL_FreeSurface(self._ready.pop(path))
                    self._ready[path] = surf
                    while len(self._ready) > 48:
                        _, old_surf = self._ready.pop(next(iter(self._ready)))
                        if old_surf:
                            SDL.SDL_FreeSurface(old_surf)

    def request(self, path, urgent=True):
        if not path or not self.async_decode or path in self.cache:
            return
        with self._lock:
            if path in self._missing or path == self._in_flight:
                return
            if path in self._ready:
                if urgent:
                    surf = self._ready.pop(path)
                    self._ready[path] = surf
                return
            if urgent:
                cur = self._wanted.get(path)
                if cur is not None and cur[0] >= 3:
                    return
                self._urgent_seq += 1
                pr = (3, self._urgent_seq)
            else:
                if path in self._wanted:
                    return
                self._pf_seq += 1
                pr = (1, -self._pf_seq)
            self._wanted[path] = pr
            if len(self._wanted) > 128:
                drop_n = len(self._wanted) - 96
                for k in sorted(self._wanted, key=self._wanted.__getitem__)[:drop_n]:
                    self._wanted.pop(k, None)
            self._cv.notify()

    def prioritize(self, paths):
        """Replace the pending queue with paths ordered from the cursor outward.

        Earlier entries are decoded first. Pending items that are no longer part
        of the cursor's neighbourhood are dropped so fast scrolling never wastes
        decode work on stale covers.
        """
        if not self.async_decode or not paths:
            return
        with self._lock:
            seen = set()
            desired = []
            for path in paths:
                if (
                    not path
                    or path in seen
                    or path in self.cache
                    or path in self._missing
                    or path in self._ready
                    or path == self._in_flight
                ):
                    continue
                seen.add(path)
                desired.append(path)
            changed = False
            for k in list(self._wanted.keys()):
                if k not in seen:
                    self._wanted.pop(k, None)
                    changed = True
            for rank, path in enumerate(desired):
                cur = self._wanted.get(path)
                if cur is not None and cur[0] >= 3:
                    continue
                pr = (2, -rank)
                if cur != pr:
                    self._wanted[path] = pr
                    changed = True
            if changed and self._wanted:
                self._cv.notify()

    def has_ready(self):
        if not self.async_decode:
            return False
        with self._lock:
            return bool(self._ready)

    def flush_uploads(self, max_uploads=6, budget_ms=5.0):
        if not self.async_decode:
            return 0
        uploaded = 0
        deadline = time.monotonic() + budget_ms / 1000.0
        while uploaded < max_uploads:
            with self._lock:
                if not self._ready:
                    break
                path, surf = self._ready.popitem()
            self._upload_surface(path, surf)
            uploaded += 1
            if uploaded >= 2 and time.monotonic() >= deadline:
                break
        return uploaded

    def get(self, path, sync=True, urgent=True):
        if not path:
            return None
        if path in self.cache:
            item = self.cache.pop(path)
            self.cache[path] = item
            return item
        if self.async_decode:
            with self._lock:
                if path in self._missing:
                    return None
                surf = self._ready.pop(path, None)
            if surf:
                return self._upload_surface(path, surf)
            if not sync:
                self.request(path, urgent=urgent)
                return None
        if not os.path.exists(path):
            if self.async_decode:
                with self._lock:
                    self._missing.add(path)
            return None
        surf = IMG.IMG_Load(path.encode("utf-8"))
        if not surf:
            if self.async_decode:
                with self._lock:
                    self._missing.add(path)
            return None
        return self._upload_surface(path, surf)

    def clear(self):
        if self.async_decode:
            with self._cv:
                self._stop = True
                self._wanted.clear()
                self._cv.notify_all()
            if self._worker:
                self._worker.join(timeout=0.8)
            with self._lock:
                for surf in self._ready.values():
                    if surf:
                        SDL.SDL_FreeSurface(surf)
                self._ready.clear()
                self._missing.clear()
        for _, (tex, _, _) in self.cache.items():
            SDL.SDL_DestroyTexture(tex)
        self.cache.clear()


class TextCache:
    def __init__(self, renderer, font_path, max_items=512):
        self.ren = renderer
        self.font_path = font_path.encode("utf-8")
        self.fonts = {}
        self.cache = {}
        self.fit_cache = {}
        self.max_items = max_items

    def _font(self, size):
        if size not in self.fonts:
            self.fonts[size] = TTF.TTF_OpenFont(self.font_path, size)
        return self.fonts[size]

    def _measure(self, text, size):
        if not text:
            return 0
        f = self._font(size)
        if not f:
            return 0
        w, h = c_int(0), c_int(0)
        if TTF.TTF_SizeUTF8(f, text.encode("utf-8"), ctypes.byref(w), ctypes.byref(h)) != 0:
            return 0
        return w.value

    def get(self, text, size, color):
        if not text:
            return None
        key = (text, size, color)
        if key in self.cache:
            item = self.cache.pop(key)
            self.cache[key] = item
            return item
        f = self._font(size)
        if not f:
            return None
        col = SDL_Color(color[0], color[1], color[2], color[3] if len(color) > 3 else 255)
        surf = TTF.TTF_RenderUTF8_Blended(f, text.encode("utf-8"), col)
        if not surf:
            return None
        tex = SDL.SDL_CreateTextureFromSurface(self.ren, surf)
        SDL.SDL_FreeSurface(surf)
        if not tex:
            return None
        SDL.SDL_SetTextureBlendMode(tex, SDL_BLENDMODE_BLEND)
        w, h = c_int(0), c_int(0)
        SDL.SDL_QueryTexture(tex, None, None, ctypes.byref(w), ctypes.byref(h))
        item = (tex, w.value, h.value)
        self.cache[key] = item
        while len(self.cache) > self.max_items:
            old = self.cache.pop(next(iter(self.cache)))
            SDL.SDL_DestroyTexture(old[0])
        return item

    def fit(self, text, size, color, max_w):
        if not text:
            return "", 0
        fkey = (text, size, int(max_w))
        if fkey in self.fit_cache:
            res = self.fit_cache.pop(fkey)
            self.fit_cache[fkey] = res
            return res
        full_w = self._measure(text, size)
        if max_w <= 0 or full_w <= max_w:
            res = (text, full_w)
        else:
            lo, hi = 0, len(text)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if self._measure(text[:mid] + '…', size) <= max_w:
                    lo = mid
                else:
                    hi = mid - 1
            shown = text[:lo] + '…'
            sw = self._measure(shown, size)
            res = (shown, sw) if sw <= max_w else ("", 0)
        self.fit_cache[fkey] = res
        while len(self.fit_cache) > 1024:
            self.fit_cache.pop(next(iter(self.fit_cache)))
        return res

    def draw(self, text, x, y, size, color, align="left", valign="top", max_w=0):
        if max_w > 0:
            shown, _ = self.fit(text, size, color, max_w)
            if not shown:
                return 0, 0
            item = self.get(shown, size, color)
        else:
            item = self.get(text, size, color)
        if not item:
            return 0, 0
        tex, w, h = item
        dx = x
        if align == "center":
            dx = x - w // 2
        elif align == "right":
            dx = x - w
        dy = y
        if valign == "center":
            dy = y - h // 2
        elif valign == "bottom":
            dy = y - h
        r = SDL_Rect(int(dx), int(dy), w, h)
        SDL.SDL_RenderCopy(self.ren, tex, None, ctypes.byref(r))
        return w, h

    def clear(self):
        for _, (tex, _, _) in self.cache.items():
            SDL.SDL_DestroyTexture(tex)
        self.cache.clear()
        self.fit_cache.clear()
        for f in self.fonts.values():
            if f:
                TTF.TTF_CloseFont(f)
        self.fonts.clear()


def fill_rect(ren, x, y, w, h, color, alpha=255):
    SDL.SDL_SetRenderDrawColor(ren, color[0], color[1], color[2], alpha)
    r = SDL_Rect(int(x), int(y), int(w), int(h))
    SDL.SDL_RenderFillRect(ren, ctypes.byref(r))


def draw_rect(ren, x, y, w, h, color, alpha=255, thick=1):
    SDL.SDL_SetRenderDrawColor(ren, color[0], color[1], color[2], alpha)
    for i in range(thick):
        r = SDL_Rect(int(x + i), int(y + i), int(w - 2 * i), int(h - 2 * i))
        SDL.SDL_RenderDrawRect(ren, ctypes.byref(r))


def fill_circle(ren, cx, cy, rad, color, alpha=255):
    SDL.SDL_SetRenderDrawColor(ren, color[0], color[1], color[2], alpha)
    cx, cy, rad = int(cx), int(cy), int(rad)
    for dy in range(-rad, rad + 1):
        dx = int(math.sqrt(rad * rad - dy * dy))
        SDL.SDL_RenderDrawLine(ren, cx - dx, cy + dy, cx + dx, cy + dy)


def draw_circle_ring(ren, cx, cy, rad, thick, color, alpha=255):
    SDL.SDL_SetRenderDrawColor(ren, color[0], color[1], color[2], alpha)
    cx, cy = int(cx), int(cy)
    r_out = int(rad)
    r_in = max(0, r_out - int(thick))
    r_out2 = r_out * r_out
    r_in2 = r_in * r_in
    for dy in range(-r_out, r_out + 1):
        dy2 = dy * dy
        xo = int(math.sqrt(max(0, r_out2 - dy2)))
        if dy2 >= r_in2:
            SDL.SDL_RenderDrawLine(ren, cx - xo, cy + dy, cx + xo, cy + dy)
        else:
            xi = int(math.sqrt(max(0, r_in2 - dy2)))
            SDL.SDL_RenderDrawLine(ren, cx - xo, cy + dy, cx - xi, cy + dy)
            SDL.SDL_RenderDrawLine(ren, cx + xi, cy + dy, cx + xo, cy + dy)


_FOCUS_ACCENT = 0


def switch_pulse_color(t):
    """Soft breathing selection accent; the default stays Switch cyan-blue."""
    p = 0.5 + 0.5 * math.sin(t * 2.0 * math.pi * 0.72)
    palette = (((58, 160, 255), (46, 236, 218)),
               ((58, 221, 154), (46, 238, 196)),
               ((75, 150, 255), (86, 205, 255)),
               ((230, 140, 64), (255, 196, 98)),
               ((170, 177, 190), (250, 250, 250)))
    start, end = palette[_FOCUS_ACCENT if 0 <= _FOCUS_ACCENT < len(palette) else 0]
    return tuple(int(lerp(a, b, p)) for a, b in zip(start, end)), p


def draw_9slice(ren, tex, tw, th, x, y, w, h, corner=16):
    """Draw a 9-slice scaled texture for razor-sharp anti-aliased rounded borders at any aspect ratio."""
    x, y, w, h = int(x), int(y), int(w), int(h)
    c = min(corner, w // 2, h // 2)
    sc = corner
    src_xs = [0, sc, tw - sc]
    src_ws = [sc, tw - 2 * sc, sc]
    src_ys = [0, sc, th - sc]
    src_hs = [sc, th - 2 * sc, sc]
    dst_xs = [x, x + c, x + w - c]
    dst_ws = [c, w - 2 * c, c]
    dst_ys = [y, y + c, y + h - c]
    dst_hs = [c, h - 2 * c, c]
    for ry in range(3):
        if dst_hs[ry] <= 0:
            continue
        for rx in range(3):
            if dst_ws[rx] <= 0:
                continue
            sr = SDL_Rect(src_xs[rx], src_ys[ry], src_ws[rx], src_hs[ry])
            dr = SDL_Rect(dst_xs[rx], dst_ys[ry], dst_ws[rx], dst_hs[ry])
            SDL.SDL_RenderCopy(ren, tex, ctypes.byref(sr), ctypes.byref(dr))


def draw_switch_focus_rect(ren, x, y, w, h, t, frame_tex_item=None):
    """Draw 1:1 Switch rounded glowing cyan-blue pulsing focus frame."""
    col, p = switch_pulse_color(t)
    # Clean 3px dark separator gap between cover and Switch focus ring
    draw_rect(ren, x - 3, y - 3, w + 6, h + 6, COL_BG, alpha=255, thick=3)
    if frame_tex_item:
        tex, tw, th = frame_tex_item
        SDL.SDL_SetTextureColorMod(tex, col[0], col[1], col[2])
        SDL.SDL_SetTextureAlphaMod(tex, int(lerp(215, 255, p)))
        pad = 14
        draw_9slice(ren, tex, tw, th, x - pad, y - pad, w + 2 * pad, h + 2 * pad, corner=20)
        SDL.SDL_SetTextureColorMod(tex, 255, 255, 255)
        SDL.SDL_SetTextureAlphaMod(tex, 255)
    else:
        draw_rect(ren, x - 6, y - 6, w + 12, h + 12, col, alpha=255, thick=4)


def draw_switch_focus_circle(ren, cx, cy, rad, t, ring_tex_item=None):
    col, p = switch_pulse_color(t)
    if ring_tex_item:
        tex, _, _ = ring_tex_item
        SDL.SDL_SetTextureColorMod(tex, col[0], col[1], col[2])
        SDL.SDL_SetTextureAlphaMod(tex, int(lerp(215, 255, p)))
        sz = int(rad * 2 + 24)
        r = SDL_Rect(int(cx - sz // 2), int(cy - sz // 2), sz, sz)
        SDL.SDL_RenderCopy(ren, tex, None, ctypes.byref(r))
        SDL.SDL_SetTextureColorMod(tex, 255, 255, 255)
        SDL.SDL_SetTextureAlphaMod(tex, 255)
    else:
        draw_circle_ring(ren, cx, cy, rad + 5, 4, col, alpha=255)


# ============================================================
# 4. Main CubeSwitch OS Application
# ============================================================

class CubeSwitchApp(SettingsPanel):
    def __init__(self):
        self.running = True
        self.exit_cmd = None
        self._needs_draw = True
        self._t0 = time.monotonic()
        self._active_until = 0.0
        self._last_clock = ""
        self._sounds_ready = False
        self._input_ready = False
        self._post_first_done = False
        self.sounds = {}

        # Views: "home", "library", "filter", "power", "settings", "apps"
        self.view = "home"
        self.home_zone = "games"   # "games" or "actions"
        self.home_idx = 0
        self.action_idx = 0
        self.home_cam_x = -48.0
        self.home_scale = 1.0
        self.home_max_games = HOME_MAX_GAMES
        self.sfx_enabled = True

        # Volume HUD overlay state (Top-Left Switch pill)
        self.vol_pct = 70
        self.vol_muted = False
        self.vol_mtime = 0.0
        self.vol_show_until = 0.0

        self.ip_addr = "未连接"
        self.storage_info = (0.0, 0.0, 0.0, 0)
        self._init_panel()
        self.quick_open = False
        self.quick_idx = 0
        self.quick_confirm = None
        self.bright_pct = read_brightness_pct()

        # Native Switch Apps state
        self.apps_list = []
        self.app_idx = 0
        self.app_first_row = 0

        # Library state
        self.filter_sys = "ALL"
        self.filter_mode = "all"   # "all", "fav", "recent", "save"
        self.sort_mode = "default" # "default", "name", "sys"
        self.lib_zoom = 1          # 0=sparse grid, 1=three columns, 2=cover strip
        self.lib_items = []
        self.lib_rows = []
        self.lib_row = 0
        self.lib_col = 0
        self.lib_cam_y = 0.0
        self.slide_from = None
        self.slide_start = 0.0
        self.carousel_layout = []
        self.carousel_xs = []
        self.carousel_cam_x = 0.0
        self._migrate_library_zoom = False

        # Filter drawer state
        self.filter_idx = 0
        self.filter_cam_y = 0.0
        self.filter_entries = []
        self._restore_gid = None
        self._pending_lib_gid = ""
        self._last_lib_gid = ""
        self._filter_key_saved = ""
        self._pending_filter_idx = 0
        self._filter_dirty = False
        self._filter_save_at = 0.0
        self._library_loaded = False

        # Power modal state
        self.power_idx = 0
        self.power_items = [
            ("sleep", "休眠"),
            ("reboot", "重新启动"),
            ("shutdown", "关机"),
            ("fallback", "切回原版 muOS 桌面"),
        ]

        self.actions = [
            ("library", "全部游戏", "ui_all_software.png"),
            ("favorites", "收藏夹", "ui_favorites.png"),
            ("apps", "应用程序", "ui_apps.png"),
            ("config", "系统设置", "ui_settings.png"),
            ("power", "电源", "ui_power.png"),
        ]

        # Status bar cache
        self.last_status_poll = 0.0
        self.bat_pct = 100
        self.bat_chg = False
        self.wifi_on = False

        # Unified directional hold-repeat state + L2/R2 trigger debounce
        self.axis_dir = (0, 0)
        self.l2_down = False
        self.r2_down = False
        self.held_act = None
        self.hold_start_t = 0.0
        self.hold_next_t = 0.0
        self.hold_can_bump = True

        # Launch-A hold tracking (visual/launch_swap): A triggers game launches on
        # press/release/hold depending on the muOS setting, so it is not routed
        # through handle_action("A") directly while a game tile is focused.
        self.launch_a_down = False
        self.launch_a_t = 0.0
        self.launch_a_fired = False
        self.launch_a_game = None

        self._init_sdl()
        self._load_startup()
        self._load_filter_memory()
        self._rebuild_home()
        if self._library_loaded:
            self._rebuild_library(keep_gid=self._restore_gid)
        self._restore_gid = None
        if self._migrate_library_zoom:
            try:
                self._save_state()
            except OSError:
                pass
            self._migrate_library_zoom = False
        self._apply_style()

    def _open_settings(self):
        self._ensure_library_loaded()
        super()._open_settings()

    def _apply_style(self):
        self._sync_ui()
        global _FOCUS_ACCENT
        _FOCUS_ACCENT = int(self.accent) if 0 <= int(self.accent) <= 4 else 0
        if MIX:
            for chunk in getattr(self, 'sounds', {}).values():
                MIX.Mix_VolumeChunk(chunk, clamp(int(self.sfx_volume), 0, 100) * 128 // 100)

    def _read_status(self):
        self.bat_pct, self.bat_chg = read_battery()
        self.wifi_on = is_wifi_connected()
        self.ip_addr = get_local_ip()
        self.storage_info = get_storage_info("/mnt/mmc")
        self.last_status_poll = time.monotonic()

    def _scan_library(self):
        import indexer
        indexer.build_index(roms_root=ROMS_ROOT, save_root=SAVE_ROOT,
                            out_path=self.lib_path, state_path=self.state_path)
        return "已重新扫描游戏与封面"

    def _init_sdl(self):
        SDL.SDL_SetHint(b"SDL_RENDER_SCALE_QUALITY", b"1")
        SDL.SDL_Init(SDL_INIT_VIDEO)
        IMG.IMG_Init(IMG_INIT_PNG | IMG_INIT_JPG)
        TTF.TTF_Init()
        SDL.SDL_ShowCursor(0)
        self.controllers = []
        self.joysticks = []

        self.win = SDL.SDL_CreateWindow(
            b"CubeSwitch OS", SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED, WIN_W, WIN_H, 0
        )
        self.ren = SDL.SDL_CreateRenderer(self.win, -1, SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC)
        if not self.ren:
            self.ren = SDL.SDL_CreateRenderer(self.win, -1, 0)
        SDL.SDL_SetRenderDrawBlendMode(self.ren, SDL_BLENDMODE_BLEND)

        font_path = next((p for p in FONT_CANDIDATES if os.path.exists(p)), FONT_CANDIDATES[0])
        self.tex_covers = TexCache(self.ren, max_items=240, async_decode=True)
        self.tex_icons = TexCache(self.ren, max_items=120)
        self.text = TextCache(self.ren, font_path, max_items=512)

    def _init_input(self):
        if self._input_ready:
            return
        self._input_ready = True
        SDL.SDL_InitSubSystem(SDL_INIT_JOYSTICK | SDL_INIT_GAMECONTROLLER)
        # Load muOS gamecontrollerdb if available
        for db in ("/opt/muos/device/control/gamecontrollerdb.txt",
                   "/usr/lib/gamecontrollerdb.txt"):
            if os.path.exists(db):
                rw = SDL.SDL_RWFromFile(db.encode("utf-8"), b"rb")
                if rw:
                    SDL.SDL_GameControllerAddMappingsFromRW(rw, 1)
        for i in range(SDL.SDL_NumJoysticks()):
            if SDL.SDL_IsGameController(i):
                c = SDL.SDL_GameControllerOpen(i)
                if c:
                    self.controllers.append(c)
            else:
                j = SDL.SDL_JoystickOpen(i)
                if j:
                    self.joysticks.append(j)

    def _load_sounds(self):
        if self._sounds_ready:
            return
        self._sounds_ready = True
        self.sounds = {}
        if not MIX:
            return
        SDL.SDL_InitSubSystem(SDL_INIT_AUDIO)
        if MIX.Mix_OpenAudio(44100, AUDIO_S16LSB, 2, 1024) != 0:
            return
        volume = clamp(int(getattr(self, "sfx_volume", 72)), 0, 100) * 128 // 100
        sdir = os.path.join(BASE_DIR, "assets", "sounds")
        for key in ("nav_game", "nav_action", "bump", "navigate", "confirm", "back",
                    "favorite", "filter_open", "launch", "shutdown", "reboot"):
            p = os.path.join(sdir, f"{key}.wav")
            if os.path.exists(p):
                rw = SDL.SDL_RWFromFile(p.encode("utf-8"), b"rb")
                if rw:
                    chunk = MIX.Mix_LoadWAV_RW(rw, 1)
                    if chunk:
                        MIX.Mix_VolumeChunk(chunk, volume)
                        self.sounds[key] = chunk

    def play_sfx(self, key):
        if not self._sounds_ready and not self.sounds:
            self._load_sounds()
        if key == 'bump' and self.held_act is not None:
            if not self.hold_can_bump:
                return
            self.hold_can_bump = False
        if self.sfx_enabled and MIX and key in self.sounds:
            MIX.Mix_PlayChannelTimed(-1, self.sounds[key], 0, -1)

    def _icon_path(self, fn):
        return os.path.join(BASE_DIR, "assets", "icons", fn)

    def _card_placeholder(self, sys_id):
        p = self._icon_path(f"card_{sys_id.lower()}.png")
        if os.path.exists(p):
            return p
        return self._icon_path("card_default.png")

    def _sys_icon(self, sys_id):
        p = self._icon_path(f"sys_{sys_id.lower()}.png")
        if os.path.exists(p):
            return p
        return self._icon_path("sys_default.png")

    def _init_paths(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self.lib_path = os.path.join(DATA_DIR, "library.json")
        self.state_path = os.path.join(DATA_DIR, "state.json")
        self.home_cache_path = os.path.join(DATA_DIR, "home_cache.json")

    def _read_state(self):
        if os.path.exists(self.state_path):
            try:
                with open(self.state_path, "r", encoding="utf-8") as f:
                    st = json.load(f)
                if isinstance(st, dict):
                    return st
            except (OSError, ValueError, TypeError):
                pass
        return {"recent": [], "favorites": []}

    def _apply_state(self, st):
        self.recent = [gid for gid in st.get("recent", []) if gid in self.game_by_id]
        self.favorites = set(gid for gid in st.get("favorites", []) if gid in self.game_by_id)
        def saved_int(key, default, hi):
            try:
                return clamp(int(st.get(key, default)), 0, hi)
            except (TypeError, ValueError):
                return default
        self.sfx_enabled = bool(st.get("sfx_enabled", True))
        self.sfx_volume = saved_int("sfx_volume", 72, 100)
        self.home_max_games = int(st.get("home_max_games", HOME_MAX_GAMES))
        if self.home_max_games not in (8, 10, 12):
            self.home_max_games = HOME_MAX_GAMES
        try:
            old_zoom = clamp(int(st.get("lib_zoom", 2)), 0, 3)
            zoom_version = int(st.get("zoom_layout_version", 1))
        except (TypeError, ValueError):
            old_zoom, zoom_version = 2, LIB_ZOOM_VERSION
        self._migrate_library_zoom = "lib_zoom" in st and zoom_version < LIB_ZOOM_VERSION
        if self._migrate_library_zoom:
            if zoom_version < 2:
                # Legacy four-slot layout: keep the closest dense/three-column/strip slot.
                old_zoom = {0: 1, 1: 1, 2: 2, 3: 3}.get(old_zoom, 2)
            else:
                # v2 was list/three-column/strip; insert the restored dense grid before three-column.
                old_zoom = {0: 0, 1: 2, 2: 3}.get(old_zoom, 2)
        self.lib_zoom = clamp(old_zoom, 0, len(LIB_ZOOM_LEVELS) - 1)
        for key in ("wifi_icon", "motion", "badge", "avatar"):
            setattr(self, key, saved_int(key, 1, 1))
        self.accent = saved_int("accent", 0, 4)
        # Initialize volume without spawning audio.sh during the first-paint path.
        vp = "/run/muos/cubeswitch_vol"
        if os.path.exists(vp):
            try:
                self.vol_mtime = os.path.getmtime(vp)
            except Exception:
                pass
            self.vol_pct, self.vol_muted = read_volume_state()
        else:
            self.vol_pct, self.vol_muted = 70, False

    def _load_startup(self):
        self._init_paths()
        if not os.path.exists(self.lib_path):
            import indexer
            indexer.build_index(
                roms_root=ROMS_ROOT,
                save_root=SAVE_ROOT,
                out_path=self.lib_path,
                state_path=self.state_path,
            )
        st = self._read_state()
        cache = None
        try:
            if os.path.exists(self.home_cache_path):
                with open(self.home_cache_path, "r", encoding="utf-8") as f:
                    cache = json.load(f)
        except (OSError, ValueError, TypeError):
            cache = None
        if isinstance(cache, dict):
            systems, games = cache.get("systems"), cache.get("games")
            if isinstance(systems, list) and isinstance(games, list) and games:
                ids = {g.get("id") for g in games if isinstance(g, dict)}
                want = set(gid for gid in st.get("recent", []) if isinstance(gid, str)) | \
                       set(gid for gid in st.get("favorites", []) if isinstance(gid, str))
                if want <= ids:
                    self.systems = systems
                    self.sys_label_map = {s["id"]: s["label"] for s in systems if isinstance(s, dict) and "id" in s and "label" in s}
                    self.games = [g for g in games if isinstance(g, dict) and "id" in g]
                    self.game_by_id = {g["id"]: g for g in self.games}
                    self._apply_state(st)
                    self._library_loaded = False
                    return
        self._load_library()

    def _write_home_cache(self):
        try:
            if self._library_loaded:
                covered, seen = [], set()
                for g in self.games:
                    if g.get("cover") and len(covered) < 32:
                        covered.append(g)
                        seen.add(g["id"])
                records = list(covered)
                for gid in list(self.recent[:80]) + sorted(self.favorites):
                    if gid in self.game_by_id and gid not in seen:
                        records.append(self.game_by_id[gid])
                        seen.add(gid)
            else:
                records = list(self.games)
            tmp = self.home_cache_path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"systems": self.systems, "games": records}, f, ensure_ascii=False)
            os.replace(tmp, self.home_cache_path)
        except OSError:
            pass

    def _load_library(self):
        self._init_paths()
        if not os.path.exists(self.lib_path):
            import indexer
            indexer.build_index(
                roms_root=ROMS_ROOT,
                save_root=SAVE_ROOT,
                out_path=self.lib_path,
                state_path=self.state_path,
            )
        with open(self.lib_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.systems = data.get("systems", [])
        self.sys_label_map = {s["id"]: s["label"] for s in self.systems}
        self.games = data.get("games", [])
        self.game_by_id = {g["id"]: g for g in self.games}
        st = self._read_state()
        self._apply_state(st)
        self._library_loaded = True
        self._write_home_cache()

    def _ensure_library_loaded(self):
        if getattr(self, "_library_loaded", True):
            return
        self._load_library()
        self._build_filter_entries()
        self._resolve_filter_index()

    def _save_state(self):
        st = {
            "recent": self.recent[:80],
            "favorites": sorted(self.favorites),
            "sfx_enabled": self.sfx_enabled,
            "sfx_volume": self.sfx_volume,
            "home_max_games": self.home_max_games,
            "lib_zoom": self.lib_zoom,
            "zoom_layout_version": LIB_ZOOM_VERSION,
            "wifi_icon": self.wifi_icon,
            "motion": self.motion,
            "badge": self.badge,
            "avatar": self.avatar,
            "accent": self.accent,
        }
        tmp = self.state_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(st, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.state_path)

    def _current_lib_gid(self):
        if not self.lib_rows:
            return getattr(self, "_last_lib_gid", "") or ""
        try:
            return self.lib_rows[self.lib_row][self.lib_col]["game"]["id"]
        except (IndexError, KeyError, TypeError):
            return ""

    def _load_filter_memory(self):
        self._restore_gid = None
        try:
            with open(FILTER_MEMORY_PATH, "r", encoding="utf-8") as f:
                mem = json.load(f)
            if not isinstance(mem, dict):
                mem = {}
        except (OSError, ValueError, TypeError):
            mem = {}
        mode = mem.get("filter_mode")
        if mode in FILTER_MODES:
            self.filter_mode = mode
        sys_id = mem.get("filter_sys")
        if isinstance(sys_id, str) and (sys_id == "ALL" or sys_id in self.sys_label_map):
            self.filter_sys = sys_id
        sort = mem.get("sort_mode")
        if sort in SORT_MODES:
            self.sort_mode = sort
        key = mem.get("filter_key")
        self._filter_key_saved = key if isinstance(key, str) else ""
        try:
            self._pending_filter_idx = int(mem.get("filter_idx", self.filter_idx))
        except (TypeError, ValueError):
            self._pending_filter_idx = self.filter_idx
        gid = mem.get("lib_gid")
        if isinstance(gid, str) and gid and ((not self._library_loaded) or gid in self.game_by_id):
            self._restore_gid = gid
            self._pending_lib_gid = gid
            self._last_lib_gid = gid
        self.filter_entries = []
        if self._library_loaded:
            self._build_filter_entries()
            self._resolve_filter_index()

    def _resolve_filter_index(self):
        key = getattr(self, "_filter_key_saved", "")
        target = None
        if isinstance(key, str) and key:
            for i, ent in enumerate(self.filter_entries):
                if ent[0] != "header" and f"{ent[0]}:{ent[1]}" == key:
                    target = i
                    break
        if target is None:
            try:
                idx = int(getattr(self, "_pending_filter_idx", self.filter_idx))
            except (TypeError, ValueError):
                idx = self.filter_idx
            if 1 <= idx < len(self.filter_entries) and self.filter_entries[idx][0] != "header":
                target = idx
        if target is not None:
            self.filter_idx = target
        elif not self.filter_entries or self.filter_idx >= len(self.filter_entries) or self.filter_entries[self.filter_idx][0] == "header":
            self.filter_idx = 1 if len(self.filter_entries) > 1 else 0

    def _mark_filter_dirty(self):
        self._filter_dirty = True
        self._filter_save_at = time.monotonic() + 0.35

    def _flush_filter_memory(self, force=False):
        if not getattr(self, "_filter_dirty", False):
            return
        if not force and time.monotonic() < getattr(self, "_filter_save_at", 0.0):
            return
        self._save_filter_memory()

    def _save_filter_memory(self):
        self._filter_dirty = False
        key = getattr(self, "_filter_key_saved", "")
        if self.filter_entries and 0 <= self.filter_idx < len(self.filter_entries):
            ent = self.filter_entries[self.filter_idx]
            if ent[0] != "header":
                key = f"{ent[0]}:{ent[1]}"
        self._filter_key_saved = key
        gid = self._current_lib_gid() or self._restore_gid or ""
        data = {
            "filter_sys": self.filter_sys,
            "filter_mode": self.filter_mode,
            "sort_mode": self.sort_mode,
            "filter_idx": self.filter_idx,
            "filter_key": key,
            "lib_gid": gid,
        }
        try:
            folder = os.path.dirname(FILTER_MEMORY_PATH)
            if folder:
                os.makedirs(folder, exist_ok=True)
            tmp = FILTER_MEMORY_PATH + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            os.replace(tmp, FILTER_MEMORY_PATH)
        except OSError:
            pass

    def _rebuild_home(self):
        # Build Home 10 games: recent first, then favorites, then covered games
        picked = []
        seen = set()
        for gid in self.recent:
            if gid in self.game_by_id and gid not in seen:
                picked.append(self.game_by_id[gid])
                seen.add(gid)
            if len(picked) >= self.home_max_games:
                break
        if len(picked) < self.home_max_games:
            for gid in sorted(self.favorites):
                if gid in self.game_by_id and gid not in seen:
                    picked.append(self.game_by_id[gid])
                    seen.add(gid)
                if len(picked) >= self.home_max_games:
                    break
        if len(picked) < self.home_max_games:
            for g in self.games:
                if g["id"] not in seen and g["cover"]:
                    picked.append(g)
                    seen.add(g["id"])
                if len(picked) >= self.home_max_games:
                    break

        # Compute adaptive widths for each tile in Home carousel
        self.home_tiles = []
        cursor_x = 0
        for g in picked:
            aspect = g.get("aspect", 1.0) or 1.0
            w = int(clamp(round(HOME_ROW_H * aspect), HOME_MIN_W, HOME_MAX_W))
            self.home_tiles.append({
                "type": "game",
                "game": g,
                "x": cursor_x,
                "w": w,
                "h": HOME_ROW_H,
            })
            cursor_x += w + HOME_GAP

        # Rightmost Switch "All Software" circular tile (30% smaller than game row height)
        all_rad = max(8, int(round((HOME_ROW_H // 2 - 6) * 0.7)))
        all_w = min(HOME_ROW_H, all_rad * 2 + 12)
        self.home_tiles.append({
            "type": "all_software",
            "x": cursor_x,
            "w": all_w,
            "h": HOME_ROW_H,
        })
        self.home_idx = clamp(self.home_idx, 0, max(0, len(self.home_tiles) - 1))

    def _rebuild_library(self, keep_gid=None):
        self._ensure_library_loaded()
        if keep_gid is None and self.lib_rows:
            keep_gid = self.lib_rows[self.lib_row][self.lib_col]['game']['id']
        items = list(self.games)
        if self.filter_sys != "ALL":
            items = [g for g in items if g["sys"] == self.filter_sys]
        if self.filter_mode == "fav":
            items = [g for g in items if g["id"] in self.favorites]
        elif self.filter_mode == "recent":
            rec_rank = {gid: i for i, gid in enumerate(self.recent)}
            items = [g for g in items if g["id"] in rec_rank]
            items.sort(key=lambda g: rec_rank[g["id"]])
        elif self.filter_mode == "save":
            items = [g for g in items if g.get("has_save")]

        if self.sort_mode == "name":
            items.sort(key=lambda g: self._title(g).lower())
        elif self.sort_mode == "sys":
            sys_rank = {s["id"]: i for i, s in enumerate(self.systems)}
            items.sort(key=lambda g: (sys_rank.get(g["sys"], 999), self._title(g).lower()))
        elif self.filter_mode != "recent":
            rec_rank = {gid: i for i, gid in enumerate(self.recent)}
            items.sort(key=lambda g: (
                0 if g["id"] in rec_rank else (1 if g["id"] in self.favorites else 2),
                rec_rank.get(g["id"], 9999),
                self._title(g).lower(),
            ))

        self.lib_items = items
        z = LIB_ZOOM_LEVELS[self.lib_zoom]
        self.slide_from = None
        self.carousel_layout = []
        self.carousel_xs = []
        if z.get("list"):
            self.lib_rows = [[{'game': game}] for game in items]
            self.lib_row = 0
            if keep_gid:
                for i, row in enumerate(self.lib_rows):
                    if row[0]['game']['id'] == keep_gid:
                        self.lib_row = i
                        break
            if self.lib_rows:
                self.lib_row = clamp(self.lib_row, 0, len(self.lib_rows) - 1)
            self.lib_col = 0
            self.lib_cam_y = self._grid_scroll(z)[0]
            self._last_lib_gid = self._current_lib_gid()
            return
        if self.lib_zoom == CAROUSEL_ZOOM:
            self.lib_rows = [[{'game': game} for game in items]] if items else []
            self.lib_row = 0
            fallback = clamp(self.lib_col, 0, max(0, len(items)-1))
            self.lib_col = next((i for i, game in enumerate(items) if game['id'] == keep_gid), fallback)
            cursor = 0
            for game in items:
                w, h = fit_cover(game, CAROUSEL_MAX_W, CAROUSEL_MAX_H)
                self.carousel_layout.append((cursor, w, h, game))
                self.carousel_xs.append(cursor)
                cursor += w + CAROUSEL_GAP
            self.carousel_cam_x = self._carousel_camera(self.lib_col)
            self._last_lib_gid = self._current_lib_gid()
            return

        row_h, gap_x = z['row_h'], z['gap_x']
        available = WIN_W - 2 * LIB_MARGIN_X
        rows, cur_row = [], []
        x = LIB_MARGIN_X
        for game in items:
            if 'columns' in z:
                cols = z['columns']
                slot = (available - gap_x * (cols - 1)) // cols
                if len(cur_row) == cols:
                    rows.append(cur_row)
                    cur_row = []
                w, h = fit_cover(game, slot, row_h)
                cx = LIB_MARGIN_X + len(cur_row) * (slot + gap_x) + slot // 2
                x = cx - w // 2
            else:
                aspect = game.get('aspect') or 1.0
                w = int(clamp(round(row_h * aspect), z['min_w'], z['max_w']))
                h = row_h
                if cur_row and x + w > WIN_W - LIB_MARGIN_X - 10:
                    rows.append(cur_row)
                    cur_row = []
                    x = LIB_MARGIN_X
                cx = x + w // 2
            cur_row.append({'game': game, 'x': x, 'w': w, 'h': h, 'cx': cx})
            x += w + gap_x
        if cur_row:
            rows.append(cur_row)

        self.lib_rows = rows
        found = False
        if keep_gid and rows:
            for r_i, row in enumerate(rows):
                for c_i, cell in enumerate(row):
                    if cell["game"]["id"] == keep_gid:
                        self.lib_row, self.lib_col = r_i, c_i
                        found = True
                        break
                if found:
                    break
        if not found:
            self.lib_row = clamp(self.lib_row, 0, max(0, len(rows) - 1))
            if rows:
                self.lib_col = clamp(self.lib_col, 0, len(rows[self.lib_row]) - 1)
            else:
                self.lib_col = 0
        # Snap to the selected row on repack, even deep in a large library.
        self.lib_cam_y = self._grid_scroll(z)[0]
        self._last_lib_gid = self._current_lib_gid()

    def _carousel_camera(self, idx=None):
        if not self.carousel_layout:
            return 0.0
        x, w, _, _ = self.carousel_layout[self.lib_col if idx is None else idx]
        return x + w / 2.0 - WIN_W / 2.0

    def _grid_scroll(self, z):
        stride = z['row_h'] + z['gap_y']
        if z.get('list'):
            height = int((LIB_BOT_Y - LIB_TOP_Y) // z['row_h']) * z['row_h']
        else:
            height = LIB_BOT_Y - LIB_TOP_Y
        limit = max(0, len(self.lib_rows) * stride - height + 24)
        return clamp(self.lib_row * stride - height * 0.34, 0, limit), limit

    def _build_filter_entries(self):
        entries = [
            ("header", "状态筛选"),
            ("mode", "all", "全部游戏", len(self.games), None),
            ("mode", "fav", "仅看收藏 ★", len(self.favorites), None),
            ("mode", "recent", "最近游玩", len(self.recent), None),
            ("mode", "save", "有原机存档", sum(1 for g in self.games if g.get("has_save")), None),
            ("header", "排序方式"),
            ("sort", "default", "智能排序（最近与收藏优先）", None, None),
            ("sort", "name", "按名称 A–Z", None, None),
            ("sort", "sys", "按主机平台分组", None, None),
            ("header", "主机平台"),
            ("sys", "ALL", "全部平台", len(self.games), None),
        ]
        for s in self.systems:
            entries.append(("sys", s["id"], s["label"], s["count"], self._sys_icon(s["id"])))
        self.filter_entries = entries
        # Ensure cursor sits on a selectable row
        if self.filter_idx >= len(entries) or entries[self.filter_idx][0] == "header":
            self.filter_idx = 1

    def _open_library(self, mode=None):
        if mode is not None:
            self.filter_sys = "ALL"
            self.filter_mode = mode
            self.lib_row = self.lib_col = 0
            self.lib_rows = []
            self._rebuild_library()
        else:
            keep_gid = self._current_lib_gid()
            self._rebuild_library(keep_gid=keep_gid or None)
        self.view = "library"
        self._save_filter_memory()

    def _toggle_favorite(self, game):
        gid = game["id"]
        if gid in self.favorites:
            self.favorites.remove(gid)
        else:
            self.favorites.add(gid)
        self._save_state()
        self.play_sfx("favorite")
        if self._library_loaded and self.filter_mode == "fav":
            self._rebuild_library()
        self._rebuild_home()
        self._save_filter_memory()
        self._write_home_cache()

    def _launch_target_game(self):
        """Return the game that pressing A would launch right now, if any."""
        if self.view == "home":
            if self.home_zone != "games" or not self.home_tiles:
                return None
            if not (0 <= self.home_idx < len(self.home_tiles)):
                return None
            tile = self.home_tiles[self.home_idx]
            return tile.get("game") if tile.get("type") == "game" else None
        if self.view == "library":
            if not self.lib_rows:
                return None
            try:
                return self.lib_rows[self.lib_row][self.lib_col]["game"]
            except (IndexError, KeyError, TypeError):
                return None
        return None

    def _a_press(self, game):
        if self.launch_a_down:
            return
        self.launch_a_down = True
        self.launch_a_t = time.monotonic()
        self.launch_a_fired = False
        self.launch_a_game = game

    def _a_tick(self):
        if not self.launch_a_down or self.launch_a_fired:
            return False
        if self.quick_open:
            self.launch_a_down = False
            self.launch_a_game = None
            return False
        if time.monotonic() - self.launch_a_t < self.key_delay:
            return False
        game = self.launch_a_game
        self.launch_a_fired = True
        self.launch_a_down = False
        self.launch_a_game = None
        if game is not None:
            self._launch_game(game, held=True)
            return True
        return False

    def _a_release(self):
        if not self.launch_a_down:
            return
        game = self.launch_a_game
        fired = self.launch_a_fired
        elapsed = time.monotonic() - self.launch_a_t
        self.launch_a_down = False
        self.launch_a_fired = False
        self.launch_a_game = None
        if fired or game is None:
            return
        # A release can arrive in the same poll cycle before _a_tick; classify it
        # by how long A was actually held so a hold is never treated as a tap.
        self._launch_game(game, held=elapsed >= self.key_delay)

    def _launch_game(self, game, held=False):
        skip_load = launch_flag(read_launch_swap(), held)
        write_ra_no_load(bool(skip_load))
        self._save_filter_memory()
        self.play_sfx("launch")
        SDL.SDL_Delay(140)
        gid = game["id"]
        if gid in self.recent:
            self.recent.remove(gid)
        self.recent.insert(0, gid)
        self._save_state()
        self._write_home_cache()
        self.exit_cmd = f"LAUNCH|{game['path']}|{game['sys']}"
        self.running = False

    # -------------------- Input Dispatch --------------------

    def _start_hold(self, act):
        if self.held_act == act:
            return
        now = time.monotonic()
        self.held_act = act
        self.hold_can_bump = True
        self.hold_start_t = now
        self.hold_next_t = now + self.key_delay
        self.handle_action(act)

    def _stop_hold(self, act=None):
        if act is None or self.held_act == act:
            self.held_act = None
            self.hold_can_bump = True

    def handle_action(self, act):
        now = time.monotonic()
        self._active_until = max(self._active_until, now + 0.9)
        self._needs_draw = True
        if act == "A" and not self.quick_open and self.view in ("home", "library"):
            game = self._launch_target_game()
            if game is not None:
                self._a_press(game)
                return
        if act == "MENU" and self.view == "home":
            self._close_quick() if self.quick_open else self._open_quick()
            return
        if self.quick_open:
            self._input_quick(act)
            return
        if self.view == "home":
            self._input_home(act)
        elif self.view == "library":
            self._input_library(act)
        elif self.view == "filter":
            self._input_filter(act)
        elif self.view == "power":
            self._input_power(act)
        elif self.view == "settings":
            self._input_settings(act)
        elif self.view == "apps":
            self._input_apps(act)

    def _input_home(self, act):
        if self.home_zone == "profile":
            if act in ("DOWN", "B"):
                self.home_zone = "games"
                self.play_sfx("nav_action")
            elif act == "A":
                self.play_sfx("confirm")
                self._open_settings()
            elif act in ("LEFT", "RIGHT", "UP"):
                self.play_sfx("bump")
        elif self.home_zone == "games":
            if act == "LEFT":
                if self.home_idx > 0:
                    self.home_idx -= 1
                    self.home_scale = 1.0
                    self.play_sfx("nav_game")
                else:
                    self.play_sfx("bump")
            elif act == "RIGHT":
                if self.home_idx < len(self.home_tiles) - 1:
                    self.home_idx += 1
                    self.home_scale = 1.0
                    self.play_sfx("nav_game")
                else:
                    self.play_sfx("bump")
            elif act == "DOWN":
                self.home_zone = "actions"
                self.play_sfx("nav_action")
            elif act == "UP":
                self.home_zone = "profile"
                self.play_sfx("nav_action")
            elif act == "A" and self.home_tiles:
                tile = self.home_tiles[self.home_idx]
                if tile["type"] == "game":
                    self._launch_game(tile["game"])
                else:
                    self.play_sfx("confirm")
                    self._open_library()
            # (game launches are routed through _a_press/_a_release/_a_tick)
            elif act == "X" and self.home_tiles:
                tile = self.home_tiles[self.home_idx]
                if tile["type"] == "game":
                    self._toggle_favorite(tile["game"])
            elif act == "Y":
                self.play_sfx("filter_open")
                self._rebuild_library()
                self._build_filter_entries()
                self.view = "filter"
        else:  # actions row
            if act == "LEFT":
                if self.action_idx > 0:
                    self.action_idx -= 1
                    self.play_sfx("nav_action")
                else:
                    self.play_sfx("bump")
            elif act == "RIGHT":
                if self.action_idx < len(self.actions) - 1:
                    self.action_idx += 1
                    self.play_sfx("nav_action")
                else:
                    self.play_sfx("bump")
            elif act == "UP" or act == "B":
                self.home_zone = "games"
                self.play_sfx("nav_action")
            elif act == "DOWN":
                self.play_sfx("bump")
            elif act == "A":
                aid = self.actions[self.action_idx][0]
                if aid == "library":
                    self.play_sfx("confirm")
                    self._open_library()
                elif aid == "favorites":
                    self.play_sfx("confirm")
                    self._open_library("fav")
                elif aid == "apps":
                    self.play_sfx("confirm")
                    self.apps_list = discover_apps()
                    self.app_idx = clamp(self.app_idx, 0, max(0, len(self.apps_list) - 1))
                    self.view = "apps"
                elif aid == "config":
                    self.play_sfx("confirm")
                    SDL.SDL_Delay(90)
                    self.exit_cmd = "ACTION|config"
                    self.running = False
                elif aid == "power":
                    self.play_sfx("filter_open")
                    self.power_idx = 0
                    self.view = "power"

    def _input_library(self, act):
        if act == "B":
            self.play_sfx("back")
            self._save_filter_memory()
            self.view = "home"
            return
        if act == "Y":
            self.play_sfx("filter_open")
            self._build_filter_entries()
            self._save_filter_memory()
            self.view = "filter"
            return
        if not self.lib_rows:
            return
        cur_item = self.lib_rows[self.lib_row][self.lib_col]
        if self.lib_zoom == LIST_ZOOM and act in ('LEFT', 'RIGHT', 'L1', 'R1', 'UP', 'DOWN'):
            z = LIB_ZOOM_LEVELS[self.lib_zoom]
            page = max(1, int((LIB_BOT_Y - LIB_TOP_Y) // z['row_h']))
            step = {'UP': -1, 'DOWN': 1, 'LEFT': -page, 'RIGHT': page, 'L1': -page, 'R1': page}[act]
            target = clamp(self.lib_row + step, 0, len(self.lib_rows) - 1)
            if target == self.lib_row:
                self.play_sfx('bump')
                return
            self.lib_row = target
            self.lib_col = 0
            self.play_sfx('nav_game')
            self._mark_filter_dirty()
            return
        if self.lib_zoom == CAROUSEL_ZOOM and act in ('LEFT', 'RIGHT', 'L1', 'R1', 'UP', 'DOWN'):
            step = {'LEFT': -1, 'RIGHT': 1, 'UP': -10, 'DOWN': 10, 'L1': -10, 'R1': 10}[act]
            target = clamp(self.lib_col + step, 0, len(self.lib_items) - 1)
            if target == self.lib_col:
                self.play_sfx('bump')
                return
            self.lib_col = target
            self.lib_row = 0
            self.play_sfx('nav_game')
            self._mark_filter_dirty()
            return
        if act == "LEFT":
            if self.lib_col > 0:
                self.lib_col -= 1
                self.play_sfx("nav_game")
            elif self.lib_row > 0:
                self.lib_row -= 1
                self.lib_col = len(self.lib_rows[self.lib_row]) - 1
                self.play_sfx("nav_game")
            else:
                self.play_sfx("bump")
            self._mark_filter_dirty()
        elif act == "RIGHT":
            if self.lib_col < len(self.lib_rows[self.lib_row]) - 1:
                self.lib_col += 1
                self.play_sfx("nav_game")
            elif self.lib_row < len(self.lib_rows) - 1:
                self.lib_row += 1
                self.lib_col = 0
                self.play_sfx("nav_game")
            else:
                self.play_sfx("bump")
            self._mark_filter_dirty()
        elif act in ("UP", "DOWN", "L1", "R1"):
            step = -1 if act == "UP" else (1 if act == "DOWN" else (-3 if act == "L1" else 3))
            nr = clamp(self.lib_row + step, 0, len(self.lib_rows) - 1)
            if nr != self.lib_row:
                cx = cur_item["cx"]
                self.lib_row = nr
                self.lib_col = min(
                    range(len(self.lib_rows[nr])),
                    key=lambda c: abs(self.lib_rows[nr][c]["cx"] - cx),
                )
                self.play_sfx("nav_game")
            else:
                self.play_sfx("bump")
            self._mark_filter_dirty()
        elif act == "L2":
            if self.lib_zoom > 0:
                self.lib_zoom -= 1
                self._save_state()
                self.play_sfx("nav_action")
                self._rebuild_library(keep_gid=cur_item["game"]["id"])
            else:
                self.play_sfx("bump")
            self._save_filter_memory()
        elif act == "R2":
            if self.lib_zoom < len(LIB_ZOOM_LEVELS) - 1:
                self.lib_zoom += 1
                self._save_state()
                self.play_sfx("nav_action")
                self._rebuild_library(keep_gid=cur_item["game"]["id"])
            else:
                self.play_sfx("bump")
            self._save_filter_memory()
        elif act == "A":
            self._launch_game(cur_item["game"])
        elif act == "X":
            self._toggle_favorite(cur_item["game"])

    def _input_filter(self, act):
        if act in ("B", "Y"):
            self.play_sfx("back")
            self._save_filter_memory()
            self.view = "library"
            return
        if act in ("UP", "DOWN", "L1", "R1"):
            step = -1 if act == "UP" else (1 if act == "DOWN" else (-5 if act == "L1" else 5))
            idx = self.filter_idx + step
            while 0 <= idx < len(self.filter_entries) and self.filter_entries[idx][0] == "header":
                idx += (1 if step > 0 else -1)
            idx = clamp(idx, 1, len(self.filter_entries) - 1)
            if self.filter_entries[idx][0] == "header":
                idx = clamp(idx + 1, 1, len(self.filter_entries) - 1)
            if idx != self.filter_idx:
                self.filter_idx = idx
                self.play_sfx("nav_action")
                self._save_filter_memory()
            else:
                self.play_sfx("bump")
        elif act == "A":
            ent = self.filter_entries[self.filter_idx]
            kind, val = ent[0], ent[1]
            if kind == "mode":
                self.filter_mode = val
            elif kind == "sort":
                self.sort_mode = val
            elif kind == "sys":
                self.filter_sys = val
            self.play_sfx("confirm")
            self.lib_row = self.lib_col = 0
            self.lib_rows = []  # A new filter starts at its first result.
            self._rebuild_library()
            self.view = "library"
            self._save_filter_memory()
    def _input_apps(self, act):
        if act == "B":
            self.play_sfx("back")
            self.view = "home"
            return
        n = len(self.apps_list)
        if n == 0:
            return
        cols = APP_COLS
        if act == "LEFT":
            if self.app_idx > 0:
                self.app_idx -= 1
                self.play_sfx("nav_game")
            else:
                self.play_sfx("bump")
        elif act == "RIGHT":
            if self.app_idx < n - 1:
                self.app_idx += 1
                self.play_sfx("nav_game")
            else:
                self.play_sfx("bump")
        elif act == "UP":
            if self.app_idx - cols >= 0:
                self.app_idx -= cols
                self.play_sfx("nav_game")
            else:
                self.play_sfx("bump")
        elif act == "DOWN":
            if (self.app_idx // cols + 1) * cols < n:
                self.app_idx = min(self.app_idx + cols, n - 1)
                self.play_sfx("nav_game")
            else:
                self.play_sfx("bump")
        elif act == "A":
            app = self.apps_list[self.app_idx]
            self.play_sfx("launch")
            SDL.SDL_Delay(140)
            self.exit_cmd = f"APP|{app['dir']}"
            self.running = False

    def _open_quick(self):
        self._stop_hold()
        self.quick_open = True
        self.quick_idx = 0
        self.quick_confirm = None
        self.vol_pct, self.vol_muted = read_volume_state()
        self.bright_pct = read_brightness_pct()
        self.play_sfx("filter_open")

    def _close_quick(self):
        self.quick_open = False
        self.quick_confirm = None
        self._stop_hold()
        self.play_sfx("back")

    def _quick_step(self, direction):
        if self.quick_idx == 0:
            cur = 0 if self.vol_muted else clamp(self.vol_pct, 0, 100)
            target = clamp(int(round((cur + direction * 5) / 5.0)) * 5, 0, 100)
            if target == cur:
                self.play_sfx("bump")
                return
            self.vol_pct, self.vol_muted = target, target == 0
            set_volume_pct(target)
            self.play_sfx("nav_action")
        elif self.quick_idx == 1:
            cur = clamp(int(self.bright_pct), 5, 100)
            target = clamp(cur + direction * 10, 5, 100)
            if target == cur:
                self.play_sfx("bump")
                return
            self.bright_pct = target
            set_brightness_pct(target)
            self.play_sfx("nav_action")

    def _input_quick(self, act):
        if self.quick_confirm:
            if act == "B":
                self.quick_confirm = None
                self.play_sfx("back")
            elif act == "A":
                pid = self.quick_confirm
                self.quick_confirm = None
                self.quick_open = False
                self.play_sfx("reboot" if pid == "reboot" else "shutdown")
                SDL.SDL_Delay(180)
                self.exit_cmd = f"POWER|{pid}"
                self.running = False
            return
        if act == "B":
            self._close_quick()
        elif act in ("UP", "DOWN", "L1", "R1"):
            step = {"UP": -1, "DOWN": 1, "L1": -6, "R1": 6}[act]
            target = clamp(self.quick_idx + step, 0, 4)
            if target != self.quick_idx:
                self.quick_idx = target
                self.play_sfx("nav_action")
            else:
                self.play_sfx("bump")
        elif act == "LEFT":
            self._quick_step(-1)
        elif act == "RIGHT":
            self._quick_step(1)
        elif act == "A":
            if self.quick_idx == 2:
                self.play_sfx("confirm")
                SDL.SDL_Delay(100)
                self.quick_open = False
                self.exit_cmd = "POWER|sleep"
                self.running = False
            elif self.quick_idx == 3:
                self.quick_confirm = "shutdown"
                self.play_sfx("filter_open")
            elif self.quick_idx == 4:
                self.quick_confirm = "reboot"
                self.play_sfx("filter_open")

    def _input_power(self, act):
        if act == "B":
            self.play_sfx("back")
            self.view = "home"
        elif act == "UP":
            if self.power_idx > 0:
                self.power_idx -= 1
                self.play_sfx("nav_action")
            else:
                self.play_sfx("bump")
        elif act == "DOWN":
            if self.power_idx < len(self.power_items) - 1:
                self.power_idx += 1
                self.play_sfx("nav_action")
            else:
                self.play_sfx("bump")
        elif act == "A":
            pid = self.power_items[self.power_idx][0]
            if pid == "reboot":
                self.play_sfx("reboot")
            elif pid == "shutdown":
                self.play_sfx("shutdown")
            else:
                self.play_sfx("confirm")
            SDL.SDL_Delay(180)
            self.exit_cmd = f"POWER|{pid}"
            self.running = False

    def _poll_events(self, wait_ms=0):
        ev = SDL_Event()
        if wait_ms > 0:
            # SDL_WaitEventTimeout busy-polls (~1ms) with this device's SDL backend;
            # a short real sleep keeps input latency at one frame without burning CPU.
            time.sleep(min(wait_ms, 250) / 1000.0)
        had_event = False
        while SDL.SDL_PollEvent(ctypes.byref(ev)):
            had_event = True
            t = ev.type
            if t == SDL_QUIT:
                self.running = False
            elif t == SDL_KEYDOWN and not ev.key.repeat:
                k = ev.key.keysym.sym
                if k == 1073741904:   self._start_hold("LEFT")
                elif k == 1073741903: self._start_hold("RIGHT")
                elif k == 1073741906: self._start_hold("UP")
                elif k == 1073741905: self._start_hold("DOWN")
                elif k == 113:        self._start_hold("L1")
                elif k == 101:        self._start_hold("R1")
                elif k == 45:         self.handle_action("L2")
                elif k == 61:         self.handle_action("R2")
                elif k in (13, 32, 97):   self.handle_action("A")
                elif k in (27, 8, 98):    self.handle_action("B")
                elif k == 120:            self.handle_action("X")
                elif k == 121:            self.handle_action("Y")
                elif k in (109, 77):      self.handle_action("MENU")
            elif t == SDL_KEYUP:
                k = ev.key.keysym.sym
                if k in (13, 32, 97):  self._a_release()
                if k == 1073741904:   self._stop_hold("LEFT")
                elif k == 1073741903: self._stop_hold("RIGHT")
                elif k == 1073741906: self._stop_hold("UP")
                elif k == 1073741905: self._stop_hold("DOWN")
                elif k == 113:        self._stop_hold("L1")
                elif k == 101:        self._stop_hold("R1")
            elif t == SDL_CONTROLLERBUTTONDOWN:
                b = ev.cbutton.button
                # muOS retro.txt maps physical Nintendo buttons directly:
                # 0=A (Confirm), 1=B (Back), 2=X (Favorite), 3=Y (Filter)
                if b == 0:    self.handle_action("A")
                elif b == 1:  self.handle_action("B")
                elif b == 2:  self.handle_action("X")
                elif b == 3:  self.handle_action("Y")
                elif b == 5:  self.handle_action("MENU")
                elif b == 9:  self._start_hold("L1")
                elif b == 10: self._start_hold("R1")
                elif b == 11: self._start_hold("UP")
                elif b == 12: self._start_hold("DOWN")
                elif b == 13: self._start_hold("LEFT")
                elif b == 14: self._start_hold("RIGHT")
            elif t == SDL_CONTROLLERBUTTONUP:
                b = ev.cbutton.button
                if b == 0:    self._a_release()
                if b == 9:    self._stop_hold("L1")
                elif b == 10: self._stop_hold("R1")
                elif b == 11: self._stop_hold("UP")
                elif b == 12: self._stop_hold("DOWN")
                elif b == 13: self._stop_hold("LEFT")
                elif b == 14: self._stop_hold("RIGHT")
            elif t == SDL_CONTROLLERAXISMOTION:
                if ev.caxis.axis in (0, 1):
                    v = ev.caxis.value
                    dx, dy = self.axis_dir
                    if ev.caxis.axis == 0:
                        dx = -1 if v < -18000 else (1 if v > 18000 else 0)
                    else:
                        dy = -1 if v < -18000 else (1 if v > 18000 else 0)
                    if (dx, dy) != self.axis_dir:
                        self.axis_dir = (dx, dy)
                        if dx < 0: self._start_hold("LEFT")
                        elif dx > 0: self._start_hold("RIGHT")
                        elif dy < 0: self._start_hold("UP")
                        elif dy > 0: self._start_hold("DOWN")
                        else: self._stop_hold()
                elif ev.caxis.axis == 4:  # L2 (lefttrigger)
                    pressed = (ev.caxis.value > 16000)
                    if pressed and not self.l2_down:
                        self.handle_action("L2")
                    self.l2_down = pressed
                elif ev.caxis.axis == 5:  # R2 (righttrigger)
                    pressed = (ev.caxis.value > 16000)
                    if pressed and not self.r2_down:
                        self.handle_action("R2")
                    self.r2_down = pressed
            elif t == SDL_JOYHATMOTION and not self.controllers:
                v = ev.jhat.value
                if v & 1: self._start_hold("UP")
                elif v & 4: self._start_hold("DOWN")
                elif v & 8: self._start_hold("LEFT")
                elif v & 2: self._start_hold("RIGHT")
                else: self._stop_hold()
            elif t == SDL_JOYBUTTONDOWN and not self.controllers:
                b = ev.jbutton.button
                if b == 0: self.handle_action("A")
                elif b == 1: self.handle_action("B")
                elif b == 2: self.handle_action("X")
                elif b == 3: self.handle_action("Y")
                elif b == 4: self._start_hold("L1")
                elif b == 5: self._start_hold("R1")
                elif b == 6: self.handle_action("L2")
                elif b == 7: self.handle_action("R2")
                elif b in (10, 12): self.handle_action("MENU")
            elif t == SDL_JOYBUTTONUP and not self.controllers:
                b = ev.jbutton.button
                if b == 0: self._a_release()
                if b == 4: self._stop_hold("L1")
                elif b == 5: self._stop_hold("R1")

        # Accelerated hold-repeat for D-pad, keyboard, and analog stick!
        if self.held_act:
            now = time.monotonic()
            if now >= self.hold_next_t:
                self.handle_action(self.held_act)
                self.hold_next_t = now + clamp(self.key_repeat, 0.025, 0.5)
                had_event = True
        if self._a_tick():
            had_event = True
        return had_event

    # -------------------- Rendering --------------------

    def _refresh_status(self, now=None):
        if now is None:
            now = time.monotonic()
        if now - self.last_status_poll > 5.0:
            old = (self.bat_pct, self.bat_chg, self.wifi_on)
            self.bat_pct, self.bat_chg = read_battery()
            self.wifi_on = is_wifi_connected()
            self.last_status_poll = now
            return old != (self.bat_pct, self.bat_chg, self.wifi_on)
        return False

    def _draw_header(self):
        now = time.monotonic()
        self._refresh_status(now)

        # Left side: top-left Switch circular avatar (entry to CubeSwitch settings)
        if self.view in ("home", "power"):
            av = self.tex_icons.get(self._icon_path("ui_avatar.png"))
            asz = 58
            ax, ay = 30, HEADER_CY - asz // 2
            if av:
                r = SDL_Rect(ax, ay, asz, asz)
                SDL.SDL_RenderCopy(self.ren, av[0], None, ctypes.byref(r))
            if self.view == "home" and self.home_zone == "profile":
                c_ring = self.tex_icons.get(self._icon_path("ui_circle_ring.png"))
                col, p = switch_pulse_color(now - self._t0)
                if c_ring:
                    SDL.SDL_SetTextureColorMod(c_ring[0], col[0], col[1], col[2])
                    SDL.SDL_SetTextureAlphaMod(c_ring[0], int(lerp(215, 255, p)))
                    sz = 76
                    rr = SDL_Rect(ax + asz // 2 - sz // 2, HEADER_CY - sz // 2, sz, sz)
                    SDL.SDL_RenderCopy(self.ren, c_ring[0], None, ctypes.byref(rr))
                    SDL.SDL_SetTextureColorMod(c_ring[0], 255, 255, 255)
                    SDL.SDL_SetTextureAlphaMod(c_ring[0], 255)
                else:
                    draw_circle_ring(self.ren, ax + asz // 2, HEADER_CY, 33, 3, col, alpha=255)
                self.text.draw("CubeSwitch 设置", ax + asz + 14, HEADER_CY - 2, 20, COL_CYAN, valign="center")
        elif self.view == "settings":
            av = self.tex_icons.get(self._icon_path("ui_avatar.png"))
            tx = 30
            if av:
                asz = 38
                r = SDL_Rect(30, HEADER_CY - asz // 2, asz, asz)
                SDL.SDL_RenderCopy(self.ren, av[0], None, ctypes.byref(r))
                tx = 80
            self.text.draw("CubeSwitch 设置", tx, HEADER_CY - 2, 25, COL_TEXT, valign="center")
        elif self.view == "apps":
            tw, _ = self.text.draw("应用程序", 30, HEADER_CY - 2, 26, COL_TEXT, valign="center")
            self.text.draw(f"{len(self.apps_list)}", 30 + tw + 12, HEADER_CY - 1, 17, COL_CYAN, valign="center")
        else:
            title = "全部游戏"
            if self.filter_mode == "fav":
                title = "收藏夹"
            elif self.filter_mode == "recent":
                title = "最近游玩"
            elif self.filter_mode == "save":
                title = "有原机存档"
            if self.filter_sys != "ALL":
                title = f"{self.sys_label_map.get(self.filter_sys, self.filter_sys)} · {title}"
            tw, _ = self.text.draw(title, 30, HEADER_CY - 2, 24, COL_TEXT, valign="center", max_w=360)
            self.text.draw(f"{len(self.lib_items)}", 30 + tw + 12, HEADER_CY - 1, 17, COL_CYAN, valign="center")

        rx = WIN_W - 28

        # The enabled visual elements share the right edge without leaving gaps.
        style = self.battery_style
        if style in (0, 2):
            bw, bh = 34, 18
            bolt_tex = self.tex_icons.get(self._icon_path("ui_bat_bolt.png")) if self.bat_chg else None
            bolt_w = 9 if self.bat_chg else 0
            bolt_gap = 5 if self.bat_chg else 0
            bx = rx - bw - (bolt_w + bolt_gap)
            by = HEADER_CY - bh // 2
            fill_max = 24
            fill_w = max(2, int(fill_max * self.bat_pct / 100.0))
            # Nintendo Switch UI: bright lime-green charge fill; bolt sits right of the battery
            bcol = (94, 247, 24) if self.bat_chg else (244, 67, 54) if self.bat_pct <= 10 else (255, 159, 26) if self.bat_pct <= 20 else COL_TEXT
            fill_rect(self.ren, bx + 3, HEADER_CY - 6, fill_w, 12, bcol)
            bshell = self.tex_icons.get(self._icon_path("ui_bat_shell.png"))
            if bshell:
                r = SDL_Rect(bx, by, bw, bh)
                SDL.SDL_RenderCopy(self.ren, bshell[0], None, ctypes.byref(r))
            if bolt_tex:
                br = SDL_Rect(bx + bw + bolt_gap, HEADER_CY - 10, bolt_w, 19)
                SDL.SDL_RenderCopy(self.ren, bolt_tex[0], None, ctypes.byref(br))
            rx = bx - 6
        if style in (1, 2):
            pw, _ = self.text.draw(f"{self.bat_pct}%", rx, HEADER_CY - 2, 19, COL_TEXT, align="right", valign="center")
            rx -= pw
        if style != 3:
            rx -= 14
        if self.wifi_icon:
            ww, wh = 28, 21
            wf = self.tex_icons.get(self._icon_path("ui_wifi_on.png" if self.wifi_on else "ui_wifi_off.png"))
            if wf:
                r = SDL_Rect(rx - ww, HEADER_CY - wh // 2, ww, wh)
                SDL.SDL_RenderCopy(self.ren, wf[0], None, ctypes.byref(r))
            rx -= ww + 14
        clock_str = self._clock()
        self._last_clock = clock_str
        if clock_str:
            self.text.draw(clock_str, rx, HEADER_CY - 2, 24, COL_TEXT, align="right", valign="center", max_w=216)

    def _draw_footer(self):
        # Hairline divider
        fill_rect(self.ren, 28, FOOTER_Y, WIN_W - 56, 1, COL_DIVIDER)
        # Left handheld glyph strictly centered on FOOTER_CY
        hh = self.tex_icons.get(self._icon_path("ui_handheld.png"))
        if hh:
            hsz = 38
            r = SDL_Rect(30, FOOTER_CY - hsz // 2, hsz, hsz)
            SDL.SDL_RenderCopy(self.ren, hh[0], None, ctypes.byref(r))

        if self.quick_open:
            if self.quick_confirm:
                hints = [('b', '取消'), ('a', '确认')]
            elif self.quick_idx in (0, 1):
                hints = [('directions', '调整'), ('b', '关闭')]
            else:
                hints = [('b', '关闭'), ('a', '确定')]
        elif self.view == 'home':
            if self.home_zone == 'profile':
                hints = [('m', '菜单'), ('b', '返回'), ('a', '打开')]
            elif self.home_zone == 'actions':
                hints = [('m', '菜单'), ('b', '返回'), ('a', '确定')]
            elif self.home_tiles[self.home_idx]['type'] == 'game':
                game = self.home_tiles[self.home_idx]['game']
                hints = [('m', '菜单'), ('x', '取消收藏' if game['id'] in self.favorites else '收藏'), ('y', '筛选'), ('a', '开始')]
            else:
                hints = [('m', '菜单'), ('y', '筛选'), ('a', '打开')]
        elif self.view == 'library':
            hints = [('y', '筛选'), ('b', '返回')]
            if self.lib_rows:
                game = self.lib_rows[self.lib_row][self.lib_col]['game']
                hints = [('l2r2', '缩放'), ('y', '筛选'), ('x', '取消收藏' if game['id'] in self.favorites else '收藏'), ('b', '返回'), ('a', '开始')]
        elif self.view == "filter":
            hints = [("b", "关闭"), ("a", "应用")]
        elif self.view == "settings":
            hints = self._setting_hints()
        elif self.view == "apps":
            hints = [("b", "返回"), ("a", "打开")]
        else:
            hints = [("b", "取消"), ("a", "确认")]

        rx = WIN_W - 30
        for btn_id, label in reversed(hints):
            tw, _ = self.text.draw(label, rx, FOOTER_CY, 19, COL_TEXT, align="right", valign="center")
            rx -= tw + 8
            ic = self.tex_icons.get(self._icon_path(f"btn_{btn_id}.png"))
            bw = 58 if btn_id == "l2r2" else (32 if btn_id == "directions" else 28)
            bh = 28
            if ic:
                r = SDL_Rect(rx - bw, FOOTER_CY - bh // 2, bw, bh)
                SDL.SDL_RenderCopy(self.ren, ic[0], None, ctypes.byref(r))
            rx -= bw + 24

    def _platform_label(self, game):
        return self.sys_label_map.get(game["sys"], game["sys"])

    def _game_title_with_platform(self, game):
        return f"{self._title(game)} [{self._platform_label(game)}]"

    def _draw_game_title(self, game, x, y, size, color, align="center", valign="top", max_w=0):
        base = self._title(game)
        suffix = f" [{self._platform_label(game)}]"
        if max_w <= 0:
            return self.text.draw(base + suffix, x, y, size, color, align=align, valign=valign)
        suffix_item = self.text.get(suffix, size, color)
        suffix_w = suffix_item[1] if suffix_item else 0
        if suffix_w >= max_w:
            return self.text.draw(base + suffix, x, y, size, color, align=align, valign=valign, max_w=max_w)
        shown, base_w = self.text.fit(base, size, color, max_w - suffix_w)
        total = base_w + suffix_w
        dx = x
        if align == "center":
            dx = x - total // 2
        elif align == "right":
            dx = x - total
        _, h = self.text.draw(shown, dx, y, size, color, align="left", valign=valign)
        self.text.draw(suffix, dx + base_w, y, size, color, align="left", valign=valign)
        return total, h

    def _draw_game_card(self, game, x, y, w, h, selected, t, sync_cover=True):
        # Card background surface
        fill_rect(self.ren, x, y, w, h, COL_SURFACE)
        # Load real cover or uniform console placeholder card
        cover = game.get("cover")
        tex_item = self.tex_covers.get(cover, sync=sync_cover, urgent=selected or sync_cover) if cover else None
        if not tex_item:
            tex_item = self.tex_icons.get(self._card_placeholder(game["sys"]))

        if tex_item:
            r = SDL_Rect(int(x), int(y), int(w), int(h))
            SDL.SDL_RenderCopy(self.ren, tex_item[0], None, ctypes.byref(r))

        # Subtle crisp 1px dark border when unselected
        if not selected:
            draw_rect(self.ren, x, y, w, h, (62, 66, 74), alpha=180, thick=1)

        # Favorite star badge in top-right corner
        if game["id"] in self.favorites and self.badge:
            sb = self.tex_icons.get(self._icon_path("ui_star_badge.png"))
            if sb:
                bs = 38 if h >= 200 else 30
                r = SDL_Rect(int(x + w - bs - 6), int(y + 6), bs, bs)
                SDL.SDL_RenderCopy(self.ren, sb[0], None, ctypes.byref(r))

        # Keep actual artwork unobstructed.
        if not cover:
            tag = self.sys_label_map.get(game["sys"], game["sys"])
            # Draw subtle translucent dark pill
            tw_est = min(w - 16, max(44, len(tag) * 11 + 14))
            fill_rect(self.ren, x + 8, y + h - 28, tw_est, 21, (16, 18, 22), alpha=190)
            self.text.draw(tag, x + 8 + tw_est // 2, y + h - 27, 13, (220, 226, 236), align="center", max_w=tw_est - 6)

        if selected:
            frame_tex = self.tex_icons.get(self._icon_path("ui_focus_frame.png"))
            draw_switch_focus_rect(self.ren, x, y, w, h, t, frame_tex)

    def _draw_home(self, t):
        # Smooth camera centering on focused tile
        if self.home_tiles:
            ft = self.home_tiles[self.home_idx]
            target_x = ft["x"] + ft["w"] / 2.0 - WIN_W / 2.0
            # Keep clean 48px left/right breathing margin like real Switch
            min_cam = -48.0
            last = self.home_tiles[-1]
            max_cam = max(min_cam, last["x"] + last["w"] - WIN_W + 48.0)
            target_x = clamp(target_x, min_cam, max_cam)
            speed = 0.22 if self.motion else 1.0
            self.home_cam_x = lerp(self.home_cam_x, target_x, speed)
            self.home_scale = lerp(self.home_scale, (1.015 if self.home_zone == "games" else 1.0) if self.motion else 1.0, 0.28 if self.motion else 1.0)

        # Draw floating Switch cyan title above selected tile
        if self.home_zone == "games" and self.home_tiles:
            ft = self.home_tiles[self.home_idx]
            title_x = clamp(ft["x"] + ft["w"] / 2.0 - self.home_cam_x, 150, WIN_W - 150)
            is_game_title = ft["type"] == "game"
            title_str = self._game_title_with_platform(ft["game"]) if is_game_title else "全部游戏"
            title = self.text.get(title_str, 26, COL_CYAN)
            half = min(title[1] if title else 0, WIN_W - 72) // 2
            title_x = clamp(title_x, 36 + half, WIN_W - 36 - half)
            if is_game_title:
                self._draw_game_title(ft["game"], title_x, HOME_ROW_Y - 54, 26, COL_CYAN, align="center", max_w=WIN_W - 72)
            else:
                self.text.draw(title_str, title_x, HOME_ROW_Y - 54, 26, COL_CYAN, align="center", max_w=WIN_W - 72)

        # Draw horizontal adaptive-aspect-ratio game cards
        selected_draw = None
        for idx, tile in enumerate(self.home_tiles):
            sx = tile["x"] - self.home_cam_x
            sw, sh = tile["w"], tile["h"]
            if sx + sw < -40 or sx > WIN_W + 40:
                continue
            is_sel = (self.home_zone == "games" and idx == self.home_idx)
            if is_sel:
                # Defer selected card so its glowing border renders cleanly on top
                selected_draw = (tile, sx, sw, sh)
                continue
            if tile["type"] == "game":
                self._draw_game_card(tile["game"], sx, HOME_ROW_Y, sw, sh, False, t, sync_cover=False)
            else:
                self._draw_all_software_tile(sx, HOME_ROW_Y, sw, sh, False, t)

        if selected_draw:
            tile, sx, sw, sh = selected_draw
            sc = self.home_scale
            nw, nh = int(sw * sc), int(sh * sc)
            nx = int(sx - (nw - sw) / 2)
            ny = int(HOME_ROW_Y - (nh - sh) / 2)
            if tile["type"] == "game":
                self._draw_game_card(tile["game"], nx, ny, nw, nh, True, t, sync_cover=False)
            else:
                self._draw_all_software_tile(nx, ny, nw, nh, True, t)

        # Async cover priority expands outward from the focused home tile
        pf = []
        n_tiles = len(self.home_tiles)
        if n_tiles:
            focus = clamp(self.home_idx, 0, n_tiles - 1)
            tf = self.home_tiles[focus]
            if tf["type"] == "game":
                pf.append(tf["game"].get("cover"))
            for step in range(1, n_tiles):
                for idx_t in (focus + step, focus - step):
                    if 0 <= idx_t < n_tiles and self.home_tiles[idx_t]["type"] == "game":
                        pf.append(self.home_tiles[idx_t]["game"].get("cover"))
        self.tex_covers.prioritize(pf)

        # 90px disc and 108px pitch at native panel resolution.
        n_act = len(self.actions)
        rad = 45
        gap = 18
        total_w = n_act * (rad * 2) + (n_act - 1) * gap
        start_x = (WIN_W - total_w) // 2 + rad
        cy = 547

        c_bg = self.tex_icons.get(self._icon_path("ui_circle_bg.png"))
        c_hi = self.tex_icons.get(self._icon_path("ui_circle_bg_hi.png"))
        c_ring = self.tex_icons.get(self._icon_path("ui_circle_ring.png"))

        for i, (aid, label, icon_fn) in enumerate(self.actions):
            cx = start_x + i * (rad * 2 + gap)
            is_sel = (self.home_zone == "actions" and i == self.action_idx)
            disc = c_hi if is_sel else c_bg
            if disc:
                dr = SDL_Rect(cx - rad, cy - rad, rad * 2, rad * 2)
                SDL.SDL_RenderCopy(self.ren, disc[0], None, ctypes.byref(dr))
            else:
                fill_circle(self.ren, cx, cy, rad, COL_SURFACE_HI if is_sel else COL_SURFACE)
            ic = self.tex_icons.get(self._icon_path(icon_fn))
            if ic:
                isz = 52
                r = SDL_Rect(cx - isz // 2, cy - isz // 2, isz, isz)
                SDL.SDL_RenderCopy(self.ren, ic[0], None, ctypes.byref(r))
            if is_sel:
                draw_switch_focus_circle(self.ren, cx, cy, rad, t, c_ring)
                self.text.draw(label, cx, cy + rad + 24, 20, COL_CYAN, align="center", valign="center")

    def _draw_all_software_tile(self, x, y, w, h, selected, t):
        # Real Switch HOME uses a circular All Software button with a 4-square outline glyph.
        cx, cy = x + w / 2.0, y + h / 2.0
        rad = max(8, min(w, h) // 2 - 6)
        fill_circle(self.ren, cx, cy, rad, (64, 64, 64))
        draw_circle_ring(self.ren, cx, cy, rad, 1, (88, 92, 100), alpha=180)
        ic = self.tex_icons.get(self._icon_path("ui_library_tile.png"))
        if ic:
            isz = max(24, int(rad * 0.76))
            r = SDL_Rect(int(cx - isz / 2), int(cy - isz / 2), isz, isz)
            SDL.SDL_RenderCopy(self.ren, ic[0], None, ctypes.byref(r))
        if selected:
            draw_switch_focus_circle(self.ren, cx, cy, rad, t)

    def _draw_carousel(self, t):
        if not self.carousel_layout:
            return
        idx = clamp(self.lib_col, 0, len(self.carousel_layout) - 1)
        game = self.carousel_layout[idx][3]
        center = WIN_W // 2
        target = self._carousel_camera(idx)
        self.carousel_cam_x = lerp(self.carousel_cam_x, target, 0.20 if self.motion else 1.0)
        cam = self.carousel_cam_x
        self._draw_game_title(game, center, 130, 26, COL_CYAN, align='center',
                              valign='center', max_w=WIN_W - 72)

        # A continuous horizontal strip: the previewed cover stays centred and
        # visible neighbours remain on both sides while the strip slides.
        clip = SDL_Rect(0, 160, WIN_W, 422)
        SDL.SDL_RenderSetClipRect(self.ren, ctypes.byref(clip))
        reach = CAROUSEL_MAX_W + CAROUSEL_GAP
        lo = bisect.bisect_left(self.carousel_xs, cam - reach)
        hi = bisect.bisect_right(self.carousel_xs, cam + WIN_W + CAROUSEL_GAP)
        selected = None
        for i in range(lo, min(hi, len(self.carousel_layout))):
            x, w, h, item = self.carousel_layout[i]
            sx = round(x - cam)
            if sx + w < -20 or sx > WIN_W + 20:
                continue
            sy = round(CAROUSEL_CY - h / 2.0)
            if i == idx and self.view == 'library':
                selected = (item, sx, sy, w, h)
            else:
                self._draw_game_card(item, sx, sy, w, h, False, t, sync_cover=False)
        if selected:
            item, sx, sy, w, h = selected
            self._draw_game_card(item, sx, sy, w, h, True, t, sync_cover=False)
        SDL.SDL_RenderSetClipRect(self.ren, None)
        # Async cover priority expands outward from the focused cover (+/-1, +/-2, ...)
        pf = [game.get("cover")]
        for off in range(1, 17):
            if idx + off < len(self.carousel_layout):
                pf.append(self.carousel_layout[idx + off][3].get("cover"))
            if idx - off >= 0:
                pf.append(self.carousel_layout[idx - off][3].get("cover"))
        self.tex_covers.prioritize(pf)

        platform = self.sys_label_map.get(game['sys'], game['sys'])
        self.text.draw(f'{platform}    {idx+1} / {len(self.lib_items)}', center, 615, 19,
                       COL_SUBTEXT, align='center', valign='center', max_w=WIN_W-72)

    def _draw_library_list(self, t):
        z = LIB_ZOOM_LEVELS[self.lib_zoom]
        row_h = z["row_h"]
        view_top = LIB_TOP_Y + 4
        view_h = int((LIB_BOT_Y - LIB_TOP_Y) // row_h) * row_h
        target_y, max_y = self._grid_scroll(z)
        self.lib_cam_y = lerp(self.lib_cam_y, target_y, 0.24 if self.motion else 1.0)

        list_x, list_w = 24, 376
        divider_x = 412
        preview_x = 430
        preview_w = WIN_W - 24 - preview_x
        fill_rect(self.ren, divider_x, view_top + 6, 1, view_h - 12, COL_DIVIDER, alpha=120)

        clip = SDL_Rect(0, view_top, divider_x, view_h)
        SDL.SDL_RenderSetClipRect(self.ren, ctypes.byref(clip))
        first = max(0, int(self.lib_cam_y // row_h) - 1)
        last = min(len(self.lib_rows) - 1, int((self.lib_cam_y + view_h) // row_h) + 1)
        for r_idx in range(first, last + 1):
            ry = view_top + r_idx * row_h - self.lib_cam_y + 2
            row_hi = row_h - 4
            game = self.lib_rows[r_idx][0]["game"]
            is_sel = (r_idx == self.lib_row and self.view == "library")
            if is_sel:
                fill_rect(self.ren, list_x, ry, list_w, row_hi, COL_SURFACE_HI)
                col, _ = switch_pulse_color(t)
                fill_rect(self.ren, list_x, ry + 5, 4, row_hi - 10, col)
                draw_rect(self.ren, list_x, ry, list_w, row_hi, col, thick=2)
            tcol = COL_CYAN if is_sel else COL_TEXT
            title_w = list_w - 28
            if game["id"] in self.favorites and self.badge:
                # Reserve a right-hand slot for the favourite star so the title
                # never runs underneath it in the list view.
                star_sz = 20
                star_x = list_x + list_w - star_sz - 8
                star_y = ry + (row_hi - star_sz) // 2
                sb = self.tex_icons.get(self._icon_path("ui_star_badge.png"))
                if sb:
                    sr = SDL_Rect(int(star_x), int(star_y), star_sz, star_sz)
                    SDL.SDL_RenderCopy(self.ren, sb[0], None, ctypes.byref(sr))
                else:
                    self.text.draw("★", star_x + star_sz // 2, ry + row_hi // 2, 17, COL_GOLD,
                                   align="center", valign="center")
                title_w -= star_sz + 10
            self._draw_game_title(game, list_x + 16, ry + row_hi // 2, 19, tcol,
                                  align="left", valign="center", max_w=title_w)
        SDL.SDL_RenderSetClipRect(self.ren, None)

        if max_y > 0:
            sb_h = max(36, int(view_h * view_h / (max_y + view_h)))
            sb_y = view_top + int((view_h - sb_h) * (self.lib_cam_y / max_y))
            fill_rect(self.ren, divider_x - 6, sb_y, 4, sb_h, (96, 102, 114))

        focused = self.lib_items[self.lib_row]
        pw, ph = fit_cover(focused, preview_w, 380)
        px = preview_x + (preview_w - pw) // 2
        py = view_top + (view_h - ph) // 2
        self._draw_game_card(focused, px, py, pw, ph, False, t, sync_cover=False)
        self._draw_game_title(focused, WIN_W // 2, FOOTER_Y - 24, 20, COL_CYAN,
                              align="center", valign="center", max_w=WIN_W - 80)
        page = max(1, int((LIB_BOT_Y - LIB_TOP_Y) // row_h))
        # Async cover priority expands outward from the focused list row
        pf = [focused.get("cover")]
        for off in range(1, max(page, 12) + 1):
            for idx in (self.lib_row + off, self.lib_row - off):
                if 0 <= idx < len(self.lib_items):
                    pf.append(self.lib_items[idx].get("cover"))
        self.tex_covers.prioritize(pf)

    def _draw_library(self, t):
        # Hairline under header
        fill_rect(self.ren, 28, 94, WIN_W - 56, 1, COL_DIVIDER)

        if not self.lib_rows:
            self.text.draw("当前筛选条件下没有游戏", WIN_W // 2, 320, 24, COL_SUBTEXT, align="center")
            self.text.draw("按 Y 键打开筛选器切换条件", WIN_W // 2, 360, 18, COL_CYAN, align="center")
            return

        if self.lib_zoom == CAROUSEL_ZOOM:
            self._draw_carousel(t)
            return
        if self.lib_zoom == LIST_ZOOM:
            self._draw_library_list(t)
            return

        z = LIB_ZOOM_LEVELS[self.lib_zoom]
        row_stride = z["row_h"] + z["gap_y"]
        view_h = LIB_BOT_Y - LIB_TOP_Y
        target_y, max_y = self._grid_scroll(z)
        self.lib_cam_y = lerp(self.lib_cam_y, target_y, 0.24 if self.motion else 1.0)

        # Clip viewport
        clip = SDL_Rect(0, LIB_TOP_Y, WIN_W, view_h)
        SDL.SDL_RenderSetClipRect(self.ren, ctypes.byref(clip))

        sel_draw = None
        first_row = max(0, int(self.lib_cam_y // row_stride) - 1)
        last_row = min(len(self.lib_rows) - 1, int((self.lib_cam_y + view_h) // row_stride) + 1)

        for r_idx in range(first_row, last_row + 1):
            ry = LIB_TOP_Y + 12 + r_idx * row_stride - self.lib_cam_y
            for c_idx, cell in enumerate(self.lib_rows[r_idx]):
                cy = ry + (z['row_h'] - cell['h']) // 2
                is_sel = (r_idx == self.lib_row and c_idx == self.lib_col and self.view == "library")
                if is_sel:
                    sel_draw = (cell, cy)
                    continue
                self._draw_game_card(cell["game"], cell["x"], cy, cell["w"], cell["h"], False, t, sync_cover=False)

        if sel_draw:
            cell, ry = sel_draw
            sc = 1.04
            nw, nh = int(cell["w"] * sc), int(cell["h"] * sc)
            nx = int(cell["x"] - (nw - cell["w"]) / 2)
            ny = int(ry - (nh - cell["h"]) / 2)
            self._draw_game_card(cell["game"], nx, ny, nw, nh, True, t, sync_cover=False)

        SDL.SDL_RenderSetClipRect(self.ren, None)

        # Async cover priority expands radially outward from the focused cell
        cur_cell = self.lib_rows[self.lib_row][self.lib_col]
        cur_cx = cur_cell.get("cx", 0)
        r_lo = max(0, min(first_row, self.lib_row) - 2)
        r_hi = min(len(self.lib_rows) - 1, max(last_row, self.lib_row) + 2)
        cand = []
        for r_idx in range(r_lo, r_hi + 1):
            dr = (r_idx - self.lib_row) * row_stride
            for c_idx, cell in enumerate(self.lib_rows[r_idx]):
                if r_idx == self.lib_row and c_idx == self.lib_col:
                    d2 = 0.0
                else:
                    dx = cell.get("cx", 0) - cur_cx
                    d2 = dr * dr + dx * dx
                cand.append((d2, r_idx, c_idx, cell["game"].get("cover")))
        cand.sort(key=lambda x: (x[0], x[1], x[2]))
        self.tex_covers.prioritize([item[3] for item in cand[:96]])

        # Subtle scrollbar on right edge
        if max_y > 0:
            sb_h = max(36, int(view_h * view_h / (max_y + view_h)))
            sb_y = LIB_TOP_Y + int((view_h - sb_h) * (self.lib_cam_y / max_y))
            fill_rect(self.ren, WIN_W - 10, sb_y, 4, sb_h, (96, 102, 114))

        # Keep the caption outside the scrolling viewport.
        focused = self.lib_rows[self.lib_row][self.lib_col]["game"]
        self._draw_game_title(focused, WIN_W // 2, FOOTER_Y - 24, 20, COL_CYAN,
                              align="center", valign="center", max_w=WIN_W - 80)

    def _draw_filter_drawer(self, t):
        # Dim background
        fill_rect(self.ren, 0, 0, WIN_W, WIN_H, (0, 0, 0), alpha=155)
        pw = 410
        px = WIN_W - pw
        fill_rect(self.ren, px, 0, pw, FOOTER_Y, COL_PANEL)
        fill_rect(self.ren, px, 0, 2, FOOTER_Y, (64, 70, 82))

        self.text.draw("筛选与排序", px + 26, 24, 26, COL_TEXT)
        fill_rect(self.ren, px + 24, 68, pw - 48, 1, COL_DIVIDER)

        list_y0 = 78
        list_h = FOOTER_Y - list_y0 - 10
        row_h = 46
        target_y = self.filter_idx * row_h - list_h * 0.42
        max_y = max(0, len(self.filter_entries) * row_h - list_h + 12)
        self.filter_cam_y = lerp(self.filter_cam_y, clamp(target_y, 0, max_y), 0.25 if self.motion else 1.0)

        clip = SDL_Rect(px + 6, list_y0, pw - 12, list_h)
        SDL.SDL_RenderSetClipRect(self.ren, ctypes.byref(clip))

        for i, ent in enumerate(self.filter_entries):
            ey = list_y0 + i * row_h - self.filter_cam_y
            if ey + row_h < list_y0 or ey > list_y0 + list_h:
                continue
            kind = ent[0]
            if kind == "header":
                self.text.draw(ent[1], px + 26, ey + 14, 16, COL_SUBTEXT)
                continue
            val, label, cnt, icon_p = ent[1], ent[2], ent[3], ent[4]
            is_sel = (i == self.filter_idx)
            is_active = (
                (kind == "mode" and self.filter_mode == val) or
                (kind == "sort" and self.sort_mode == val) or
                (kind == "sys" and self.filter_sys == val)
            )
            if is_sel:
                fill_rect(self.ren, px + 18, ey + 3, pw - 36, row_h - 6, COL_SURFACE_HI)
                col, _ = switch_pulse_color(t)
                # Signature Nintendo Switch left cyan vertical accent bar + crisp border
                fill_rect(self.ren, px + 18, ey + 7, 4, row_h - 14, col)
                draw_rect(self.ren, px + 18, ey + 3, pw - 36, row_h - 6, col, thick=2)

            tx = px + 34
            if icon_p:
                ic = self.tex_icons.get(icon_p)
                if ic:
                    r = SDL_Rect(px + 30, int(ey + 9), 28, 28)
                    SDL.SDL_RenderCopy(self.ren, ic[0], None, ctypes.byref(r))
                    tx = px + 68

            tcol = COL_CYAN if is_active else COL_TEXT
            prefix = "✓ " if is_active else ""
            self.text.draw(prefix + label, tx, ey + row_h // 2 - 2, 19, tcol, valign="center", max_w=236)
            if cnt is not None:
                self.text.draw(str(cnt), WIN_W - 34, ey + row_h // 2 - 2, 16, COL_SUBTEXT, align="right", valign="center")

        SDL.SDL_RenderSetClipRect(self.ren, None)

    def _draw_settings(self, t):
        fill_rect(self.ren, 28, 94, WIN_W - 56, 1, COL_DIVIDER)
        div_x = 212
        fill_rect(self.ren, div_x, 100, 1, FOOTER_Y - 120, COL_DIVIDER)
        if not self.section_names:
            self.text.draw('没有可显示的设置', WIN_W // 2, 320, 24, COL_SUBTEXT, align='center')
            return

        # Categories: browse with the D-pad; the active category stays visible.
        n_cats = len(self.section_names)
        visible_cats = 10
        cat_start = max(0, min(self.set_cat - visible_cats // 2, n_cats - visible_cats)) if n_cats > visible_cats else 0
        for i in range(cat_start, min(n_cats, cat_start + visible_cats)):
            cy = 106 + (i - cat_start) * 50
            current = i == self.set_cat
            focused = current and self.set_pane == 'cats'
            if focused:
                fill_rect(self.ren, 24, cy, div_x - 42, 44, COL_SURFACE_HI)
                col, _ = switch_pulse_color(t)
                fill_rect(self.ren, 24, cy + 7, 4, 30, col)
                draw_rect(self.ren, 24, cy, div_x - 42, 44, col, thick=2)
            elif current:
                fill_rect(self.ren, 24, cy + 10, 4, 24, COL_CYAN)
            cat_name = self.section_names[i]
            self.text.draw(cat_name, 38, cy + 21, 16 if cat_name == 'CubeSwitch 专用' else 19,
                           COL_CYAN if current else COL_TEXT, valign='center', max_w=div_x - 78)
        if n_cats > visible_cats:
            fill_rect(self.ren, 199, 106, 2, 500, (58, 58, 58))
            thumb_h = max(24, 500 * visible_cats // n_cats)
            thumb_y = 106 + (500 - thumb_h) * cat_start // max(1, n_cats - visible_cats)
            fill_rect(self.ren, 199, thumb_y, 2, thumb_h, (180, 180, 180))

        rows = self._rows()
        rx, rw = 244, 446
        top, bottom = 104, 604
        area = bottom - top
        editing = self.editor
        selected_row = editing['row'] if editing else rows[min(self.set_item, len(rows) - 1)]
        selected = next((i for i, row in enumerate(rows) if row[0] == selected_row[0]), 0)
        # Section captions and options share one scrollable list, as in muOS.
        heights = [34 if row[3] == 'header' else 52 for row in rows]
        prefix = [0]
        for h in heights:
            prefix.append(prefix[-1] + h)
        total = prefix[-1]
        scroll = clamp(prefix[selected] - (area - heights[selected]) // 2, 0, max(0, total - area))
        frame_tex = self.tex_icons.get(self._icon_path('ui_focus_frame.png'))
        clip = SDL_Rect(0, top, WIN_W, area)
        SDL.SDL_RenderSetClipRect(self.ren, ctypes.byref(clip))

        for i, row in enumerate(rows):
            y = top + prefix[i] - scroll
            row_h = heights[i]
            if y + row_h <= top or y >= bottom:
                continue
            key, label = row[0], row[1]
            effect = row[3]
            if effect == 'header':
                self.text.draw(label, rx + 2, y + 18, 17, COL_SUBTEXT, valign='center', max_w=rw - 8)
                continue
            iy = y
            is_browse = i == selected and self.set_pane == 'items'
            is_edit = is_browse and editing is not None
            if is_edit:
                fill_rect(self.ren, rx - 10, iy + 3, rw + 12, row_h - 6, COL_SURFACE_HI)
                draw_switch_focus_rect(self.ren, rx - 8, iy + 4, rw + 8, row_h - 8, t, frame_tex)
                shown = editing['options'][editing['index']][1]
                value_text = '‹  ' + shown + '  ›'
                vcol = COL_CYAN
                lcol = COL_CYAN
            else:
                if is_browse:
                    fill_rect(self.ren, rx - 10, iy + 3, rw + 12, row_h - 6, COL_SURFACE)
                    vcol = COL_TEXT
                    lcol = COL_TEXT
                else:
                    fill_rect(self.ren, rx, iy + row_h - 1, rw, 1, (57, 57, 57))
                    vcol = COL_SUBTEXT if effect in ('info', 'action') else COL_TEXT
                    lcol = (224, 224, 224)
                if effect == 'action' and is_browse:
                    vcol = COL_CYAN
                value_text = self._format(row, self.setting_values.get(key, ''))
            vw, _ = self.text.draw(value_text, rx + rw - 8, iy + row_h // 2, 19, vcol,
                                   align='right', valign='center', max_w=230)
            self.text.draw(label, rx + 10, iy + row_h // 2, 20, lcol, valign='center',
                           max_w=max(80, rw - 30 - vw))
        SDL.SDL_RenderSetClipRect(self.ren, None)

        if total > area:
            fill_rect(self.ren, 711, top, 2, area, (55, 55, 55))
            thumb_h = max(22, area * area // total)
            thumb_y = top + int((area - thumb_h) * scroll / max(1, total - area))
            fill_rect(self.ren, 711, thumb_y, 2, thumb_h, (180, 180, 180))

        notice = ''
        ncol = COL_SUBTEXT
        if self.pending:
            notice = '正在处理，请稍候…'
            ncol = COL_CYAN
        elif self.notice and time.monotonic() < self.notice_until:
            notice = self.notice
            ncol = COL_TEXT
        elif editing:
            changed = editing['options'][editing['index']][0] != editing['raw']
            notice = '尚未应用 · 原值 ' + self._format(editing['row'], editing['raw']) if changed else self._note(editing['row'])
        else:
            notice = self._note(rows[selected])
        if notice:
            self.text.draw(notice, rx + 4, 616, 18, ncol, valign='center', max_w=rw - 4)

        if self.dialog:
            fill_rect(self.ren, 0, 0, WIN_W, WIN_H, (0, 0, 0), alpha=175)
            mw, mh = 450, 226
            mx, my = (WIN_W - mw) // 2, 232
            fill_rect(self.ren, mx, my, mw, mh, COL_PANEL)
            draw_rect(self.ren, mx, my, mw, mh, (92, 96, 104), thick=2)
            title, detail, _ = self.dialog
            self.text.draw(title, mx + 28, my + 36, 23, COL_TEXT, valign='center', max_w=mw - 56)
            fill_rect(self.ren, mx + 24, my + 66, mw - 48, 1, COL_DIVIDER)
            def lines_of(text, width, limit=3):
                result, rest = [], text
                for _ in range(limit):
                    if not rest:
                        break
                    lo, hi = 1, len(rest)
                    while lo < hi:
                        mid = (lo + hi + 1) // 2
                        item = self.text.get(rest[:mid], 19, COL_SUBTEXT)
                        if item and item[1] <= width:
                            lo = mid
                        else:
                            hi = mid - 1
                    if lo == len(rest) or _ == limit - 1:
                        if lo < len(rest):
                            while lo > 1 and (self.text.get(rest[:lo] + '…', 19, COL_SUBTEXT) or (0, 0, 0))[1] > width:
                                lo -= 1
                            result.append(rest[:lo] + '…')
                        else:
                            result.append(rest)
                        break
                    result.append(rest[:lo])
                    rest = rest[lo:]
                return result
            for i, line in enumerate(lines_of(detail, mw - 64)):
                self.text.draw(line, mx + 32, my + 94 + i * 27, 19, COL_SUBTEXT, valign='center', max_w=mw - 64)
            self.text.draw('取消', int(mx + mw * 0.34), my + mh - 31, 20, COL_SUBTEXT, align='center', valign='center')
            self.text.draw('确认', int(mx + mw * 0.68), my + mh - 31, 20, COL_CYAN, align='center', valign='center')
            fill_rect(self.ren, int(mx + mw * 0.68) - 24, my + mh - 12, 48, 3, COL_CYAN)

    def _draw_apps(self, t):
        fill_rect(self.ren, 28, 94, WIN_W - 56, 1, COL_DIVIDER)
        n = len(self.apps_list)
        if not n:
            self.text.draw('未发现应用程序', WIN_W // 2, 320, 24, COL_TEXT, align='center')
            return
        rows = (n + APP_COLS - 1) // APP_COLS
        row = self.app_idx // APP_COLS
        self.app_first_row = clamp(self.app_first_row, max(0, row - APP_ROWS + 1),
                                   min(row, max(0, rows - APP_ROWS)))
        start = self.app_first_row * APP_COLS
        frame = self.tex_icons.get(self._icon_path('ui_focus_frame.png'))
        for i in range(start, min(n, start + APP_COLS * APP_ROWS)):
            r, c = divmod(i - start, APP_COLS)
            x, y = 40 + 220*c, 118 + 160*r
            app = self.apps_list[i]
            selected = i == self.app_idx
            fill_rect(self.ren, x, y, 200, 140, COL_SURFACE_HI if selected else COL_SURFACE)
            icon = self.tex_icons.get(self._icon_path(app['icon']))
            if icon:
                rect = SDL_Rect(x + 64, y + 16, 72, 72)
                SDL.SDL_RenderCopy(self.ren, icon[0], None, ctypes.byref(rect))
            self.text.draw(app['label'], x+100, y+109, 20, COL_CYAN if selected else COL_TEXT,
                           align='center', valign='center', max_w=180)
            if selected:
                draw_switch_focus_rect(self.ren, x, y, 200, 140, t, frame)
        if rows > APP_ROWS:
            track = 460
            height = max(16, track * APP_ROWS // rows)
            y = 118 + (track-height) * self.app_first_row // (rows-APP_ROWS)
            fill_rect(self.ren, 698, y, 3, height, COL_SUBTEXT)
        self.text.draw(self.apps_list[self.app_idx]['desc'], WIN_W//2, 613, 19, COL_SUBTEXT,
                       align='center', valign='center', max_w=WIN_W-80)

    def _poll_volume_hud(self):
        vp = "/run/muos/cubeswitch_vol"
        if os.path.exists(vp):
            try:
                mt = os.path.getmtime(vp)
                if mt != self.vol_mtime:
                    self.vol_mtime = mt
                    self.vol_pct, self.vol_muted = read_volume_state()
                    self.vol_show_until = time.monotonic() + 1.8
                    self._needs_draw = True
            except Exception:
                pass

    def _draw_volume_hud(self):
        # Top-left volume overlay, aligned to the center of the status bar.
        now = time.monotonic()
        rem = self.vol_show_until - now
        if rem <= 0:
            return
        alpha_f = min(1.0, rem / 0.25)
        a_byte = int(255 * alpha_f)

        px, py, pw, ph = 24, HEADER_CY - 25, 276, 50
        pill = self.tex_icons.get(self._icon_path("ui_vol_pill.png"))
        if pill:
            SDL.SDL_SetTextureAlphaMod(pill[0], a_byte)
            r = SDL_Rect(px, py, pw, ph)
            SDL.SDL_RenderCopy(self.ren, pill[0], None, ctypes.byref(r))
            SDL.SDL_SetTextureAlphaMod(pill[0], 255)
        else:
            fill_rect(self.ren, px, py, pw, ph, (28, 28, 30), alpha=int(242 * alpha_f))

        muted = self.vol_muted or self.vol_pct == 0
        sp = self.tex_icons.get(self._icon_path("ui_vol_mute.png" if muted else "ui_vol_on.png"))
        if sp:
            SDL.SDL_SetTextureAlphaMod(sp[0], a_byte)
            r = SDL_Rect(px + 16, py + (ph - 24) // 2, 24, 24)
            SDL.SDL_RenderCopy(self.ren, sp[0], None, ctypes.byref(r))
            SDL.SDL_SetTextureAlphaMod(sp[0], 255)

        # Continuous smooth horizontal bar (real Switch style)
        bx = px + 54
        bw = pw - 74
        bh = 6
        by = py + (ph - bh) // 2
        fill_rect(self.ren, bx, by, bw, bh, (78, 80, 86), alpha=a_byte)
        fill_w = 0 if muted else int(round(bw * clamp(self.vol_pct, 0, 100) / 100.0))
        if fill_w > 0:
            fill_rect(self.ren, bx, by, fill_w, bh, (248, 250, 255), alpha=a_byte)
        # Subtle crisp white knob at current level
        kx = bx + fill_w
        fill_circle(self.ren, kx, py + ph // 2, 6, (248, 250, 255) if not muted else (140, 144, 150), alpha=a_byte)

    def _draw_quick_menu(self, t):
        fill_rect(self.ren, 0, 0, WIN_W, WIN_H, (0, 0, 0), alpha=165)
        mw, mh = 484, 460
        mx, my = (WIN_W - mw) // 2, (WIN_H - mh) // 2
        fill_rect(self.ren, mx, my, mw, mh, (37, 37, 40))
        draw_rect(self.ren, mx, my, mw, mh, (82, 84, 92), thick=1)
        self.text.draw("快捷菜单", mx + 30, my + 36, 26, COL_TEXT, valign="center")
        fill_rect(self.ren, mx + 24, my + 64, mw - 48, 1, COL_DIVIDER)
        frame_tex = self.tex_icons.get(self._icon_path("ui_focus_frame.png"))

        def slider(y, label, value, percent, selected):
            if selected:
                fill_rect(self.ren, mx + 18, y, mw - 36, 86, COL_SURFACE_HI)
                draw_switch_focus_rect(self.ren, mx + 22, y + 3, mw - 44, 80, t, frame_tex)
            col = COL_CYAN if selected else COL_TEXT
            self.text.draw(label, mx + 40, y + 26, 20, col, valign="center")
            self.text.draw(value, mx + mw - 40, y + 26, 20, col, align="right", valign="center")
            bx, by, bw, bh = mx + 42, y + 59, mw - 84, 7
            fill_rect(self.ren, bx, by, bw, bh, (82, 84, 90))
            fill_w = int(round(bw * clamp(percent, 0, 100) / 100.0))
            if fill_w > 0:
                fill_rect(self.ren, bx, by, fill_w, bh, col)
            fill_circle(self.ren, bx + fill_w, by + bh // 2, 6, col)

        def action(y, label, selected):
            if selected:
                fill_rect(self.ren, mx + 18, y, mw - 36, 48, COL_SURFACE_HI)
                draw_switch_focus_rect(self.ren, mx + 22, y + 3, mw - 44, 42, t, frame_tex)
            self.text.draw(label, mx + 40, y + 24, 21, COL_CYAN if selected else COL_TEXT, valign="center")

        muted = self.vol_muted or self.vol_pct == 0
        slider(my + 76, "音量", "静音" if muted else f"{clamp(self.vol_pct, 0, 100)}%", 0 if muted else self.vol_pct, self.quick_idx == 0)
        slider(my + 170, "亮度", f"{clamp(self.bright_pct, 0, 100)}%", self.bright_pct, self.quick_idx == 1)
        action(my + 266, "休眠", self.quick_idx == 2)
        action(my + 322, "关机", self.quick_idx == 3)
        action(my + 378, "重新启动", self.quick_idx == 4)

        if self.quick_confirm:
            fill_rect(self.ren, 0, 0, WIN_W, WIN_H, (0, 0, 0), alpha=155)
            cw, ch = 420, 208
            cx, cy = (WIN_W - cw) // 2, 244
            fill_rect(self.ren, cx, cy, cw, ch, COL_PANEL)
            draw_rect(self.ren, cx, cy, cw, ch, (92, 96, 104), thick=2)
            shutdown = self.quick_confirm == "shutdown"
            self.text.draw("确认关机？" if shutdown else "确认重新启动？", cx + 28, cy + 36, 23, COL_TEXT, valign="center")
            fill_rect(self.ren, cx + 24, cy + 66, cw - 48, 1, COL_DIVIDER)
            self.text.draw("掌机将安全关闭电源" if shutdown else "掌机将重新启动", cx + 32, cy + 108, 19, COL_SUBTEXT, valign="center")
            self.text.draw("取消", int(cx + cw * 0.34), cy + ch - 31, 20, COL_SUBTEXT, align="center", valign="center")
            self.text.draw("确认", int(cx + cw * 0.68), cy + ch - 31, 20, COL_CYAN, align="center", valign="center")
            fill_rect(self.ren, int(cx + cw * 0.68) - 24, cy + ch - 12, 48, 3, COL_CYAN)

    def _draw_power_modal(self, t):
        fill_rect(self.ren, 0, 0, WIN_W, WIN_H, (0, 0, 0), alpha=170)
        mw, mh = 450, 370
        mx, my = (WIN_W - mw) // 2, (WIN_H - mh) // 2 - 16
        fill_rect(self.ren, mx, my, mw, mh, COL_PANEL)
        draw_rect(self.ren, mx, my, mw, mh, (72, 78, 90), thick=2)
        self.text.draw("电源选项", mx + 28, my + 24, 26, COL_TEXT)
        fill_rect(self.ren, mx + 24, my + 66, mw - 48, 1, COL_DIVIDER)

        for i, (_, title) in enumerate(self.power_items):
            iy = my + 82 + i * 66
            is_sel = (i == self.power_idx)
            if is_sel:
                fill_rect(self.ren, mx + 22, iy, mw - 44, 56, COL_SURFACE_HI)
                frame_tex = self.tex_icons.get(self._icon_path("ui_focus_frame.png"))
                draw_switch_focus_rect(self.ren, mx + 26, iy + 4, mw - 52, 48, t, frame_tex)
            self.text.draw(title, mx + 44, iy + 28, 22, COL_CYAN if is_sel else COL_TEXT, valign="center")

    def _continuous_ui(self, now):
        if self.held_act is not None or self.launch_a_down:
            return True
        if now < self._active_until:
            return True
        if now < self.vol_show_until:
            return True
        if self.notice and now < self.notice_until:
            return True
        if getattr(self, 'pending', None):
            return True
        if self.tex_covers.has_ready():
            return True
        return False

    def run(self):
        t0 = time.monotonic()
        self._t0 = t0
        IDLE_WAIT_MS = 16
        last_idle_check = 0.0
        warmup_frames = 4
        while self.running:
            now = time.monotonic()
            if self.vol_show_until and now >= self.vol_show_until:
                self.vol_show_until = 0.0
                self._needs_draw = True
            if self.notice and now >= self.notice_until:
                self.notice = ''
                self._needs_draw = True
            self._flush_filter_memory()
            active = self._continuous_ui(now)
            if self._needs_draw or active or warmup_frames > 0:
                frame_start = time.monotonic()
                had_event = self._poll_events(0)
                if not self.running:
                    break
                if had_event:
                    self._needs_draw = True
                if not self.quick_open:
                    self._poll_volume_hud()
                if self._tick_settings():
                    self._needs_draw = True
                self.tex_covers.flush_uploads(max_uploads=6, budget_ms=5.0)
                t = time.monotonic() - t0

                SDL.SDL_SetRenderDrawColor(self.ren, COL_BG[0], COL_BG[1], COL_BG[2], 255)
                SDL.SDL_RenderClear(self.ren)

                self._draw_header()
                if self.view == "home":
                    self._draw_home(t)
                    if self.quick_open:
                        self._draw_quick_menu(t)
                elif self.view in ("library", "filter"):
                    self._draw_library(t)
                    if self.view == "filter":
                        self._draw_filter_drawer(t)
                elif self.view == "settings":
                    self._draw_settings(t)
                elif self.view == "apps":
                    self._draw_apps(t)
                elif self.view == "power":
                    self._draw_home(t)
                    self._draw_power_modal(t)
                self._draw_footer()
                if not self.quick_open:
                    self._draw_volume_hud()

                SDL.SDL_RenderPresent(self.ren)
                if warmup_frames > 0:
                    warmup_frames -= 1
                if not self._post_first_done:
                    self._post_first_done = True
                    self._init_input()
                    self._load_sounds()
                self._needs_draw = False
                if self._continuous_ui(time.monotonic()) or warmup_frames > 0:
                    remaining = int(1000 * (1/60 - (time.monotonic() - frame_start)))
                    if remaining > 0:
                        SDL.SDL_Delay(remaining)
            else:
                self._poll_events(IDLE_WAIT_MS)
                if not self.running:
                    break
                if self._needs_draw or self._continuous_ui(time.monotonic()):
                    continue
                now = time.monotonic()
                if now - last_idle_check < 0.1:
                    continue
                last_idle_check = now
                if not self.quick_open:
                    self._poll_volume_hud()
                if self._tick_settings():
                    self._needs_draw = True
                if self._refresh_status(now):
                    self._needs_draw = True
                if self._clock() != self._last_clock:
                    self._needs_draw = True

        self._flush_filter_memory(force=True)
        if self.exit_cmd:
            with open(CMD_OUT, "w", encoding="utf-8") as f:
                f.write(self.exit_cmd + "\n")

        self.cleanup()

    def cleanup(self):
        self.tex_covers.clear()
        self.tex_icons.clear()
        self.text.clear()
        if MIX:
            for ch in self.sounds.values():
                MIX.Mix_FreeChunk(ch)
            MIX.Mix_CloseAudio()
        if self.ren:
            SDL.SDL_DestroyRenderer(self.ren)
        if self.win:
            SDL.SDL_DestroyWindow(self.win)
        TTF.TTF_Quit()
        IMG.IMG_Quit()
        SDL.SDL_Quit()


if __name__ == "__main__":
    CubeSwitchApp().run()
