#!/usr/bin/env python3
"""R58b: make rmmi_cpin_hdlr's failure path return SUCCESS (r3=0) so the
formatted '+CPIN: READY' answer (from r57b code patches) is actually
delivered as an OK response.
Site: 0x3b2cb2 'mov r3,r4' (0x4623) -> 'movs r3,#0' (0x2300).
Also re-apply the 14/15->10 answer-code patches.
"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

# 1) answer codes -> READY
LO, HI = 0x3b2c64, 0x3b2c64 + 0x1a8
n = 0
for off in range(LO, HI - 1, 2):
    h = struct.unpack_from("<H", d, off)[0]
    if h in (0x230e, 0x230f):
        struct.pack_into("<H", d, off, 0x230a)
        n += 1
print("CPIN answer codes patched:", n)

# 2) failure return -> success
assert struct.unpack_from("<H", d, 0x3b2cb2)[0] == 0x4623
struct.pack_into("<H", d, 0x3b2cb2, 0x2300)
print("CPIN failure-return -> 0 (OK)")

# 3) EIND:2 branch NOP (keep)
assert struct.unpack_from("<H", d, 0x3a1fce)[0] == 0xD50B
struct.pack_into("<H", d, 0x3a1fce, 0xBF00)
print("EIND:2 branch forced")

open("/tmp/r58b-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r58b.img", "wb").write(bytes(hdr) + bytes(d))
print("r58b packed:", 64 + len(d))
