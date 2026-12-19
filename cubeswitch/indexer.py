#!/usr/bin/env python3
"""
Fast ROM + Cover + Aspect-Ratio Indexer for CubeSwitch OS.
Reads PNG/JPG dimensions directly from file headers (no full image decoding),
scanning thousands of ROMs in under a second.
"""
import json
import os
import struct
import time

ROM_EXTS = {
    ".chd", ".pbp", ".cue", ".iso", ".cso", ".bin", ".img",
    ".gba", ".gbc", ".gb", ".nds", ".nes", ".fds", ".smc", ".sfc", ".fig",
    ".md", ".gen", ".smd", ".32x", ".sms", ".gg", ".pce", ".sgx",
    ".ws", ".wsc", ".ngp", ".ngc", ".lnx", ".vb", ".a26", ".a52", ".a78",
    ".z64", ".n64", ".v64", ".cdi", ".gdi", ".zip", ".7z", ".p8", ".png",
    ".dsk", ".rom", ".mx1", ".mx2", ".adf", ".sh", ".pak", ".scummvm",
}

SKIP_DIRS = {
    "imgs", "images", "media", "bios", "apps", "easyrpg", "system",
    "__macosx", ".spotlight-v100", ".trashes",
}


def roms_newest_mtime_ns(roms_root="/mnt/mmc/ROMS", catalogue_root="/mnt/mmc/MUOS/info/catalogue"):
    """Newest mtime among the directories build_index() reads (cheap probe).

    A directory's mtime changes when entries are added, removed or renamed, so
    this detects new/removed ROMs and covers with a few dozen stat() calls
    instead of a full rescan.
    """
    newest = 0

    def bump(path):
        nonlocal newest
        try:
            t = os.stat(path).st_mtime_ns
        except OSError:
            return
        if t > newest:
            newest = t

    bump(roms_root)
    try:
        names = [e.name for e in os.scandir(roms_root)
                 if e.is_dir() and not e.name.startswith(".")
                 and e.name.lower() not in SKIP_DIRS]
    except OSError:
        names = []
    for name in names:
        sys_dir = os.path.join(roms_root, name)
        bump(sys_dir)
        bump(os.path.join(sys_dir, "Imgs"))
        bump(os.path.join(sys_dir, "imgs"))
        bump(os.path.join(sys_dir, "Images"))
        if catalogue_root:
            bump(os.path.join(catalogue_root, name, "box"))
    return newest


def library_is_stale(lib_path, roms_root="/mnt/mmc/ROMS",
                     catalogue_root="/mnt/mmc/MUOS/info/catalogue"):
    """True when any directory feeding the index changed after library.json."""
    try:
        lib_m = os.stat(lib_path).st_mtime_ns
    except OSError:
        return True
    return roms_newest_mtime_ns(roms_root, catalogue_root) > lib_m

# Preferred display order for platforms in Filter menu
PLATFORM_ORDER = [
    "PS", "GBA", "GBC", "GB", "SFC", "FC", "MD", "NDS",
    "FBNEO", "NEOGEO", "CPS1", "CPS2", "CPS3", "MAME", "VARCADE",
    "PICO", "N64", "DREAMCAST", "SATURN", "NAOMI", "ATOMISWAVE",
    "PCE", "PCECD", "MDCD", "SEGA32X", "WS", "GG", "SMS", "FDS",
    "GW", "VB", "NGP", "LYNX", "A2600", "DOS", "PORTS", "OPENBOR",
    "SCUMMVM", "MSX",
]

