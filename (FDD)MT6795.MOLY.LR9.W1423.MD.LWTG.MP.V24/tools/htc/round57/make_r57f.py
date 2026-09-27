#!/usr/bin/env python3
"""R57f: UDF at 0x3a1fd0 — inside l4c_phb_startup_finish_rind's EIND:2 branch.
Crash => the '+EIND: 2' (SIM ready) URC IS emitted. Silence => flag gate blocks it."""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

d[0x3a1fd0:0x3a1fd2] = struct.pack("<H", 0xDEDE)
print("UDF armed @ EIND2 branch 0x3a1fd0")

open("/tmp/r57f-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r57f.img", "wb").write(bytes(hdr) + bytes(d))
print("r57f packed:", 64 + len(d))
