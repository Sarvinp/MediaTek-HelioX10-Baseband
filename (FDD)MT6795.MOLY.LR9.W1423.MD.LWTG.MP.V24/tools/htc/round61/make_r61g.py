#!/usr/bin/env python3
"""R61g: MD = r52b + pin stub writing 10 (READY name index). NO CPIN answer
patches (they broke insert detection). Single conceptual change."""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

# stub: movs r0,#0 ; movs r3,#10 ; strb r3,[r4,#0] ; bx lr
# encodings: 2000, 230A, 7223? strb r3,[r4,#0] = 0x7223? strb rt,rn,#imm5:
# 0111 0 iiiii nnn ttt => imm0 rn=100 rt=011 => 0111 0000 0100 1011 = 0x704B? compute:
# bits: 01110(0x0E<<11=0x7000) imm5=00000 rn=100 rt=011 -> 0x7000|(0<<6)|(4<<3)|3 = 0x7023
d[0x392da4:0x392dac] = struct.pack("<HHHH", 0x2000, 0x230A, 0x7023, 0x4770)
print("pin stub -> writes 10 (READY), returns 0")

open("/tmp/r61g-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r61g.img", "wb").write(bytes(hdr) + bytes(d))
print("r61g packed:", 64 + len(d))
