#!/usr/bin/env python3
"""R58: UDF probes at rmmi_esimapp_hdlr (0x3b29c0) and l4c_sim_app_rind (0x3a40a0).
Which side of the +ESIMAPP app-state channel is dead?"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

d[0x3b29c0:0x3b29c2] = struct.pack("<H", 0xDEDE)
print("UDF armed @ rmmi_esimapp_hdlr 0x3b29c0")
d[0x3a40a0:0x3a40a2] = struct.pack("<H", 0xDEDE)
print("UDF armed @ l4c_sim_app_rind 0x3a40a0")

open("/tmp/r58-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r58.img", "wb").write(bytes(hdr) + bytes(d))
print("r58 packed:", 64 + len(d))
