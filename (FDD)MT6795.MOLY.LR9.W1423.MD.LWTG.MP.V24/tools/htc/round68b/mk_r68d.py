#!/usr/bin/env python3
"""R68d: r68c + wrevent_mipi.c assert nops. Sites found by scanning the
fresh BIN for 'movw rX,#LINE; ...; blx' patterns in the ul1d_mipi cluster
(0x30000-0x40000). Current fatal = wrevent_mipi.c:529 (blx @0x305d6).
Also nop every assert-blx in this cluster preceded by movw #400..700 to
cover the neighboring lines (529 is just the first hit).
"""
import struct, hashlib

d = bytearray(open("/tmp/r68c-payload.bin", "rb").read())

sites = []
for i in range(0x30000, 0x40000, 2):
    w = struct.unpack_from("<H", d, i)[0]
    if w == 0xF240:
        w2 = struct.unpack_from("<H", d, i+2)[0]
        i_bit = (w >> 10) & 1
        imm3 = (w2 >> 12) & 7
        imm8 = w2 & 0xFF
        imm = (i_bit << 11) | (imm3 << 8) | imm8
        if 400 <= imm <= 700:
            # blx/bl within next 16 bytes (thumb: f0xx/fxxx bl/blx pairs)
            for j in range(i+4, min(i+20, len(d)-4), 2):
                wj = struct.unpack_from("<H", d, j)[0]
                if (wj & 0xF800) == 0xF000:
                    sites.append((j, imm))
                    break

print("wrevent-cluster assert sites:", [(hex(a), b) for a, b in sites])
for site, _ in sites:
    d[site:site+4] = bytes.fromhex("00bf00bf")
print("nopped:", len(sites))

open("/tmp/r68d-payload.bin", "wb").write(bytes(d))
import struct as s2
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
s2.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r68d.img", "wb").write(bytes(hdr) + bytes(d))
print("r68d packed:", 64 + len(d), "sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
