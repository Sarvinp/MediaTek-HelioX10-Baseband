#!/usr/bin/env python3
"""R72 pack: fresh BIN (thunk v2 @0x6a7184, issues l4c_smu_read_sim_req
fill on empty cache) + r68/69/70/71 patch set re-applied with byte asserts:
- 18 ephy nops (symbol)
- mml1 asserts 384/387 (byte-exact patterns -> blx nop)
- 5 wrevent assert nops (f3ca check)
- fix2 FE01 gate (pattern)
- ungate l4c_smu_get_imsi_req (bne d10d @0x3923f0 -> nop)
- cimi BL @0x3b2138 -> htc_cimi_read_imsi_thunk (0x6a7185)
"""
import struct, hashlib, subprocess

ROOT = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24"
ELF = ROOT + "/build/LCSH6795_LWT_L/LWG/bin/LCSH6795_LWT_L_MDBIN_PCB01_MT6795_S00.elf"
BIN = ROOT + "/build/LCSH6795_LWT_L/LWG/bin/LCSH6795_LWT_L_MDBIN_PCB01_MT6795_S00.MOLY_LR9_W1423_MD_LWTG_MP_V24.bin"

syms = subprocess.run(["readelf", "-sW", ELF], capture_output=True, text=True).stdout
funcs = {}
for l in syms.splitlines():
    p = l.split()
    if len(p) >= 8 and p[3] == "FUNC":
        try:
            funcs.setdefault(p[7], int(p[1], 16) & ~1)
        except Exception:
            pass

d = bytearray(open(BIN, "rb").read())

names = ["EPHY_ErrorCheck_Data_Seq_Type", "EPHY_ErrorCheck_SubFreq_Lower_Bound", "EPHY_ErrorCheck_SubFreq_Upper_Bound",
"EPHY_ErrorCheck_SubFreq_Zero", "EPHY_ErrorCheck_SubFreq_Max", "EPHY_ErrorCheck_TPC_Data_Num", "EPHY_ErrorCheck_IMM_Data_Num",
"EPHY_ErrorCheck_TPC_ELM_Type", "EPHY_ErrorCheck_TRx_Event_Type", "EPHY_ErrorCheck_TRx_Event_Data_Num",
"EPHY_ErrorCheck_TPC_Event_Data_Num", "EPHY_ErrorCheck_MAX_Event_Data_Num", "EPHY_RF_CheckSplitIndTable",
"EPHY_RF_CheckRFMipiDataTable", "EPHY_RF_CheckRFMipiBypassDataTable", "ephy_check_subband_MipiDataTable",
"ephy_check_subband_MipiTpcSectionData.part.5", "EPHY_ErrorCheck_Subband_MipiTpcSectionData"]
for nm in names:
    d[funcs[nm]:funcs[nm]+2] = struct.pack("<H", 0x4770)
print("ephy nops:", len(names))

# mml1 (byte-exact patterns this build)
gd = funcs["MML1_MIPI_Gen_Data"]
cnt = 0
for i in range(gd, gd + 200, 2):
    w = struct.unpack_from("<H", d, i)[0]
    w2 = struct.unpack_from("<H", d, i+2)[0]
    if (w, w2) in ((0xF44F, 0x72C0), (0xF240, 0x1283)):
        for j in range(i+4, i+16, 2):
            wj = struct.unpack_from("<H", d, j)[0]
            if wj == 0xF784:
                d[j:j+4] = bytes.fromhex("00bf00bf")
                cnt += 1
                break
assert cnt == 2, cnt
print("mml1 nops: 2")

for site in (0x305d6, 0x30714, 0x30746, 0x30778, 0x30816):
    w = struct.unpack_from("<H", d, site)[0]
    assert w == 0xF3CA, (hex(site), hex(w))
    d[site:site+4] = bytes.fromhex("00bf00bf")
print("wrevent nops: 5")

ui = funcs["usim_initialization"]
pat = bytes.fromhex("4ff60163" + "b4f87825")
i = bytes(d).find(pat, ui, ui + 6000)
assert i >= 0
d[i+4:i+8] = bytes.fromhex("4ff60162")
print("fix2 ok")

# ungate
site = 0x3923f0
w = struct.unpack_from("<H", d, site)[0]
assert w == 0xD10D, hex(w)
struct.pack_into("<H", d, site, 0xBF00)
print("ungate ok")

# cimi BL -> thunk v2
site = 0x3b2138
w = struct.unpack_from("<H", d, site)[0]
assert (w & 0xF800) == 0xF000, hex(w)
thunk = funcs["htc_cimi_read_imsi_thunk"] | 1
off = thunk - (site + 4)
u = off >> 1
S = (u >> 23) & 1
I1 = (u >> 22) & 1
I2 = (u >> 21) & 1
imm10 = (u >> 11) & 0x3FF
imm11 = u & 0x7FF
J1 = (I1 ^ 1 ^ S) & 1
J2 = (I2 ^ 1 ^ S) & 1
h1 = 0xF000 | (S << 10) | imm10
h2 = (0b11 << 14) | (J1 << 13) | (1 << 12) | (J2 << 11) | imm11
struct.pack_into("<HH", d, site, h1, h2)
print("cimi BL ->", hex(thunk))

open("/tmp/r72-payload.bin", "wb").write(bytes(d))
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r72.img", "wb").write(bytes(hdr) + bytes(d))
print("r72 packed:", 64 + len(d), "sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
