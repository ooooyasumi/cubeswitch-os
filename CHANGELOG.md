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
