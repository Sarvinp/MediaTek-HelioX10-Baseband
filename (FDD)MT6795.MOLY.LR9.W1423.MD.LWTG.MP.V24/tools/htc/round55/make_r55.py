#!/usr/bin/env python3
"""R55: UDF probe at mm_ctrl_sim_ready_ind_handler + nwsel_ctrl handler on r52b base.

If they stay SILENT while the usim tail provably fires (R53), the ready ILMs
are being dropped/never delivered => race confirmed.
"""
import subprocess, struct, hashlib

ROOT = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24"
ELF = ROOT + "/build/LCSH6795_LWT_L/LWG/bin/LCSH6795_LWT_L_MDBIN_PCB01_MT6795_S00.elf"

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

syms = subprocess.run(["readelf", "-sW", ELF], capture_output=True, text=True).stdout
funcs = {}
for l in syms.splitlines():
    p = l.split()
    if len(p) >= 8 and p[3] == "FUNC":
        try:
            funcs.setdefault(p[7], int(p[1], 16) & ~1)
        except Exception:
            pass

# probe BOTH receivers: mm_ctrl handler (46c0f8) and nwsel handler (4942b0)
for name in ("mm_ctrl_sim_ready_ind_handler", "nwsel_ctrl_sim_ready_ind_handler"):
    a = funcs[name]
    d[a:a+2] = struct.pack("<H", 0xDEDE)
    print("UDF armed @", name, hex(a))

open("/tmp/r55-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r55.img", "wb").write(bytes(hdr) + bytes(d))
print("r55 packed:", 64 + len(d))
