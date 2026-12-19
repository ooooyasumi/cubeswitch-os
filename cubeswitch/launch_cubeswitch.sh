#!/bin/sh
# CubeSwitch OS launcher hook for MustardOS (muOS 2606.0 Andromeda)

CS_DIR="/mnt/mmc/MUOS/cubeswitch"
CMD_FILE="/tmp/cubeswitch_cmd"
ROM_GO="${ROM_GO:-/run/muos/content}"
ACT_GO="${ACT_GO:-/run/muos/action}"

rm -f "$CMD_FILE"

# Always launch from the install directory: the frontend can start us with
# cwd=/ on cold boot, and a stray cubeswitch.py in cwd would shadow the real
# package found through PYTHONPATH.
cd "$CS_DIR" || exit 1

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
    MEDIA)
        # Play the chosen album video fullscreen and loop it until the user
        # quits. mpv cannot read the gamepad on this device (--input-gamepad
        # makes its SDL input layer grab SDL first and the SDL video output
        # then fails, while gptokeyb2's virtual keyboard never reaches mpv),
        # so album_mpv_input.py reads the pad and pushes commands into mpv's
        # IPC socket. When mpv quits the frontend loop restarts CubeSwitch,
        # which resumes the album viewer on the same file.
        MEDIA_PATH="$ARG1"
        if [ -n "$MEDIA_PATH" ] && [ -f "$MEDIA_PATH" ] && [ -x /usr/bin/mpv ]; then
            printf '[launch_cubeswitch] media: %s\n' "$MEDIA_PATH" >> /tmp/cubeswitch.log 2>/dev/null || :
            MPV_IPC="/tmp/cs_mpv_ipc"
            rm -f "$MPV_IPC"
            /usr/bin/mpv --no-config --fs --keepaspect=yes --video-zoom=0 \
                --video-align-x=0 --video-align-y=0 --osd-level=0 --no-terminal \
                --idle=no --input-default-bindings=yes \
                --input-ipc-server="$MPV_IPC" --loop-file=inf \
                --title="CubeSwitch Album" "$MEDIA_PATH" \
                >> /tmp/cubeswitch_media.log 2>&1 &
            MPV_PID=$!
            /usr/bin/python3 "$CS_DIR/album_mpv_input.py" "$MPV_IPC" "$MPV_PID" \
                >> /tmp/cubeswitch_media.log 2>&1 &
            INPUT_PID=$!
            # Never leave the user stuck: if the pad helper dies, stop mpv.
            while kill -0 "$MPV_PID" 2>/dev/null; do
                if ! kill -0 "$INPUT_PID" 2>/dev/null; then
                    kill "$MPV_PID" 2>/dev/null
                    break
                fi
                sleep 1
            done
            wait "$MPV_PID" 2>/dev/null
            kill "$INPUT_PID" 2>/dev/null
            rm -f "$MPV_IPC"
        fi
        printf "%s" "launcher" > "$ACT_GO"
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
