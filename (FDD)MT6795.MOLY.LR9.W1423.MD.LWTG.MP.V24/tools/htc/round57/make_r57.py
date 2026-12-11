#!/usr/bin/env python3
"""R57: UDF probe at rmmi_cpin_hdlr (0x3b2c64) - is AT+CPIN? ever asked/answered?"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

a = 0x3b2c64
d[a:a+2] = struct.pack("<H", 0xDEDE)
print("UDF armed @ rmmi_cpin_hdlr", hex(a))

open("/tmp/r57-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r57.img", "wb").write(bytes(hdr) + bytes(d))
print("r57 packed:", 64 + len(d))
