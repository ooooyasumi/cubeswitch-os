# Changelog

<p>
  <strong>English</strong>
  &nbsp;|&nbsp;
  <a href="./CHANGELOG.zh-CN.md">简体中文</a>
  &nbsp;·&nbsp;
  <a href="./README.md">Back to README</a>
</p>

All notable changes to **CubeSwitch OS** are documented in this file.

---

## [Unreleased]

### Fixed
- After an abrupt power cut (hardware reset button) `state.json` could end up as a 0-byte file, losing favourites, recent games and CubeSwitch settings. State, home cache, filter memory and album metadata writes now fsync the temp file and its directory before replacing the target.

---

## [0.2.0] - 2026-12-19

### Added
- Album: automatically collects system screenshots from `/mnt/mmc/MUOS/screenshot/` and user media from `/mnt/mmc/MUOS/album/` (plus `video` / `videos` / `pictures`) — both images and videos. Screenshots are attributed to games by capture time; a circular top row filters by game (All / each game / Other), Y opens the media-type drawer (All / Images / Videos), and L1/R1 turn whole pages.
- Image viewer: Left/Right to switch images, A/X to toggle info, L2/R2 to zoom 1×–4×. Videos play fullscreen on loop through the system `mpv`, driven by a gamepad IPC helper (A pause, B exit, Left/Right ±5 s, L1/R1 ±10 s, X/Y mute); exiting returns to the album at the same item.
- Album deletion: X opens a confirmation dialog to delete the focused file; SELECT enters multi-select mode where A toggles selection, X deletes the selected files after confirmation, and B or SELECT exits. Deletion removes the file, its `album_meta.json` record, the cached video thumbnail and the texture cache entry.
- Automatic library refresh: every 30 s and whenever the library view is opened, a lightweight mtime probe checks the ROM/cover directories; only when they changed does a debounced background rescan run in a child process (never blocking the render thread), then the home screen and game list refresh while keeping the current selection. The footer shows "正在扫描新游戏…" during the scan and "已更新：N 个游戏" when it finishes.
- New SELECT button icon and album shortcut icon; `launch_cubeswitch.sh` gained a `MEDIA` branch for album video playback.

### Changed
- `indexer.py` now writes `library.json` atomically (temp file + fsync + `os.replace`) and adds the `roms_newest_mtime_ns()` / `library_is_stale()` lightweight change probes.
- The manual "rescan games & covers" action shares a mutex with the automatic refresh; triggering it during an automatic scan reports a short busy message instead of starting a second scan.
- `launch_cubeswitch.sh` now always `cd`s into the install directory and `BASE_DIR` falls back to `CUBESWITCH_DATA` when the assets directory is missing, fixing a cold-boot case (cwd `/`) where a same-named `cubeswitch.py` shadowed the package and made every icon disappear.

### Fixed
- Favourite badge is now a plain gold five-pointed star (no blue ring); the star on cover corners is larger, and favourited games show a star on the right side of the All Software list.
- Game launches now strictly follow the muOS "Save State Launch" setting (`visual/launch_swap`, the "启动项" option): short-press A vs hold A is detected with the native `repeat_delay` threshold, and `/tmp/ra_no_load` is set from the same 4-entry `launch_flag` table as the native frontend so Pickles passes `--fresh` and RetroArch disables `savestate_auto_load` only when the setting says not to load the save state.

---

## [0.1.0] - 2026-12-17


### Added
- Initial public release of CubeSwitch OS: a Switch-style 720×720 SDL2 frontend for MustardOS (muOS 2606.0+).
- Home screen with horizontal tile row, status bar (clock / Wi-Fi / battery with Switch-style charging lime fill and white bolt), bottom shortcut circles, and footer button hints.
- CubeSwitch settings entry via the top-left circular avatar (Up from game row + A): appearance & sound, library options, and about/switch-back actions.
- Full games library with four zoom levels (list + preview, dense grid, 3-column grid, horizontal cover strip), favourites (X), filter/sort drawer (Y), and paging with D-pad / shoulder buttons.
- Cursor-centred outward asynchronous cover decoding priority queue, background prefetch, GPU upload budget, TTF_SizeUTF8 truncation measurement, and debounced state saving for smooth high-speed paging.
- Native muOS settings launch/return integration through frontend.sh hook (B returns directly to CubeSwitch) plus a bundled CubeSwitch muOS theme (dark cyan scheme, vector grid icons, boot/charge logos, sounds).
- Clean installer script (`install/install.sh`) with automatic frontend.sh backup.
- Default generic user avatar for open-source distribution; sanitized device/game/library seed data.

### Fixed
- Warm-up frame rendering after game exit to avoid black screen until a key press.
- Safe-quit watcher race when entering native settings.
- Native launcher grid tiles showing icons with clean typography.
- Battery fill height matching the battery shell interior.
