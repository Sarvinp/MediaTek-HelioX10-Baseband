#!/usr/bin/env python3
"""R71: from FRESH BIN (still has all r68/69 patches via mk_r69 flow)...
Actually simpler: patch /tmp/r70-payload.bin — restore the ORIGINAL BL at
0x3b2138 (to l4c_smu_get_imsi_req) while KEEPING the ungate nop at
0x3923f0. Result: CIMI uses the original SMU cache read+convert path,
ungated. If the SMU cache holds the IMSI (filled by EPIN session reads),
CIMI returns real digits. If empty -> zero-digits or empty -> parse error
(diagnostic either way).
"""
import struct, hashlib

d = bytearray(open("/tmp/r70-payload.bin", "rb").read())

# restore original BL at 0x3b2138 -> l4c_smu_get_imsi_req (0x3923e1|1)
site = 0x3b2138
target = 0x3923E1 | 1
off = target - (site + 4)
u = off >> 1
S = (u >> 23) & 1
I1 = (u >> 22) & 1
I2 = (u >> 21) & 1
imm10 = (u >> 11) & 0x3FF
imm11 = u & 0x7FF
J1 = (I1 ^ 1 ^ S) & 1
J2 = (I2 ^ 1 ^ S) & 1
h1 = 0xF000 | (S << 10) | imm10
h2 = (0b11 << 14) | (J1 << 13) | (1 << 12) | (J2 << 11) | imm11
struct.pack_into("<HH", d, site, h1, h2)
print("BL restored to l4c_smu_get_imsi_req @", hex(site))

open("/tmp/r71-payload.bin", "wb").write(bytes(d))
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r71.img", "wb").write(bytes(hdr) + bytes(d))
print("r71 packed:", 64 + len(d), "sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
