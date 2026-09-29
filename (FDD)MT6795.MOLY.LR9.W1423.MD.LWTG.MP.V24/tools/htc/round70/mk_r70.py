#!/usr/bin/env python3
"""R70: r69 payload + un-gate l4c_smu_get_imsi_req.
Patch: nop the 'bne.n 39240e' at 0x3923f0 (bytes d10d -> 00bf) so the
SMU imsi read+convert path always executes regardless of ctx[1317] gate.
If the SMU cache (at *(0xf278085c)+0x1b6, 8 bytes) holds the real IMSI
(populated by the now-working EPIN/app-status session), CIMI returns it.
"""
import struct, hashlib

d = bytearray(open("/tmp/r69-payload.bin", "rb").read())

site = 0x3923f0
w = struct.unpack_from("<H", d, site)[0]
assert w == 0xD10D, hex(w)   # bne.n +0x1e
struct.pack_into("<H", d, site, 0xBF00)  # nop
print("gate bne nopped @", hex(site))

open("/tmp/r70-payload.bin", "wb").write(bytes(d))
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r70.img", "wb").write(bytes(hdr) + bytes(d))
print("r70 packed:", 64 + len(d), "sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
