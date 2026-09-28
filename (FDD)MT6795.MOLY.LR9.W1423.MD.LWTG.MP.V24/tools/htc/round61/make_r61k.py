#!/usr/bin/env python3
"""R61k: UDF probes on the IMSI read chain:
  sim_read_imsi (0x4e3998) — the EF-level IMSI read
  l4c_sim_read_imsi_cnf_hdlr (0x3958cc) — its confirmation handler
Silence in either = exactly where the IMSI chain breaks (R23's lost-cnf
theory finally testable)."""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

d[0x392da4:0x392dac] = struct.pack("<HHHH", 0x2000, 0x230A, 0x7023, 0x4770)  # stub10
d[0x4e3998:0x4e399a] = struct.pack("<H", 0xDEDE)
d[0x3958cc:0x3958ce] = struct.pack("<H", 0xDEDE)
print("UDFs @ sim_read_imsi + read_imsi_cnf_hdlr (+stub10)")

open("/tmp/r61k-payload.bin", "wb").write(bytes(d))
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r61k.img", "wb").write(bytes(hdr) + bytes(d))
print("r61k packed:", 64 + len(d))
