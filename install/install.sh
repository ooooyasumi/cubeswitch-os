#!/bin/sh
# CubeSwitch OS installer for MustardOS (muOS 2606.0+)
#
# Run this script ON the handheld (over SSH or a local terminal):
#   sh install/install.sh
#
# It copies the CubeSwitch frontend and theme into the muOS partition and
# patches /opt/muos/script/mux/frontend.sh (backing it up first).

set -e

SRC_DIR="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
MUOS_ROOT="/mnt/mmc/MUOS"
CS_DIR="$MUOS_ROOT/cubeswitch"
THEME_SRC="$SRC_DIR/theme/CubeSwitch"
THEME_DST="$MUOS_ROOT/theme/CubeSwitch"
FRONTEND_SH="/opt/muos/script/mux/frontend.sh"
FRONTEND_BACKUP="$FRONTEND_SH.cubeswitch-original"
HOOK_SRC="$SRC_DIR/install/frontend.sh.cubeswitch"

if [ ! -d "$MUOS_ROOT" ]; then
  echo "ERROR: /mnt/mmc/MUOS not found. Copy this folder onto the SD card (first partition) and run on the handheld." >&2
  exit 1
fi

echo "[CubeSwitch] Installing frontend files to $CS_DIR ..."
mkdir -p "$CS_DIR"
cp -rf "$SRC_DIR/cubeswitch/." "$CS_DIR/"
chmod +x "$CS_DIR/launch_cubeswitch.sh"

echo "[CubeSwitch] Installing theme to $THEME_DST ..."
mkdir -p "$THEME_DST"
cp -rf "$THEME_SRC/." "$THEME_DST/"

printf '1' > "$CS_DIR/enabled"

if [ -f "$FRONTEND_SH" ] && [ -f "$HOOK_SRC" ]; then
  echo "[CubeSwitch] Backing up and patching $FRONTEND_SH ..."
  [ -f "$FRONTEND_BACKUP" ] || cp -f "$FRONTEND_SH" "$FRONTEND_BACKUP"
  cp -f "$HOOK_SRC" "$FRONTEND_SH"
  chmod 755 "$FRONTEND_SH"
fi

echo "[CubeSwitch] Syncing ..."
sync

echo "[CubeSwitch] Done. Reboot the handheld to start CubeSwitch."
