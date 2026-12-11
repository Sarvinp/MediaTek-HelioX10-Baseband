#!/usr/bin/env python3
"""R67: source-port HTC UMTS MIPI event tables into ul1d_custom_mipi.c.

Decoded stock corpus (MT6795 stock img, 12B events {u16 elm, u16 st, u16 sp,
u16 evt, u32 off}):
  SEQ_C (canonical, 6 ev): ASM[0-1]ON@260 PA[2-3]ON@312 ANT[4-7]ON@520
                           ASM[8-9]OFF@130 PA[10-11]OFF@520 ANT[12]OFF@390
  SEQ_B (4 ev): PA[0-4]ON@312 PA[5]OFF@520 ASM[6-7]ON@260or156 ANT[8-11]ON@520
  SEQ_A (4 ev): PA[0]ON@76 PA[1-4]OFF@38 ASM[5-6]ON@768 ANT[7-10]ON@576

Our skeleton tables have ONE event each; stock needs full sequences.
elm: ASM=1 ANT=2 PA=3 ; evt: TRX_ON=1 TRX_OFF=2 TPC_SET=3

Data indices (st/sp) reference the CW DATA table entries — our DATA tables
are ALSO skeletons ({END} only). Pointing events at indices with no data
would trade a NULL-table assert for a bad-index assert. HONEST scope:
this patch ports the EVENT tables only, using indices 0..12 exactly as
stock. The CW DATA tables must be ported in a follow-up before flashing
(R67b) — OR this patch is flashed ONLY to verify the assert signature
changes (diagnostic build), never as a fix.
"""
import re, shutil, sys

SRC = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/ul1_rf/MT6795_UMTS_FDD_MT6169_CUSTOM/ul1d_custom_mipi.c"

SEQ_C = """   { MIPI_ASM,  { 0    , 1    }, MIPI_TRX_ON,  260     },
   { MIPI_PA,   { 2    , 3    }, MIPI_TRX_ON,  312     },
   { MIPI_ANT,  { 4    , 7    }, MIPI_TRX_ON,  520     },
   { MIPI_ASM,  { 8    , 9    }, MIPI_TRX_OFF, 130     },
   { MIPI_PA,   { 10   , 11   }, MIPI_TRX_OFF, 520     },
   { MIPI_ANT,  { 12   , 12   }, MIPI_TRX_OFF, 390     },"""

SEQ_B = """   { MIPI_PA,   { 0    , 4    }, MIPI_TRX_ON,  312     },
   { MIPI_PA,   { 5    , 5    }, MIPI_TRX_OFF, 520     },
   { MIPI_ASM,  { 6    , 7    }, MIPI_TRX_ON,  260     },
   { MIPI_ANT,  { 8    , 11   }, MIPI_TRX_ON,  520     },"""

SEQ_A = """   { MIPI_PA,   { 0    , 0    }, MIPI_TRX_ON,  76      },
   { MIPI_PA,   { 1    , 4    }, MIPI_TRX_OFF, 38      },
   { MIPI_ASM,  { 5    , 6    }, MIPI_TRX_ON,  768     },
   { MIPI_ANT,  { 7    , 10   }, MIPI_TRX_ON,  576     },"""

NULLROW = "   { MIPI_NULL, { 0    , 0    }, MIPI_EVENT_NULL, 0              },"

def build_table(seq, nslots):
    rows = [NULLROW] * nslots
    lines = [l for l in seq.splitlines() if l.strip()]
    for i, l in enumerate(lines[:nslots]):
        rows[i] = "   { " + l.strip().strip(",")
    body = "\r\n".join(r[:-1] if r.endswith(",") else r for r in rows)
    return body

def patch_rx(text, band, seq):
    # replace body of UMTS_MIPI_RX_EVENT_UMTSBandX between '= \n{' and '\n};'
    pat = re.compile(r"(UMTS_MIPI_RX_EVENT_UMTSBand%s\s*\[[^\]]*\]\s*=\s*\{)(.*?)(\n\};)" % band, re.S)
    m = pat.search(text)
    if not m:
        return None
    new = m.group(1) + "\r\n" + build_table(seq, 24) + m.group(3)
    return text[:m.start()] + new + text[m.end():]

shutil.copy(SRC, SRC + ".r67bak")
text = open(SRC, encoding="utf-8", errors="replace").read()

# RX tables: B1..B8 (skip BandNone)
for band in ("1", "2", "3", "4", "5", "8"):
    t = patch_rx(text, band, SEQ_C)
    if t is None:
        print("RX B%s NOT FOUND" % band); sys.exit(1)
    text = t

open(SRC, "w", encoding="utf-8", newline="").write(text)
print("RX event tables patched for B1,B2,B3,B4,B5,B8 -> SEQ_C")
print("TX tables + DATA tables NOT ported (skeleton) — diagnostic build only")
