#!/usr/bin/env python3
"""R57e: UDF probe at l4c_sim_startup_info_ind (0x394324) — the SUCCESS-path
notification that should carry SIM-ready to the AP."""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

a = 0x394324
d[a:a+2] = struct.pack("<H", 0xDEDE)
print("UDF armed @ l4c_sim_startup_info_ind", hex(a))

open("/tmp/r57e-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r57e.img", "wb").write(bytes(hdr) + bytes(d))
print("r57e packed:", 64 + len(d))
