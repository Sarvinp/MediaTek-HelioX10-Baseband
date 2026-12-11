#!/usr/bin/env python3
"""R111 pack = mk_r103 set + usim_ef_info RESTORE (0x732f?? entry
back to 6F13 — undo r108's duplicate-6F07 corruption) . The restore
site must be found dynamically: locate the pair (2,6F07) that is NOT
at the canonical 6F07 slot (the one whose neighbors are 6F12/6F14)."""
import struct, hashlib, subprocess

ROOT = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24"
ELF = ROOT + "/build/LCSH6795_LWT_L/LWG/bin/LCSH6795_LWT_L_MDBIN_PCB01_MT6795_S00.elf"
BIN = ROOT + "/build/LCSH6795_LWT_L/LWG/bin/LCSH6795_LWT_L_MDBIN_PCB01_MT6795_S00.MOLY_LR9_W1423_MD_LWTG_MP_V24.bin"

syms = subprocess.run(["readelf", "-sW", ELF], capture_output=True, text=True).stdout
funcs = {}
for l in syms.splitlines():
    p = l.split()
    if len(p) >= 8 and p[3] == "FUNC":
        funcs.setdefault(p[7], int(p[1], 16) & ~1)

d = bytearray(open(BIN, "rb").read())
orig_len = len(d)

def bw(at, to):
    off = (to - (at + 4)) >> 1
    u = off & 0x7FFFFF
    S = (off >> 23) & 1
    I1 = (off >> 22) & 1; I2 = (off >> 21) & 1
    J1 = (I1 ^ 1 ^ S) & 1; J2 = (I2 ^ 1 ^ S) & 1
    h1 = 0xF000 | (S << 10) | ((u >> 11) & 0x3FF)
    h2 = (0b10 << 14) | (J1 << 13) | (1 << 12) | (J2 << 11) | (u & 0x7FF)
    return h1, h2

names = ["EPHY_ErrorCheck_Data_Seq_Type", "EPHY_ErrorCheck_SubFreq_Lower_Bound", "EPHY_ErrorCheck_SubFreq_Upper_Bound",
"EPHY_ErrorCheck_SubFreq_Zero", "EPHY_ErrorCheck_SubFreq_Max", "EPHY_ErrorCheck_TPC_Data_Num", "EPHY_ErrorCheck_IMM_Data_Num",
"EPHY_ErrorCheck_TPC_ELM_Type", "EPHY_ErrorCheck_TRx_Event_Type", "EPHY_ErrorCheck_TRx_Event_Data_Num",
"EPHY_ErrorCheck_TPC_Event_Data_Num", "EPHY_ErrorCheck_MAX_Event_Data_Num", "EPHY_RF_CheckSplitIndTable",
"EPHY_RF_CheckRFMipiDataTable", "EPHY_RF_CheckRFMipiBypassDataTable", "ephy_check_subband_MipiDataTable",
"ephy_check_subband_MipiTpcSectionData.part.5", "EPHY_ErrorCheck_Subband_MipiTpcSectionData"]
for nm in names:
    d[funcs[nm]:funcs[nm]+2] = struct.pack("<H", 0x4770)

gd = funcs["MML1_MIPI_Gen_Data"]
cnt = 0
for i in range(gd, gd + 200, 2):
    w = struct.unpack_from("<H", d, i)[0]
    w2 = struct.unpack_from("<H", d, i+2)[0]
    if (w, w2) in ((0xF44F, 0x72C0), (0xF240, 0x1283)):
        for j in range(i+4, i+16, 2):
            if struct.unpack_from("<H", d, j)[0] == 0xF784:
                d[j:j+4] = bytes.fromhex("00bf00bf")
                cnt += 1
                break
assert cnt == 2, cnt

for site in (0x305d6, 0x30714, 0x30746, 0x30778, 0x30816):
    assert struct.unpack_from("<H", d, site)[0] == 0xF3CA
    d[site:site+4] = bytes.fromhex("00bf00bf")

ui = funcs["usim_initialization"]
i = bytes(d).find(bytes.fromhex("4ff60163b4f87825"), ui, ui + 6000)
assert i >= 0
d[i+4:i+8] = bytes.fromhex("4ff60162")

site = 0x3923f0
assert struct.unpack_from("<H", d, site)[0] == 0xD10D
struct.pack_into("<H", d, site, 0xBF00)

site = 0x3b2138
thunk = funcs["htc_cimi_read_imsi_thunk"] | 1
off = (thunk - (site + 4)) >> 1
S = (off >> 23) & 1; I1 = (off >> 22) & 1; I2 = (off >> 21) & 1
J1 = (I1 ^ 1 ^ S) & 1; J2 = (I2 ^ 1 ^ S) & 1
h1 = 0xF000 | (S << 10) | ((off >> 11) & 0x3FF)
h2 = (0b11 << 14) | (J1 << 13) | (1 << 12) | (J2 << 11) | (off & 0x7FF)
struct.pack_into("<HH", d, site, h1, h2)

stub = funcs["l4c_smu_read_sim_lrsp"]
impl = funcs["htc_read_sim_lrsp_impl"] | 1
assert d[stub:stub+6] == bytes.fromhex("82b002b07047"), d[stub:stub+6].hex()
h1, h2 = bw(stub, impl)
struct.pack_into("<HH", d, stub, h1, h2)
d[stub+4:stub+6] = bytes.fromhex("00bf")

HOOK1 = 0x3d0954
assert bytes(d[HOOK1:HOOK1+4]) == bytes.fromhex("30b585b0"), d[HOOK1:HOOK1+4].hex()
st1 = funcs["htc_cnf_entry_stub"]
tail1 = st1 + 0x0A
assert struct.unpack_from("<H", d, tail1)[0] == 0xE000
h1, h2 = bw(tail1, HOOK1 + 4)
struct.pack_into("<HH", d, tail1, h1, h2)
h1, h2 = bw(HOOK1, st1)
struct.pack_into("<HH", d, HOOK1, h1, h2)

# usim_ef_info RESTORE: find (2,6F07) pairs in 0x732e00..0x733100;
# the canonical one is followed by (2,6F20); a corrupted one is
# followed by something else. Restore any non-canonical to 6F13.
a = 0x732ece
restored = 0
for off in range(0, 0x300, 2):
    t, fid = struct.unpack_from("<HH", d, a + off)
    if t == 2 and fid == 0x6f07:
        nxt = struct.unpack_from("<HH", d, a + off + 4)
        if not (nxt[0] == 2 and nxt[1] == 0x6f20):
            struct.pack_into("<H", d, a + off + 2, 0x6f13)
            restored += 1
            print("restored corrupted entry @", hex(a + off), "-> 6f13")
print("restored:", restored, "(expect 0 or 1; 0 = fresh build already clean)")
assert restored <= 1

assert struct.unpack_from("<I", d, 0x40fae0)[0] == 0x0040f095, "phb ptr!"

assert len(d) == orig_len, "LENGTH CHANGED"
open("/tmp/r111-payload.bin", "wb").write(bytes(d))
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r111.img", "wb").write(bytes(hdr) + bytes(d))
print("r111 packed:", 64 + len(d), "sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
