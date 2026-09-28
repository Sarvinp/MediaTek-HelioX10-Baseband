#!/usr/bin/env python3
"""R61l: force l4csmu_get_pending_password_id -> 0 (no password pending).
This is the ORACLE itself: [ctx+19] never consulted. All dependent flows
(pin_type_req, EPIN/CPIN verdicts, ps_info triggers) see 'no PIN needed'.
Keep stub10 pin_type + rild v4 on AP."""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

d[0x392da4:0x392dac] = struct.pack("<HHHH", 0x2000, 0x230A, 0x7023, 0x4770)  # stub10
d[0x3d20bc:0x3d20c0] = struct.pack("<HH", 0x2000, 0x4770)  # movs r0,#0; bx lr
print("pending_password oracle -> always 0 (+stub10)")

open("/tmp/r61l-payload.bin", "wb").write(bytes(d))
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r61l.img", "wb").write(bytes(hdr) + bytes(d))
print("r61l packed:", 64 + len(d))
