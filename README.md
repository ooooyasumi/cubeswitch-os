# CubeSwitch OS

**A Nintendo Switch-inspired 720×720 SDL2 desktop frontend for MustardOS (muOS).**<br />
Built for Anbernic RG CubeXX-class handhelds running **muOS 2606.0 (Andromeda)**, CubeSwitch turns your muOS handheld into a responsive Switch-style console UI while keeping all games, saves, BIOS, favourites and settings intact.

<div align="center">

<img src="./install/cubeswitch-logo.png" alt="CubeSwitch OS" width="180" />

<p>
  <img src="https://img.shields.io/badge/Platform-MustardOS%20(muOS)%202606.0%2B-4EA94B?style=flat-square" alt="Platform" />
  <img src="https://img.shields.io/badge/Device-Anbernic%20RG%20CubeXX%20(H700)-6E63D6?style=flat-square" alt="Device" />
  <img src="https://img.shields.io/badge/Display-720x720-333333?style=flat-square" alt="Display" />
  <img src="https://img.shields.io/badge/Language-Python%203%20%2B%20SDL2-3776AB?style=flat-square&logo=python&logoColor=white" alt="Language" />
  <a href="https://github.com/ooooyasumi/cubeswitch-os/releases/latest"><img src="https://img.shields.io/badge/Release-v0.2.0-6E63D6?style=flat-square" alt="Release" /></a>
  <img src="https://img.shields.io/badge/License-MIT-2EA44F?style=flat-square" alt="License" />
</p>

<p><a href="https://github.com/ooooyasumi/cubeswitch-os/releases/latest">Download (v0.2.0)</a> &nbsp;·&nbsp; <a href="https://github.com/ooooyasumi/cubeswitch-os/releases">Releases</a></p>

<p>
  <strong>English</strong>
  &nbsp;|&nbsp;
  <a href="./README.zh-CN.md">简体中文</a>
</p>

<p>
  <a href="#features">Features</a>
  &nbsp;·&nbsp;
  <a href="#preview">Preview</a>
  &nbsp;·&nbsp;
  <a href="#ai-install-guide"><strong>🤖 AI Install Guide</strong></a>
  &nbsp;·&nbsp;
  <a href="#installation">Installation</a>
  &nbsp;·&nbsp;
  <a href="#notes--tips">Notes</a>
  &nbsp;·&nbsp;
  <a href="./CHANGELOG.md">Changelog</a>
</p>

</div>

---

> [!IMPORTANT]
> **Don't want to type commands?** Copy the [AI Install Prompt](#ai-install-guide) (plus this repo URL) to ChatGPT / Claude / Gemini and let it walk you through installation step by step. Manual steps are in [Installation](#installation).

## Preview

