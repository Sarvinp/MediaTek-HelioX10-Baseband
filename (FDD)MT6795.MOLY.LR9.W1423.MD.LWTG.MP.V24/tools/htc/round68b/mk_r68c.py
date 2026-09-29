#!/usr/bin/env python3
"""R68c: CLEAN repack. r68's stale hardcoded nop sites (0x477678/0x477688,
0x305d6..0x30e08) landed on LIVE code in the new layout -> undefined
instruction exceptions. Rebuild payload from the fresh BIN with ONLY:
1. 18 ephy checker nops (symbol-resolved — safe)
2. mml1 assert nop at the CORRECT fresh sites 0x476cf0/0x476d00
   (verified by disasm: movw r2,#384/#387 ... blx kal_assert_fail_line)
3. fix2 FE01 gate (pattern-resolved)
NO hardcoded-offset patches.
"""
import subprocess, struct, hashlib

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
n = 0
for nm in names:
    v = funcs[nm]
    d[v:v+2] = struct.pack("<H", 0x4770)
    n += 1
print("ephy nops:", n)

# mml1 asserts at VERIFIED fresh sites
for site in (0x476cf0, 0x476d00):
    w = struct.unpack_from("<H", d, site)[0]
    assert w == 0xF784, (hex(site), hex(w))
    d[site:site+4] = bytes.fromhex("00bf00bf")
print("mml1 assert nops: 2 (correct sites)")

# fix2 gate
ui = funcs.get("usim_initialization")
pat = bytes.fromhex("4ff60163" + "b4f87825")
i = bytes(d).find(pat, ui, ui + 5000)
if i >= 0:
    d[i+4:i+8] = bytes.fromhex("4ff60162")
    print("fix2 applied @", hex(i+4))
else:
    print("fix2 NOT FOUND")

open("/tmp/r68c-payload.bin", "wb").write(bytes(d))
hdr = bytearray(open("/root/MediaTek-HelioX10-Baseband/stock_modem_1_lwg_n.img", "rb").read(64))
struct.pack_into("<I", hdr, 0x3C, len(d))
open("/tmp/r68c.img", "wb").write(bytes(hdr) + bytes(d))
print("r68c packed:", 64 + len(d), "sha:", hashlib.sha256(bytes(d)).hexdigest()[:16])
