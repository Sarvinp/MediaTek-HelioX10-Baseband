#!/usr/bin/env python3
"""R57g: FORCE '+EIND: 2' (SIM ready) emission — NOP the conditional branch
at 0x3a1fce (bpl.n skip) inside l4c_phb_startup_finish_rind so the URC always sends."""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

# verify current bytes at 0x3a1fce = d50b (bpl.n +22)
cur = struct.unpack_from("<H", d, 0x3a1fce)[0]
print("branch @0x3a1fce =", hex(cur))
assert cur == 0xD50B, "unexpected encoding"
struct.pack_into("<H", d, 0x3a1fce, 0xBF00)  # nop
print("branch NOPed -> EIND:2 always sent")

open("/tmp/r57g-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r57g.img", "wb").write(bytes(hdr) + bytes(d))
print("r57g packed:", 64 + len(d))