<table>
  <tr>
    <td align="center" width="50%">
      <img src="./docs/screenshots/home.png" alt="CubeSwitch Home" width="420" />
      <br />
      <sub>Home — real device capture: Switch-style tile row with real game covers, status bar (charging bolt), bottom shortcut circles</sub>
    </td>
    <td align="center" width="50%">
      <img src="./docs/screenshots/home-avatar.png" alt="Avatar focused" width="420" />
      <br />
      <sub>Top-left avatar focused (press Up + A) — entry to CubeSwitch settings</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="./docs/screenshots/library-grid.png" alt="All games grid" width="420" />
      <br />
      <sub>All Games — dense cover grid with async decode priority expanding from the cursor outward</sub>
    </td>
    <td align="center" width="50%">
      <img src="./docs/screenshots/library-carousel.png" alt="All games horizontal strip" width="420" />
      <br />
      <sub>All Games — horizontal cover strip / 3-column layout (L2/R2 zooms through 4 layouts)</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="./docs/screenshots/library-list.png" alt="All games list" width="420" />
      <br />
      <sub>All Games — list + cover preview (L1/R1 and Left/Right page)</sub>
    </td>
    <td align="center" width="50%">
      <img src="./docs/screenshots/cs-settings.png" alt="CubeSwitch settings" width="420" />
      <br />
      <sub>CubeSwitch Settings — CubeSwitch-only preferences opened from the top-left avatar</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="./docs/screenshots/home-sysconfig.png" alt="System settings shortcut" width="420" />
      <br />
      <sub>Bottom-bar gear "系统设置" selected — press A to leave CubeSwitch for native muOS settings</sub>
    </td>
    <td align="center" width="50%">
      <img src="./docs/screenshots/native-muconfig.png" alt="Native muOS muxconfig" width="420" />
      <br />
      <sub>Native muOS muxconfig (real system settings, not a CubeSwitch screen) skinned with the bundled CubeSwitch theme; press B to return to CubeSwitch</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="./docs/screenshots/album-grid.png" alt="Album grid" width="420" />
      <br />
      <sub>Album — system screenshots and user media collected automatically, game filter row on top, image/video thumbnail grid (L1/R1 page)</sub>
    </td>
    <td align="center" width="50%">
      <img src="./docs/screenshots/album-delete.png" alt="Album batch delete confirmation" width="420" />
      <br />
      <sub>Album deletion — X deletes one file after confirmation; SELECT multi-select then X deletes the selection after confirmation</sub>
    </td>
  </tr>
</table>

## Features

