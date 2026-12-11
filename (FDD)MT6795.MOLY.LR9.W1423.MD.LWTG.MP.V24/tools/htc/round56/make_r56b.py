#!/usr/bin/env python3
"""R56b: force BOTH FE01 gates (usim 0x4f19cc + legacy sim 0x4e474e)."""
import subprocess, struct, hashlib

ROOT = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24"

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

# usim gate already forced by mk48 (fix2). Force legacy gate:
# at 0x4e474e: ldrh.w r2,[r4,#1400] = f8b4 2578 -> movw r2,#0xfe01 = 4ff6 0162
# NOTE bin uses byte-swapped halfword storage; mk48 writes raw '<H' at VA and it works.
legacy = 0x4e474e
cur = bytes(d[legacy:legacy+4])
print("legacy gate bytes now:", cur.hex())
d[legacy:legacy+4] = struct.pack("<HH", 0xF64F, 0x6201)  # movw r2,#0xfe01 (thumb2: f64f 6201... careful)
# thumb2 movw rD,#imm16 = f64x 6xDi; simpler: reuse mk48's encoding style: it wrote
# bytes.fromhex("4ff60162") = movw r2,#fe01 (4ff6 0162 little-endian halfwords)
d[legacy:legacy+4] = bytes.fromhex("4ff60162")
print("legacy gate forced")

open("/tmp/r56b-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r56b.img", "wb").write(bytes(hdr) + bytes(d))
print("r56b packed:", 64 + len(d))
