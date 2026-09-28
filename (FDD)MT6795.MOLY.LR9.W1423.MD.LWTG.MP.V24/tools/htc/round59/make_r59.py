#!/usr/bin/env python3
"""R59: clear the SMU busy flag [g+1317] on session success.

At 0x39489e in l4csmu_start_cnf_hdlr (success path):
  mov r3,#1  (0x2301) ; strb.w r3,[r4,#1317]
Change to:
  movs r3,#0 (0x2300)
=> flag stored as 0 => l4c_smu_get_pin_type_req returns 0
=> AT+EPIN fast path answers READY(10) => rild app state flips.
"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

cur = struct.unpack_from("<H", d, 0x39489e)[0]
print("bytes @0x39489e =", hex(cur))
assert cur == 0x2301, "unexpected encoding at 0x39489e"
struct.pack_into("<H", d, 0x39489e, 0x2300)
print("start_cnf success: [g+1317] <- 0 (clear)")

open("/tmp/r59-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r59.img", "wb").write(bytes(hdr) + bytes(d))
print("r59 packed:", 64 + len(d))
