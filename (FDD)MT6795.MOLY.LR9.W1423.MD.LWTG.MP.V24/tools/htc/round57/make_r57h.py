#!/usr/bin/env python3
"""R57h: COMBINED — EIND:2 force + CPIN READY spoof on r52b base."""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

# 1) EIND:2 branch NOP
assert struct.unpack_from("<H", d, 0x3a1fce)[0] == 0xD50B
struct.pack_into("<H", d, 0x3a1fce, 0xBF00)

# 2) CPIN answers -> READY(10)
LO, HI = 0x3b2c64, 0x3b2c64 + 0x1a8
n = 0
for off in range(LO, HI - 1, 2):
    h = struct.unpack_from("<H", d, off)[0]
    if h in (0x230e, 0x230f):  # movs r3,#14 / #15
        struct.pack_into("<H", d, off, 0x230a)  # -> 10 READY
        n += 1
print("CPIN sites patched:", n, "+ EIND:2 forced")

open("/tmp/r57h-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r57h.img", "wb").write(bytes(hdr) + bytes(d))
print("r57h packed:", 64 + len(d))
