#!/usr/bin/env python3
"""R62: route SIM startup to LEGACY path so sim_initialization runs
(sim_read_phase + sim_get_ps_info => EF_IMSI read + full ready chain).

In sim_plug_in_ind_handler @0x4e4da0: 'bne.n 4e4dae' (d105) skips the USIM
startup when sim_al_reset() != 0xA00. Make it unconditional (e005) =>
always legacy sim_startup_read. Keep stub10 + oracle0.
"""
import subprocess, struct, hashlib

subprocess.run(["python3", "/tmp/mk48.py"], check=True)
d = bytearray(open("/tmp/r48-payload.bin", "rb").read())

# keep r61l patches
d[0x392da4:0x392dac] = struct.pack("<HHHH", 0x2000, 0x230A, 0x7023, 0x4770)
d[0x3d20bc:0x3d20c0] = struct.pack("<HH", 0x2000, 0x4770)

# routing: bne.n -> b.n (always legacy)
assert struct.unpack_from("<H", d, 0x4e4da0)[0] == 0xD105, hex(struct.unpack_from("<H", d, 0x4e4da0)[0])
struct.pack_into("<H", d, 0x4e4da0, 0xE005)
print("plug_in routing -> ALWAYS legacy sim_startup_read")

open("/tmp/r62-payload.bin", "wb").write(bytes(d))
print("payload sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r62.img", "wb").write(bytes(hdr) + bytes(d))
print("r62 packed:", 64 + len(d))
