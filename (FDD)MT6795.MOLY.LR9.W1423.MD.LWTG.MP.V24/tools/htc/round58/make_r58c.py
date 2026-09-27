#!/usr/bin/env python3
"""R58c: make l4c_smu_get_pin_type_req always return 0 (no pending password,
session ready) so AT+EPIN takes the fast path -> '+EPIN: 10' (READY) ->
rild getIccApplicationStatus flips the app state.

Patch: 0x392da4 entry -> movs r0,#0; bx lr  (2000 4770)
"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

d[0x392da4:0x392da8] = struct.pack("<HH", 0x2000, 0x4770)
print("l4c_smu_get_pin_type_req -> always 0 (READY fast path)")

# keep prior patches: CPIN answer codes + failure-return + EIND2 branch
LO, HI = 0x3b2c64, 0x3b2c64 + 0x1a8
for off in range(LO, HI - 1, 2):
    h = struct.unpack_from("<H", d, off)[0]
    if h in (0x230e, 0x230f):
        struct.pack_into("<H", d, off, 0x230a)
if struct.unpack_from("<H", d, 0x3b2cb2)[0] == 0x4623:
    struct.pack_into("<H", d, 0x3b2cb2, 0x2300)
if struct.unpack_from("<H", d, 0x3a1fce)[0] == 0xD50B:
    struct.pack_into("<H", d, 0x3a1fce, 0xBF00)
print("prior patches retained")

open("/tmp/r58c-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r58c.img", "wb").write(bytes(hdr) + bytes(d))
print("r58c packed:", 64 + len(d))
