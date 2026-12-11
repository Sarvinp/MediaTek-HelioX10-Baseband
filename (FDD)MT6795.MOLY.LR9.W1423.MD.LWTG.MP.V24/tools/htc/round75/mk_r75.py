#!/usr/bin/env python3
"""R75 pack: fresh BIN + verified patch set + STUB REDIRECT:
l4c_smu_read_sim_lrsp stub @0x6a6f86 (6B: b082 b002 4770) replaced with
B.W htc_read_sim_lrsp_impl + nop. Verify by disasm after splice."""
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

# CIMI BL -> thunk
site = 0x3b2138
thunk = funcs["htc_cimi_read_imsi_thunk"] | 1
u = (thunk - (site + 4)) >> 1
S = (u >> 23) & 1; I1 = (u >> 22) & 1; I2 = (u >> 21) & 1
J1 = (I1 ^ 1 ^ S) & 1; J2 = (I2 ^ 1 ^ S) & 1
h1 = 0xF000 | (S << 10) | ((u >> 11) & 0x3FF)
h2 = (0b11 << 14) | (J1 << 13) | (1 << 12) | (J2 << 11) | (u & 0x7FF)
struct.pack_into("<HH", d, site, h1, h2)
print("cimi BL ->", hex(thunk))

# STUB REDIRECT: l4c_smu_read_sim_lrsp (6B) -> htc_read_sim_lrsp_impl
stub = funcs["l4c_smu_read_sim_lrsp"]
impl = funcs["htc_read_sim_lrsp_impl"] | 1
assert d[stub:stub+6] == bytes.fromhex("82b002b07047"), d[stub:stub+6].hex()
off = impl - (stub + 4)
u = off >> 1
assert -(1 << 11) <= u < (1 << 11), u   # B.W T4 range ±2KB? T4 = ±16MB; T2 b.w = ±2KB? encoding B.W T4 covers ±16MB
# use T4 encoding (f000+8xx pair, unconditional 11 in hw2)
S = (u >> 23) & 1; I1 = (u >> 22) & 1; I2 = (u >> 21) & 1
J1 = (I1 ^ 1 ^ S) & 1; J2 = (I2 ^ 1 ^ S) & 1
h1 = 0xF000 | (S << 10) | ((u >> 11) & 0x3FF)
h2 = (0b10 << 14) | (J1 << 13) | (J2 << 11) | (u & 0x7FF)   # B.W: hw2 10x1...
# canonical B.W second halfword: 10 J1 1 J2 imm11
h2 = (0b10 << 14) | (J1 << 13) | (1 << 12) | (J2 << 11) | (u & 0x7FF)
struct.pack_into("<HH", d, stub, h1, h2)
d[stub+4:stub+6] = bytes.fromhex("00bf")  # nop in tail
print("stub redirect @", hex(stub), "->", hex(impl))

open("/tmp/r75-payload.bin", "wb").write(bytes(d))
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r75.img", "wb").write(bytes(hdr) + bytes(d))
print("r75 packed:", 64 + len(d), "sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
