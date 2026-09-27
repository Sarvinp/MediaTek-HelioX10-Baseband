#!/usr/bin/env python3
"""R57d: UDF probe at l4csmu_start_cnf_hdlr (0x39480c) — does the SMU start
confirmation (the +ESIMS sender trigger) ever arrive?"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

a = 0x39480c
d[a:a+2] = struct.pack("<H", 0xDEDE)
print("UDF armed @ l4csmu_start_cnf_hdlr", hex(a))

open("/tmp/r57d-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r57d.img", "wb").write(bytes(hdr) + bytes(d))
print("r57d packed:", 64 + len(d))
