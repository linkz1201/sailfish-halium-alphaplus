#!/bin/sh
exec python3 - <<'PY'
import struct, subprocess

FMT = "qqHHi"
SIZE = struct.calcsize(FMT)
with open("/dev/input/event4", "rb") as f:
    while True:
        data = f.read(SIZE)
        if len(data) < SIZE:
            break
        _, _, ev_type, code, val = struct.unpack(FMT, data)
        if ev_type == 1 and code == 143 and val == 1:
            subprocess.run(["/usr/sbin/mcetool", "-U"], check=False)
PY
