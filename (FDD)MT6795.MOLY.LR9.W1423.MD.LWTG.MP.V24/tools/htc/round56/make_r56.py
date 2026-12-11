#!/usr/bin/env python3
"""R56: UDF probe at sim_al_verify_chv + chv-related status machinery.

If sim_al_verify_chv is SILENT => PIN phase never starts => the park is
before CHV (in the state machine). If it crashes => CHV starts; park is
in its confirmation.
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

a = funcs["sim_al_verify_chv"]
d[a:a+2] = struct.pack("<H", 0xDEDE)
print("UDF armed @ sim_al_verify_chv", hex(a))

open("/tmp/r56-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r56.img", "wb").write(bytes(hdr) + bytes(d))
print("r56 packed:", 64 + len(d))
