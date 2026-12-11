#!/usr/bin/env python3
"""R61j: UDF probe at l4csmu_get_imsi (0x3d2090) — does the MD fetch IMSI
when rild asks (now that rild is READY-forced and asking)?"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

d[0x392da4:0x392dac] = struct.pack("<HHHH", 0x2000, 0x230A, 0x7023, 0x4770)  # keep r61g stub
d[0x3d2090:0x3d2092] = struct.pack("<H", 0xDEDE)
print("UDF @ l4csmu_get_imsi 0x3d2090 + r61g stub")

open("/tmp/r61j-payload.bin", "wb").write(bytes(d))
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r61j.img", "wb").write(bytes(hdr) + bytes(d))
print("r61j packed:", 64 + len(d))
