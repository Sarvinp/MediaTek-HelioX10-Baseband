#!/usr/bin/env python3
"""R63b: corrected injection — exactly 16 bytes (6+4+6 nops), no overrun."""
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

# exactly 16 bytes: movs r0,#3(2) + mov r1,r4(2) + nop(2) + bl(4) + nop*3(6)
patch = struct.pack("<HHH", 0x2003, 0x4621, 0xBF00) + bl + b"\x00\xbf" * 3
assert len(patch) == 16, len(patch)
d[0x4f19d4:0x4f19e4] = patch
print("injected exact-16B:", patch.hex())

open("/tmp/r63b-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16], "len:", len(d))
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r63b.img", "wb").write(bytes(hdr) + bytes(d))
print("r63b packed:", 64 + len(d))
