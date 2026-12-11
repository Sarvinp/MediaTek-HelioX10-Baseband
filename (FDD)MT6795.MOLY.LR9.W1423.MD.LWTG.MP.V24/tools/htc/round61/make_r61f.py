#!/usr/bin/env python3
"""R61f: r60 base (pin stub) + CPIN answer-code patches (14/15->10) + CPIN
failure-return->OK + EIND2 branch force. All MD-side pieces individually
boot-proven (r57h, r60)."""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

# pin stub (r60)
d[0x392da4:0x392daa] = struct.pack("<HHH", 0x2000, 0x7020, 0x4770)

# CPIN answer codes -> 10
LO, HI = 0x3b2c64, 0x3b2c64 + 0x1a8
for off in range(LO, HI - 1, 2):
    h = struct.unpack_from("<H", d, off)[0]
    if h in (0x230e, 0x230f):
        struct.pack_into("<H", d, off, 0x230a)

# CPIN failure-return -> 0
if struct.unpack_from("<H", d, 0x3b2cb2)[0] == 0x4623:
    struct.pack_into("<H", d, 0x3b2cb2, 0x2300)

# EIND:2 branch force
if struct.unpack_from("<H", d, 0x3a1fce)[0] == 0xD50B:
    struct.pack_into("<H", d, 0x3a1fce, 0xBF00)

print("MD: pin stub + CPIN patches + EIND2")
open("/tmp/r61f-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r61f.img", "wb").write(bytes(hdr) + bytes(d))
print("r61f packed:", 64 + len(d))