- **Switch-style UI** — 720×720 dark theme (#303030 background, #474747 focused surfaces, #36DAEE cyan accents), top status bar with clock/Wi-Fi/battery, floating game titles, horizontal tile row, circular shortcut buttons and footer button hints.
- **Fast native SDL2 frontend** — written in Python 3 using ctypes bindings to SDL2, SDL2_image, SDL2_ttf and SDL2_mixer; no heavy runtime dependencies.
- **Instant game launching via muOS Pickles** — launches any ROM through muOS's own loader (`core.cfg`), so existing cores, overlays, shaders and saves keep working.
- **All Games library with 4 zoom levels** — list + preview, dense grid, 3-column grid, and horizontal cover strip (L2/R2 to switch). Supports favourites (X), filter/sort drawer (Y), and debounced state persistence.
- **Album** — automatically collects system screenshots from `/mnt/mmc/MUOS/screenshot/` and user media from `/mnt/mmc/MUOS/album/` (plus `video` / `videos` / `pictures`): screenshots are attributed to games by capture time, a circular game filter row (All / each game / Other) sits on top, Y opens the media-type drawer, and L1/R1 turn whole pages. The image viewer supports Left/Right switching, A/X info and L2/R2 zoom; videos play fullscreen on loop through the system `mpv` (A pause, B exit, Left/Right ±5 s, L1/R1 ±10 s, X/Y mute). Deletion: X confirms and deletes one file; SELECT enters multi-select, A toggles, X deletes the selection after confirmation, and deletion removes metadata, cached thumbnails and texture cache entries.
- **Automatic library refresh** — every 30 s after start and whenever the library view is opened, a lightweight mtime probe checks the ROM/cover directories; only when they changed does a debounced background rescan run in a child process (never blocking rendering), then the home screen and list refresh while keeping the current selection, with a footer banner "正在扫描新游戏…" / "已更新：N 个游戏". `library.json` is written atomically (temp file + replace), and the manual "rescan games & covers" action remains available behind a shared mutex.
- **Smooth high-speed browsing** — covers are decoded asynchronously on a worker thread with a cursor-centred outward priority queue (`+1, -1, +2, -2, ...`, radial in grids). Fast paging (D-pad, L1/R1) never blocks the render thread, and covers already passed are dropped from the queue. Covers are prefetched around the cursor and uploaded to GPU within a per-frame budget; text truncation uses `TTF_SizeUTF8` to avoid throwaway textures.
- **Charging UI like Switch** — when charging, the battery fill turns bright lime-green and a slim white lightning bolt is shown to the right of the battery.
- **CubeSwitch settings via avatar** — press Up from the home game row to focus the top-left avatar, press A to open the CubeSwitch-only settings panel (this is a separate lightweight settings panel, not muOS's native settings):
  - **外观与音效**: UI sound toggle, volume, accent colour, motion, favourite badge, top Wi-Fi icon
  - **游戏库**: home game count (8/10/12), library layout, rescan games & covers
  - **关于与切换**: device/library info, open native muOS settings, return to original muOS desktop
- **Native muOS settings integration** — the bottom-bar gear ("系统设置") is NOT a CubeSwitch settings page: pressing A exits CubeSwitch and launches muOS's real native `muxconfig`; pressing B returns directly to CubeSwitch without being stuck in the default launcher. A bundled `CubeSwitch` muOS theme skins native settings (dark background, cyan focus bar, grid icons with no text overlap, matching boot/charge logos and sounds).
- **Quick Menu (M / Menu button)** — volume, brightness, sleep, reboot, shutdown, with confirmation dialogs.

## Requirements

| Item | Requirement |
|---|---|
| Handheld | Anbernic RG CubeXX (H700, 720×720, aarch64) or a muOS device with 720×720 display |
| System | **MustardOS (muOS) 2606.0 Andromeda** or newer (2606.0+ tested) |
| Storage | Factor SD card (first TF slot, `/mnt/mmc`) with muOS installed; spare space < 5 MB |
| Inputs | All standard muOS games; ROMs in `/mnt/mmc/ROMS/<SYSTEM>/` and covers in `Imgs/` or muOS Scrappy catalogue |
| Connection | Only for installation via SSH: handheld on same Wi-Fi network as PC/Mac, SSH enabled on muOS (default muOS SSH settings) |

> **What is NOT touched:** you do not need to reflash or modify ROMs, saves, BIOS, favourites or muOS cores. Only three things are added/changed:
> 1. `/mnt/mmc/MUOS/cubeswitch/` (new frontend folder)
> 2. `/mnt/mmc/MUOS/theme/CubeSwitch/` (optional theme, enabled via muOS theme setting or `SET_VAR_DURABLE`)
> 3. `/opt/muos/script/mux/frontend.sh` (patched with a CubeSwitch launch + return hook; original backed up as `frontend.sh.cubeswitch-original`)

## AI Install Guide (Recommended)

> [!TIP]
> **Easiest way to install: let an AI assistant guide you.** Copy the prompt block below together with the project URL into ChatGPT / Claude / Gemini. The AI will check your muOS version, help connect the handheld over SSH, run the one-shot installer, and give rollback steps if anything goes wrong.

Copy the block below to an AI assistant (ChatGPT/Claude/Gemini/etc.) together with this repository URL. The AI will walk you through installing CubeSwitch on a compatible muOS handheld.

```text
You are installing "CubeSwitch OS" on a MustardOS (muOS) handheld. Use this project as the source of truth:
https://github.com/ooooyasumi/cubeswitch-os

Goal: install the CubeSwitch SDL2 desktop frontend and the CubeSwitch muOS theme on the user's handheld (tested on Anbernic RG CubeXX, 720x720, muOS 2606.0 Andromeda, aarch64), without losing games, saves, BIOS, favourites or user settings.

Steps you must guide the user through:
1. Confirm their device runs muOS 2606.0+ and has ~5 MB free on /mnt/mmc.
2. Download/clone the repository from the URL above onto their PC/Mac.
3. Get the handheld onto the same Wi-Fi as the computer and find its IP address. SSH is normally root@<handheld-ip> on port 22; ask the user for their own SSH credentials if needed and never echo passwords.
4. Copy the repo's install/, cubeswitch/ and theme/ folders to /mnt/mmc/MUOS/cubeswitch-src/ on the handheld (via scp, SFTP, or by mounting the TF card).
5. SSH into the handheld and run: sh /mnt/mmc/MUOS/cubeswitch-src/install/install.sh
   - The script backs up /opt/muos/script/mux/frontend.sh to frontend.sh.cubeswitch-original, copies CubeSwitch to /mnt/mmc/MUOS/cubeswitch, copies theme/CubeSwitch to /mnt/mmc/MUOS/theme/CubeSwitch, writes enabled=1 and syncs.
6. Optionally activate the theme: run ". /opt/muos/script/var/config.sh && SET_VAR_DURABLE config theme/active CubeSwitch && sync" (or select CubeSwitch in muOS Settings → Theme).
7. Reboot the handheld. Verify CubeSwitch starts. Tell the user how to open CubeSwitch settings (Home → Up to top-left avatar → A), how to open native muOS settings (bottom bar gear → A) and how B returns to CubeSwitch, and how to switch back to stock muOS (Home → Power → Return to stock muOS desktop).
8. If anything goes wrong, guide the user to restore /opt/muos/script/mux/frontend.sh from frontend.sh.cubeswitch-original or remove /mnt/mmc/MUOS/cubeswitch/enabled, then reboot.

Important safety rules:
- Do not modify /opt/muos/frontend/muxfrontend (muOS checks its integrity).
- Back up frontend.sh before replacing it (the installer already does this).
- Do not delete or overwrite user ROMs, saves, BIOS or settings.
- CubeSwitch requires a 720x720 muOS device; warn the user if their resolution or muOS version differs.
```

Prefer manual installation? Jump to [Installation](#installation).

## Installation

### 1. Prepare the device
1. Make sure muOS **2606.0** is booted at least once and the handheld has network access (Wi-Fi) if you plan to install over SSH.
2. Enable SSH on the handheld via muOS Settings (usually under **Settings → Network / Connect → SSH** or by default on port 22 for user `root`).
3. Find the handheld's IP address, e.g. from the muOS status/network screen or your router's client list (example: `192.168.1.50`).

### 2. Copy the project to the handheld
Download or clone this repository, then copy the `cubeswitch/`, `theme/` and `install/` folders to the handheld. You can copy to `/mnt/mmc/MUOS/cubeswitch-src/` (any folder on the FAT32 first partition is fine):

```sh
# from your PC/Mac, with PROJECT_DIR pointing to this repo checkout
scp -r install cubeswitch theme root@<HANDHELD_IP>:/mnt/mmc/MUOS/cubeswitch-src/
```

> On the handheld, you can also mount the SD card on your computer and copy the folders into `/mnt/mmc/MUOS/cubeswitch-src/`.

### 3. Run the installer on the handheld
SSH into the handheld and run:

```sh
ssh root@<HANDHELD_IP>
sh /mnt/mmc/MUOS/cubeswitch-src/install/install.sh
```

The installer will:
- copy the frontend scripts, icons, sounds, and desktop entry to `/mnt/mmc/MUOS/cubeswitch/`;
- copy the theme to `/mnt/mmc/MUOS/theme/CubeSwitch/`;
- write `enabled=1` so the frontend hook launches CubeSwitch;
- back up `/opt/muos/script/mux/frontend.sh` to `frontend.sh.cubeswitch-original` and install the patched hook;
- run `sync`.

### 4. Activate the theme (recommended)
The installer does not force a theme change. To use the bundled dark cyan theme in muOS native menus, open **muOS Settings -> Theme** and select **CubeSwitch** (or set the active theme file `/opt/muos/config/theme/active` to `CubeSwitch` on the device). Keep muOS's usual Chinese font setting for correct CJK rendering.

### 5. Reboot and enjoy
Reboot the handheld (`reboot`). The patched `frontend.sh` launches CubeSwitch on the `launcher` action. On first run CubeSwitch scans `/mnt/mmc/ROMS` and builds `/mnt/mmc/MUOS/cubeswitch/library.json` (a large 4000+ game library may take about a minute for the first full scan). Afterwards just copy new ROMs to the top level of `ROMS/<SYSTEM>/`: the frontend detects the change within ~30 s and refreshes the list in the background; the manual "rescan games & covers" action in CubeSwitch Settings still works too.

## How to Use

### Controls
| Input | Action |
|---|---|
| D-Pad / Left Stick | Move between tiles / rows / items (hold for auto-repeat) |
| A | Launch game / confirm / open CubeSwitch Settings (when avatar is focused); in the album: view, play or tick |
| B | Back / cancel / return to CubeSwitch from muOS native settings |
| X | Toggle favourite in library and home; in the album: delete the focused file or the selected files |
| Y | Open filter & sort drawer; in the album: open the media-type drawer |
| SELECT | Enter / leave multi-select mode in the album (A toggles, X deletes the selection) |
| L1 / R1 | Page up/down in library (also Left/Right in list, Up/Down in carousel) |
| L2 / R2 | Zoom library layout |
| M / Menu | Open Quick Menu (volume, brightness, sleep, reboot, shutdown) |

### Opening CubeSwitch Settings
- On the Home screen, press **Up** on the game row to focus the top-left avatar (you will see a cyan breathing ring and "CubeSwitch 设置").
- Press **A** to open the CubeSwitch-only settings panel; press **B** to go back.

### Opening native muOS settings
- From Home bottom bar, select the gear icon (**系统设置**) and press **A**. CubeSwitch exits and launches `muxconfig`.
- Press **B** inside `muxconfig` to return directly to CubeSwitch.

### Switching back to the original muOS launcher
- From Home bottom bar, select **电源 → 切回原版桌面**. This removes `/mnt/mmc/MUOS/cubeswitch/enabled` and exits to the original muOS launcher.
- To re-enable CubeSwitch later, run `printf '1' > /mnt/mmc/MUOS/cubeswitch/enabled` (or use the **CubeSwitch** desktop entry added in the Applications menu) and reboot.

### Album
- Open it from the album icon in the Home bottom bar. It automatically collects system screenshots (`/mnt/mmc/MUOS/screenshot/`) and user media (`/mnt/mmc/MUOS/album/`, plus `video` / `videos` / `pictures`).
- Game filter row: press **Up** to focus it, then Left/Right or L1/R1 to pick a game ("All", "Other" or a specific game); press **Y** to open the media-type filter (All / Images / Videos) and **A** to apply.
- In the grid, **A** views an image or plays a video; **L1/R1** turn whole pages; **X** deletes the focused file (with confirmation); **SELECT** enters multi-select mode where **A** ticks / unticks, **X** deletes the selection (with confirmation), and **B** or **SELECT** exits.
- Image viewer: Left/Right switches images, **A/X** toggles the info overlay, **L2/R2** zooms; video playback: **A** pause, **B** exit, Left/Right ±5 s, L1/R1 ±10 s, X/Y mute.

## Uninstall / Restore
```sh
rm -rf /mnt/mmc/MUOS/cubeswitch
rm -rf /mnt/mmc/MUOS/theme/CubeSwitch
if [ -f /opt/muos/script/mux/frontend.sh.cubeswitch-original ]; then
  cp -f /opt/muos/script/mux/frontend.sh.cubeswitch-original /opt/muos/script/mux/frontend.sh
  chmod 755 /opt/muos/script/mux/frontend.sh
fi
# Optional: restore theme to MustardOS
. /opt/muos/script/var/config.sh
SET_VAR_DURABLE "config" "theme/active" "MustardOS"
sync
reboot
```

## Notes & Tips

- **Do NOT modify `/opt/muos/frontend/muxfrontend`** — muOS verifies its integrity. CubeSwitch never touches it; it only runs alongside via `frontend.sh`.
- **Keep backups**: the installer backs up `frontend.sh`; we also recommend backing up `/mnt/mmc/MUOS/` or your SD card before first install.
- **Saves & games**: launching goes through muOS Pickles, so existing per-game settings, overlays and save files are preserved. CubeSwitch does not delete or rewrite ROMs, BIOS or save data.
- **Covers**: CubeSwitch looks for covers in `ROMS/<SYSTEM>/Imgs|imgs|Images/` (stem-matched) and in the muOS Scrappy catalogue (`/mnt/mmc/MUOS/info/catalogue/<SYSTEM>/box/`). Games without covers show a console placeholder card.
- **Theme fallback**: `theme/CubeSwitch` intentionally reuses the system MustardOS glyph/icon set via muOS's fallback mechanism instead of duplicating 100+ MB of glyph data; it adds only the CubeSwitch scheme, grid icons, boot/charge logos, wallpapers and sounds.
- **Screen size**: designed for 720×720. Other resolutions may work but are not officially tested.
- **If CubeSwitch fails to start**: the patched `frontend.sh` falls back to `muxfrontend` automatically; you can also run `sh /mnt/mmc/MUOS/cubeswitch-src/install/install.sh` again after fixing copy issues or remove `/mnt/mmc/MUOS/cubeswitch/enabled` to return to stock launcher.
- **SSH/file transfer**: use a standard SCp/SFTP client or USB card reader; credentials are whatever your muOS SSH config uses (do not share your password).

## Project Structure

```text
.
├── cubeswitch/
│   ├── cubeswitch.py          # SDL2 Switch-style frontend (UI, input, async cover cache)
│   ├── settings_panel.py      # CubeSwitch-only settings panel (avatar menu)
│   ├── indexer.py             # Fast ROM/cover indexer
│   ├── launch_cubeswitch.sh   # Launcher hook: starts cubeswitch, handles LAUNCH/ACTION/APP/MEDIA/POWER
│   ├── album_mpv_input.py     # Album video: forwards gamepad input to the mpv IPC socket
│   ├── assets/
│   │   ├── icons/             # UI icons & system placeholders (default avatar included)
│   │   └── sounds/            # Tactile UI sounds
│   └── desktop_entry/CubeSwitch/  # muOS Applications entry to re-enable CubeSwitch
├── theme/CubeSwitch/          # muOS theme: dark global.ini, grid SVGs, boot/charge images, sounds
├── install/
│   ├── install.sh             # One-shot installer script (run on handheld)
│   ├── frontend.sh.cubeswitch # Patched /opt/muos/script/mux/frontend.sh
│   └── cubeswitch-logo.png    # Project icon
├── docs/screenshots/          # Real device screenshots (720x720)
├── VERSION                    # 0.2.0
├── CHANGELOG.md / CHANGELOG.zh-CN.md
└── README.md / README.zh-CN.md
```

## Development & Testing

CubeSwitch is pure Python 3 + ctypes and needs no build step. Syntax check:

```sh
python3 -m py_compile cubeswitch/cubeswitch.py cubeswitch/settings_panel.py cubeswitch/indexer.py cubeswitch/album_mpv_input.py
sh -n cubeswitch/launch_cubeswitch.sh
sh -n install/frontend.sh.cubeswitch
```

On the handheld itself, the runtime environment provides SDL2/SDL2_image/SDL2_ttf/SDL2_mixer and Python 3 (`/usr/bin/python3 -S -m cubeswitch` via `launch_cubeswitch.sh`). For a quick logic smoke test without display on any Linux/macOS host with SDL2 installed, you can import `cubeswitch` with `SDL_VIDEODRIVER=dummy` when the SDL libraries are available.

## Changelog

See [CHANGELOG.md](./CHANGELOG.md) ([Simplified Chinese](./CHANGELOG.zh-CN.md)) for version history.

## License

[MIT](./LICENSE) © CubeSwitch contributors. Nintendo Switch is a trademark of Nintendo; this project is an unofficial, fan-made UI and is not affiliated with or endorsed by Nintendo.