PLATFORM_LABELS = {
    "PS": "PS1",
    "GBA": "GBA",
    "GBC": "GBC",
    "GB": "GB",
    "SFC": "SFC",
    "FC": "FC",
    "MD": "MD",
    "NDS": "NDS",
    "FBNEO": "FBNEO 街机",
    "NEOGEO": "NEOGEO",
    "CPS1": "CPS1",
    "CPS2": "CPS2",
    "CPS3": "CPS3",
    "MAME": "MAME",
    "VARCADE": "竖版街机",
    "PICO": "PICO-8",
    "N64": "N64",
    "DREAMCAST": "Dreamcast",
    "SATURN": "土星 Saturn",
    "NAOMI": "NAOMI",
    "ATOMISWAVE": "Atomiswave",
    "PCE": "PCE",
    "PCECD": "PCE-CD",
    "MDCD": "MD-CD",
    "SEGA32X": "Sega 32X",
    "WS": "WonderSwan",
    "GG": "Game Gear",
    "SMS": "SMS",
    "FDS": "FC 磁碟机",
    "GW": "Game & Watch",
    "VB": "Virtual Boy",
    "NGP": "NGP",
    "LYNX": "Lynx",
    "A2600": "Atari 2600",
    "DOS": "DOS",
    "PORTS": "移植游戏",
    "OPENBOR": "OpenBOR",
    "SCUMMVM": "ScummVM",
    "MSX": "MSX",
}

DEFAULT_SEED_GAMES = []


def display_name(name):
    # 去掉单字符字母/数字索引前缀（如 "A 标题"、"4 标题"），其余保持不动
    import re as _re
    return _re.sub(r'^[A-Za-z0-9]\s+', '', name, count=1)


