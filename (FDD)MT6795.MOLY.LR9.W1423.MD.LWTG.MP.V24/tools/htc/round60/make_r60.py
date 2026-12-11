#!/usr/bin/env python3
"""R60: deterministic pin_type stub — l4c_smu_get_pin_type_req returns 0 AND
writes pin_type=0 (no pending password). Unlike r58c, the out-param is
validly written, so callers get a consistent 'no PIN pending' answer.

Body at 0x392da4: movs r0,#0; strb r0,[r4]; bx lr
"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

stub = struct.pack("<HHH", 0x2000, 0x7020, 0x4770)
d[0x392da4:0x392daa] = stub
print("pin_type_req -> stub(0, writes 0)")

open("/tmp/r60-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r60.img", "wb").write(bytes(hdr) + bytes(d))
print("r60 packed:", 64 + len(d))
