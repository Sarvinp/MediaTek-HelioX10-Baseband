#!/usr/bin/env python3
"""R59b: combined SIM-unlock stack:
1. [g+1317] clear at start_cnf success (r59)
2. CPIN: answer codes 14/15->10 AND failure-return -> 0 (r58b)
3. EIND:2 branch force (r57g)
"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

# 1) flag clear
assert struct.unpack_from("<H", d, 0x39489e)[0] == 0x2301
struct.pack_into("<H", d, 0x39489e, 0x2300)

# 2) CPIN: codes + return
LO, HI = 0x3b2c64, 0x3b2c64 + 0x1a8
n = 0
for off in range(LO, HI - 1, 2):
    h = struct.unpack_from("<H", d, off)[0]
    if h in (0x230e, 0x230f):
        struct.pack_into("<H", d, off, 0x230a)
        n += 1
if struct.unpack_from("<H", d, 0x3b2cb2)[0] == 0x4623:
    struct.pack_into("<H", d, 0x3b2cb2, 0x2300)

# 3) EIND:2
if struct.unpack_from("<H", d, 0x3a1fce)[0] == 0xD50B:
    struct.pack_into("<H", d, 0x3a1fce, 0xBF00)

print("combined: flag-clear +", n, "CPIN codes + CPIN ret-ok + EIND2")

open("/tmp/r59b-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r59b.img", "wb").write(bytes(hdr) + bytes(d))
print("r59b packed:", 64 + len(d))
