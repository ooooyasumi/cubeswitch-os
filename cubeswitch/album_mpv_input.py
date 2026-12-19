#!/usr/bin/env python3
"""Feed the physical gamepad to an mpv IPC socket (CubeSwitch album player).

mpv on this device cannot read the gamepad itself: --input-gamepad=yes makes
mpv's SDL input layer grab SDL first and the SDL video output then fails with
"Another component is using SDL already", while gptokeyb2's virtual keyboard
never reaches mpv. So this helper reads the raw evdev gamepad and pushes plain
mpv commands into the IPC socket instead.

usage: album_mpv_input.py <ipc_socket> [mpv_pid]

If the gamepad or the socket cannot be used the helper kills mpv so the player
can never trap the user in a video with no way out.
"""
import fcntl
import json
import os
import select
import signal
import socket
import struct
import sys
import time

EV_KEY = 1
EV_ABS = 3
EVENT_FMT = "llHHi"
EVENT_SIZE = struct.calcsize(EVENT_FMT)

# Kernel codes exposed by the muOS-Keys gamepad.
BTN_SOUTH = 304   # A
BTN_EAST = 305    # B
BTN_NORTH = 307   # Y
BTN_WEST = 308    # X
BTN_TL = 310      # L1
BTN_TR = 311      # R1
BTN_START = 315
ABS_HAT0X = 16
ABS_HAT0Y = 17

KEY_CMDS = {
    BTN_SOUTH: ["cycle", "pause"],
    BTN_EAST: ["quit"],
    BTN_NORTH: ["cycle", "mute"],
    BTN_WEST: ["cycle", "mute"],
    BTN_TL: ["seek", -10, "relative"],
    BTN_TR: ["seek", 10, "relative"],
    BTN_START: ["quit"],
}

ABS_CMDS = {
    (ABS_HAT0X, -1): ["seek", -5, "relative"],
    (ABS_HAT0X, 1): ["seek", 5, "relative"],
    (ABS_HAT0Y, -1): ["add", "volume", 5],
    (ABS_HAT0Y, 1): ["add", "volume", -5],
}

REPEAT_GUARD = 0.25


def _bits(fd, ev, length=512):
    req = (2 << 30) | (length << 16) | (ord("E") << 8) | (0x20 + ev)
    buf = bytearray(length)
    try:
        fcntl.ioctl(fd, req, buf)
    except OSError:
        return []
    out = []
    for i, byte in enumerate(buf):
        for bit in range(8):
            if byte & (1 << bit):
                out.append(i * 8 + bit)
    return out


def find_gamepad():
    """Return the evdev node of the first device with A/B face buttons."""
    for node in sorted(os.listdir("/dev/input")):
        if not node.startswith("event"):
            continue
        path = "/dev/input/" + node
        try:
            fd = os.open(path, os.O_RDONLY)
        except OSError:
            continue
        try:
            types = _bits(fd, 0, 64)
            if EV_KEY not in types:
                continue
            keys = _bits(fd, EV_KEY)
            if BTN_SOUTH in keys and BTN_EAST in keys:
                return path
        finally:
            os.close(fd)
    return None


def kill_mpv(pid):
    if pid:
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass


def connect_ipc(path, mpv_pid, timeout=10.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if mpv_pid and not os.path.exists("/proc/%d" % mpv_pid):
            return None
        try:
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            sock.connect(path)
            return sock
        except OSError:
            time.sleep(0.2)
    return None


def main():
    if len(sys.argv) < 2:
        return 2
    ipc_path = sys.argv[1]
    mpv_pid = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 0

    dev = find_gamepad()
    if not dev:
        kill_mpv(mpv_pid)
        return 1
    try:
        fd = os.open(dev, os.O_RDONLY | os.O_NONBLOCK)
    except OSError:
        kill_mpv(mpv_pid)
        return 1

    sock = connect_ipc(ipc_path, mpv_pid)
    if sock is None:
        os.close(fd)
        kill_mpv(mpv_pid)
        return 1
    sock.setblocking(False)

    def send(cmd):
        try:
            sock.sendall((json.dumps({"command": cmd}) + "\n").encode("utf-8"))
        except OSError:
            return False
        return True

    last = {}
    try:
        while True:
            try:
                ready, _, _ = select.select([fd, sock], [], [], 0.5)
            except (OSError, ValueError):
                break
            if fd in ready:
                try:
                    data = os.read(fd, EVENT_SIZE * 32)
                except OSError:
                    break
                if not data:
                    break
                for off in range(0, len(data) - EVENT_SIZE + 1, EVENT_SIZE):
                    _, _, etype, code, value = struct.unpack_from(EVENT_FMT, data, off)
                    now = time.monotonic()
                    cmd = None
                    if etype == EV_KEY:
                        if value != 1:      # ignore release and auto-repeat
                            continue
                        cmd = KEY_CMDS.get(code)
                    elif etype == EV_ABS:
                        if value == 0:
                            continue
                        key = (code, 1 if value > 0 else -1)
                        if now - last.get(key, 0.0) < REPEAT_GUARD:
                            continue
                        last[key] = now
                        cmd = ABS_CMDS.get(key)
                    if cmd and not send(cmd):
                        return 0
            if sock in ready:
                try:
                    if not sock.recv(4096):
                        break
                except BlockingIOError:
                    pass
                except OSError:
                    break
    finally:
        try:
            sock.close()
        except OSError:
            pass
        os.close(fd)
    return 0


if __name__ == "__main__":
    sys.exit(main())
