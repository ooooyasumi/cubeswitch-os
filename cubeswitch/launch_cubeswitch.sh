#!/bin/sh
# CubeSwitch OS launcher hook for MustardOS (muOS 2606.0+)

CS_DIR="/mnt/mmc/MUOS/cubeswitch"
CMD_FILE="/tmp/cubeswitch_cmd"
ROM_GO="${ROM_GO:-/run/muos/content}"
ACT_GO="${ACT_GO:-/run/muos/action}"

rm -f "$CMD_FILE"

export CUBESWITCH_DATA="$CS_DIR"
export CUBESWITCH_ROMS="/mnt/mmc/ROMS"
export CUBESWITCH_SAVES="/mnt/mmc/MUOS/save/file"
export CUBESWITCH_CMD="$CMD_FILE"
export SDL_GAMECONTROLLERCONFIG_FILE="/opt/muos/device/control/gamecontrollerdb.txt"

PYTHONPATH="$CS_DIR${PYTHONPATH:+:$PYTHONPATH}" /usr/bin/python3 -S -m cubeswitch >> /tmp/cubeswitch.log 2>&1

if [ ! -s "$CMD_FILE" ]; then
    # Fallback cleanly if cubeswitch crashed or exited unexpectedly
    exit 1
fi

IFS='|' read -r KIND ARG1 ARG2 < "$CMD_FILE"
rm -f "$CMD_FILE"

case "$KIND" in
    LAUNCH)
        ROM_PATH="$ARG1"
        SYS_ID="$ARG2"
        ROM_NAME=$(basename "$ROM_PATH")
        NAME="${ROM_NAME%.*}"
        CORE_CFG="/opt/muos/share/info/content/$SYS_ID/core.cfg"
        if [ -r "$CORE_CFG" ]; then
            {
                IFS= read -r CORE || [ -n "$CORE" ]
                IFS= read -r ASSIGN || [ -n "$ASSIGN" ]
                IFS= read -r CFG_SYS2 || [ -n "$CFG_SYS2" ]
                IFS= read -r CFG_ZERO || [ -n "$CFG_ZERO" ]
                IFS= read -r LAUNCH_ID || [ -n "$LAUNCH_ID" ]
            } < "$CORE_CFG"
        else
            CORE="" ASSIGN="" CFG_SYS2="" CFG_ZERO="" LAUNCH_ID=""
        fi
        if [ -z "$CORE" ] || [ -z "$ASSIGN" ] || [ -z "$CFG_SYS2" ] || [ -z "$CFG_ZERO" ] || [ -z "$LAUNCH_ID" ]; then
            printf '[launch_cubeswitch] invalid or missing core config for %s\n' "$SYS_ID" >> /tmp/cubeswitch.log 2>/dev/null || :
            printf "%s" "launcher" > "$ACT_GO"
            exit 0
        fi
        # muOS 2606.0 loader request: NAME, core.cfg lines 1-5, ROM root, system dir, ROM name
        printf "%s\n%s\n%s\n%s\n%s\n%s\n%s\n%s\n%s\n" \
            "$NAME" "$CORE" "$ASSIGN" "$CFG_SYS2" "$CFG_ZERO" "$LAUNCH_ID" \
            "/mnt/mmc/ROMS/" "$SYS_ID" "$ROM_NAME" > "$ROM_GO"
        printf "%s" "launcher" > "$ACT_GO"
        ;;
    ACTION)
        if [ "$ARG1" = "config" ]; then
            printf "%s" "config" > "$ACT_GO"
        elif [ "$ARG1" = "network" ]; then
            printf "%s" "network" > "$ACT_GO"
        elif [ "$ARG1" = "app" ]; then
            printf "%s" "appmenu" > "$ACT_GO"
        else
            printf "%s" "launcher" > "$ACT_GO"
        fi
        ;;
    APP)
        if [ "$ARG1" = "__TERMINAL__" ]; then
            printf "%s" "terminal" > "$ACT_GO"
        else
            printf "%s" "$ARG1" > "${APP_GO:-/run/muos/application}"
            printf "%s" "app" > "$ACT_GO"
        fi
        ;;
    POWER)
        case "$ARG1" in
            sleep)
                /opt/muos/script/system/suspend.sh
                printf "%s" "launcher" > "$ACT_GO"
                ;;
            reboot)
                printf "%s" "reboot" > "$ACT_GO"
                ;;
            shutdown)
                printf "%s" "shutdown" > "$ACT_GO"
                ;;
            fallback)
                rm -f "$CS_DIR/enabled"
                printf "%s" "launcher" > "$ACT_GO"
                ;;
        esac
        ;;
esac
exit 0
