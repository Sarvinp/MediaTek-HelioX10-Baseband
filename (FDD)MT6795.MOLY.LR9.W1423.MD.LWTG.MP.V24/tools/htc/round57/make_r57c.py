#!/usr/bin/env python3
"""R57c: UDF probes at the AP-facing SIM state emitters:
  l4c_sim_status_update_rind (0x3a402c)
  l4c_sim_app_status_update_rind (0x3a3fec)
Silence = never emitted => THE missing notification to the AP.
"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

# NOTE: keep the r57b CPIN spoof OUT (plain base) to isolate variables
for name, a in (("l4c_sim_status_update_rind", 0x3a402c),
                ("l4c_sim_app_status_update_rind", 0x3a3fec)):
    d[a:a+2] = struct.pack("<H", 0xDEDE)
    print("UDF armed @", name, hex(a))

open("/tmp/r57c-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r57c.img", "wb").write(bytes(hdr) + bytes(d))
print("r57c packed:", 64 + len(d))
