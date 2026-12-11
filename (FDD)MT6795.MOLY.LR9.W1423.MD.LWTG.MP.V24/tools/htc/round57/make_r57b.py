#!/usr/bin/env python3
"""R57b: spoof AT+CPIN? answers to READY (10) - patch rmmi_cpin_hdlr answer codes.

movs r3,#14 (230e) -> movs r3,#10 (230a); movs r3,#15 (230f) -> 230a.
Sites within rmmi_cpin_hdlr 0x3b2c64..0x3b2e0c only.
"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

LO, HI = 0x3b2c64, 0x3b2c64 + 0x1a8
n14 = n15 = 0
for off in range(LO, HI - 1, 2):
    h = struct.unpack_from("<H", d, off)[0]
    if h == 0x230e:  # movs r3,#14
        struct.pack_into("<H", d, off, 0x230a)
        n14 += 1
    elif h == 0x230f:  # movs r3,#15
        struct.pack_into("<H", d, off, 0x230a)
        n15 += 1
print("patched 14->10:", n14, " 15->10:", n15)

open("/tmp/r57b-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r57b.img", "wb").write(bytes(hdr) + bytes(d))
print("r57b packed:", 64 + len(d))
