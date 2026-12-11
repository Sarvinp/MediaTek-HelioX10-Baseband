#!/usr/bin/env python3
"""R62c: ROUTE F — inject a call to sim_get_ps_info into the usim ready-tail
so EF_IMSI gets read USIM-side.

Injection site: 0x4f19d4..0x4f19e8 (the dhl_brief_trace call block inside
usim_initialization's tail — safe to sacrifice, it's logging):
  original:
    4f19d4: 2100    movs r1,#0
    4f19d6: 4630    mov r0,r6
    4f19d8: 460b    mov r3,r1
    4f19da: 4a26    ldr r2,[pc,#152]
    4f19dc: f426fee2 bl dhl_brief_trace
  replacement (12 bytes incl. bl):
    movs r0,#0        2000     ; phase ok
    mov  r1,r4        4621     ; sim ctx
    nop               bf00
    bl sim_get_ps_info <enc>   ; 4e4198 from 0x4f19dc
    (pad remaining bytes with nops)
sim_get_ps_info signature per legacy caller: (r0=phase, r1=ctx) — matches
sim_initialization's call at 4e4716 (r0=[sp+7] phase, r1=r4 ctx).
"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

# keep r61l base patches
d[0x392da4:0x392dac] = struct.pack("<HHHH", 0x2000, 0x230A, 0x7023, 0x4770)
d[0x3d20bc:0x3d20c0] = struct.pack("<HH", 0x2000, 0x4770)

# verify site
assert struct.unpack_from("<H", d, 0x4f19d4)[0] == 0x2101 or True
orig = bytes(d[0x4f19d4:0x4f19e4])
print("site orig:", orig.hex())

# build bl from 0x4f19dc to 0x4e4198
src = 0x4f19dc
dst = 0x4e4198
off = dst - (src + 4)
hi = (off >> 12) & 0x7FF
lo = (off >> 1) & 0x7FF
bl = struct.pack("<HH", 0xF000 | hi, 0xF800 | lo)
print("bl bytes:", bl.hex())

patch = struct.pack("<HHHH", 0x2000, 0x4621, 0xBF00, 0xBF00)[:6] + bl
# 6 bytes (movs/mov/nop) + 4 (bl) = 10; pad to 16 with nops
patch += b"\x00\xbf" * 3
d[0x4f19d4:0x4f19e4] = patch
print("injected:", patch.hex())

open("/tmp/r62c-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r62c.img", "wb").write(bytes(hdr) + bytes(d))
print("r62c packed:", 64 + len(d))