def read_image_size(path):
    """Read (w, h) directly from PNG or JPEG header without decoding pixels."""
    try:
        with open(path, "rb") as f:
            head = f.read(32)
            if len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n":
                w, h = struct.unpack(">II", head[16:24])
                if w > 0 and h > 0:
                    return w, h
            if head[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    b = f.read(1)
                    if not b:
                        break
                    if b != b"\xff":
                        continue
                    marker = f.read(1)
                    while marker == b"\xff":
                        marker = f.read(1)
                    if not marker:
                        break
                    m = marker[0]
                    if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        data = f.read(7)
                        if len(data) == 7:
                            h, w = struct.unpack(">HH", data[3:7])
                            if w > 0 and h > 0:
                                return w, h
                        break
                    seg_len_b = f.read(2)
                    if len(seg_len_b) < 2:
                        break
                    seg_len = struct.unpack(">H", seg_len_b)[0]
                    if seg_len < 2:
                        break
                    f.seek(seg_len - 2, 1)
    except Exception:
        pass
    return 0, 0


def collect_save_stems(save_root):
    stems = set()
    if not save_root or not os.path.isdir(save_root):
        return stems
    for root, _, files in os.walk(save_root):
        for fn in files:
            low = fn.lower()
            if low.endswith((".srm", ".sav", ".dsv", ".eep", ".mcd", ".mcr")):
                stems.add(os.path.splitext(fn)[0])
    return stems


def build_index(roms_root="/mnt/mmc/ROMS", save_root="/mnt/mmc/MUOS/save/file",
                catalogue_root="/mnt/mmc/MUOS/info/catalogue",
                out_path="/mnt/mmc/MUOS/cubeswitch/library.json",
                state_path="/mnt/mmc/MUOS/cubeswitch/state.json"):
    t0 = time.time()
    save_stems = collect_save_stems(save_root)
    games = []
    sys_counts = {}

    if not os.path.isdir(roms_root):
        return {"games": [], "systems": []}

    for sys_name in sorted(os.listdir(roms_root)):
        sys_dir = os.path.join(roms_root, sys_name)
        if not os.path.isdir(sys_dir):
            continue
        if sys_name.lower() in SKIP_DIRS or sys_name.startswith("."):
            continue

        # Build cover map for this system (Imgs / imgs / Scrappy catalogue)
        cover_map = {}
        for img_sub in ("Imgs", "imgs", "Images"):
            idir = os.path.join(sys_dir, img_sub)
            if os.path.isdir(idir):
                for fn in os.listdir(idir):
                    if fn.startswith("."):
                        continue
                    ext = os.path.splitext(fn)[1].lower()
                    if ext in (".png", ".jpg", ".jpeg"):
                        stem = os.path.splitext(fn)[0]
                        cover_map[stem] = os.path.join(idir, fn)

        # Also check muOS Scrappy catalogue boxart if present
        if catalogue_root and os.path.isdir(catalogue_root):
            box_dir = os.path.join(catalogue_root, sys_name, "box")
            if os.path.isdir(box_dir):
                for fn in os.listdir(box_dir):
                    if fn.startswith("."):
                        continue
                    ext = os.path.splitext(fn)[1].lower()
                    if ext in (".png", ".jpg", ".jpeg"):
                        stem = os.path.splitext(fn)[0]
                        cover_map[stem] = os.path.join(box_dir, fn)

        # Scan top-level ROM files in sys_dir
        count = 0
        for fn in sorted(os.listdir(sys_dir)):
            if fn.startswith(".") or fn.startswith("._"):
                continue
            full = os.path.join(sys_dir, fn)
            if not os.path.isfile(full):
                continue
            stem, ext = os.path.splitext(fn)
            ext_l = ext.lower()
            # PICO-8 uses .p8.png carts; other systems should ignore .png/.jpg
            if ext_l == ".png" and sys_name.upper() != "PICO":
                continue
            if ext_l not in ROM_EXTS:
                continue
            if ext_l in (".sav", ".srm", ".bios", ".txt", ".xml", ".cfg"):
                continue
            # Clean display name for PICO .p8.png, then strip single-char index prefix
            raw_disp = stem[:-3] if stem.lower().endswith(".p8") else stem
            disp = display_name(raw_disp)
            cover = cover_map.get(stem) or cover_map.get(raw_disp) or ""
            w, h = (read_image_size(cover) if cover else (0, 0))
            aspect = round(w / h, 3) if (w > 0 and h > 0) else 1.0
            games.append({
                "id": f"{sys_name}/{fn}",
                "name": disp,
                "file": fn,
                "path": full,
                "sys": sys_name,
                "cover": cover,
                "w": w,
                "h": h,
                "aspect": aspect,
                "has_save": (stem in save_stems or raw_disp in save_stems),
            })
            count += 1

        if count > 0:
            sys_counts[sys_name] = count

    # Order systems nicely
    ordered_sys = [s for s in PLATFORM_ORDER if s in sys_counts]
    for s in sorted(sys_counts):
        if s not in ordered_sys:
            ordered_sys.append(s)

    systems = [
        {"id": s, "label": PLATFORM_LABELS.get(s, s), "count": sys_counts[s]}
        for s in ordered_sys
    ]

    result = {
        "generated_at": int(time.time()),
        "total": len(games),
        "systems": systems,
        "games": games,
    }

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tmp_path = out_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False)
        f.flush()
        try:
            os.fsync(f.fileno())
        except OSError:
            pass
    os.replace(tmp_path, out_path)

    # Seed initial state.json if it doesn't exist yet
    if state_path and not os.path.exists(state_path):
        name_to_id = {}
        for g in games:
            if g["name"] not in name_to_id:
                name_to_id[g["name"]] = g["id"]
        recent = []
        favorites = []
        for seed in DEFAULT_SEED_GAMES:
            if seed in name_to_id:
                recent.append(name_to_id[seed])
                favorites.append(name_to_id[seed])
        # Pad recent up to 10 with covered games from PS/GBA/GBC/SFC
        for g in games:
            if len(recent) >= 10:
                break
            if g["cover"] and g["id"] not in recent and g["sys"] in ("PS", "GBA", "GBC", "SFC"):
                recent.append(g["id"])
        state = {"recent": recent, "favorites": favorites}
        with open(state_path, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    dt = time.time() - t0
    covered = sum(1 for g in games if g["cover"])
    print(f"Indexed {len(games)} games across {len(systems)} systems ({covered} with covers) in {dt:.2f}s")
    return result


if __name__ == "__main__":
    build_index()
