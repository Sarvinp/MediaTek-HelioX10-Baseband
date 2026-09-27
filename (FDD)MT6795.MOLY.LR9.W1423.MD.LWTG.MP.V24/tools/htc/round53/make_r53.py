#!/usr/bin/env python3
"""R53 v2: arm UDF probe at usim ILM site (byte-swapped halfword bin format)."""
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
ui = funcs["usim_initialization"]

def swap(b):
    out = bytearray()
    for i in range(0, len(b), 2):
        out.append(b[i+1]); out.append(b[i])
    return bytes(out)

pat = swap(bytes.fromhex("206df2405105"))
i = bytes(d).find(pat, ui, ui + 0x1200)
print("ILM site (swapped) at:", hex(i) if i >= 0 else "NOT FOUND")
if i >= 0:
    d[i:i+2] = struct.pack("<H", 0xDEDE)
    print("UDF probe armed @", hex(i))

open("/tmp/r53-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r53.img", "wb").write(bytes(hdr) + bytes(d))
print("r53 packed:", 64 + len(d))
