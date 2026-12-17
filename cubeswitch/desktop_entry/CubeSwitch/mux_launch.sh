#!/bin/sh
# HELP: Return to CubeSwitch desktop
# ICON: cubeswitch
# GRID: CubeSwitch

# Ensure the CubeSwitch launcher hook is enabled, then ask the frontend
# return hook to switch from the original Applications menu to launcher.
printf '%s' '1' > /mnt/mmc/MUOS/cubeswitch/enabled
: > /run/muos/cubeswitch_return
exit 0
