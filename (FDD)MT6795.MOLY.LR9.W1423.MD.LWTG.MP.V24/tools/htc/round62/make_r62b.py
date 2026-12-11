#!/usr/bin/env python3
"""R62b: verify legacy route took effect: UDF at sim_read_imsi (0x4e3998).
Crash => legacy path runs & IMSI read issued. Silent => routing patch
ineffective or legacy path died before ps_info."""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

d[0x392da4:0x392dac] = struct.pack("<HHHH", 0x2000, 0x230A, 0x7023, 0x4770)
d[0x3d20bc:0x3d20c0] = struct.pack("<HH", 0x2000, 0x4770)
d[0x4e4da0:0x4e4da2] = struct.pack("<H", 0xE005)
d[0x4e3998:0x4e399a] = struct.pack("<H", 0xDEDE)
print("r62 patches + UDF @ sim_read_imsi")

open("/tmp/r62b-payload.bin", "wb").write(bytes(d))
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r62b.img", "wb").write(bytes(hdr) + bytes(d))
print("r62b packed:", 64 + len(d))
