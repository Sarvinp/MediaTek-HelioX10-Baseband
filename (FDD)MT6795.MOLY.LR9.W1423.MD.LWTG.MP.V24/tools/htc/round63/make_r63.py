#!/usr/bin/env python3
"""R63: retry ps_info injection with phase arg = 3 (phase detection '>=2/3'
per legacy: ps info needs phase>=2 usually; r0=3 safest) and place the call
AFTER the last ILM (0x4f1a4a..0x4f1a60 region has room at the dhl_trace
site already used). Same site as r62c but r0=3."""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

d[0x392da4:0x392dac] = struct.pack("<HHHH", 0x2000, 0x230A, 0x7023, 0x4770)
d[0x3d20bc:0x3d20c0] = struct.pack("<HH", 0x2000, 0x4770)

src = 0x4f19dc
dst = 0x4e4198
off = dst - (src + 4)
hi = (off >> 12) & 0x7FF
lo = (off >> 1) & 0x7FF
bl = struct.pack("<HH", 0xF000 | hi, 0xF800 | lo)

# movs r0,#3 ; mov r1,r4 ; bl ps_info ; nops
patch = struct.pack("<HHH", 0x2003, 0x4621, 0xBF00)[:6] + bl
patch += b"\x00\xbf" * 5
d[0x4f19d4:0x4f19e4] = patch
print("injected (phase=3):", patch.hex())

open("/tmp/r63-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r63.img", "wb").write(bytes(hdr) + bytes(d))
print("r63 packed:", 64 + len(d))
