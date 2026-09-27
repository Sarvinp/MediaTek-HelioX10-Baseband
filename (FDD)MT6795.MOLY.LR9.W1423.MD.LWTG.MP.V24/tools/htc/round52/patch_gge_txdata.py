#!/usr/bin/env python3
"""R52: port stock GGE TX DATA ANT rows (7-11) into l1d_custom_mipi.c.

Our tables already have rows 0-6 matching stock (PA/PA/ASMx5). Stock adds ANT
rows 7-11 with multi-subband arfcn entries. Emit them, keeping MOLY enum names
where values map (0x78 etc = raw hex u32).
"""
import struct, pathlib, re

import json
CORP = json.load(open("/tmp/gge_txdata.json"))
BASES = {b: 0 for b in CORP}

def get_rows(band):
    return [tuple(r[:4]) + ([tuple(s) for s in r[4]],) for r in CORP[band]]

def sub_str(s):
    f, a, v = s
    if f == 0xFFFF:
        return "{ GGE_NULL_ARFCN, 0x00, 0x00 }"
    return "{ %d, 0x%02X, 0x%08X }" % (f, a, v)

PORT = {2: "GGE_MIPI_PORT1", 3: "GGE_MIPI_PORT0"}
USID = {3: "MIPI_USID_PA0", 1: "MIPI_USID_ASM0", 2: "MIPI_USID_ANT0"}
ELM = {3: "GGE_MIPI_PA", 1: "GGE_MIPI_ASM", 2: "GGE_MIPI_ANT", 0: "GGE_MIPI_NULL"}

def row_str(i, r):
    subs = ", ".join(sub_str(s) for s in r[4])
    return ("         {  /* %2d */  %-14s,  %-18s,  %-24s,%-14s , {  %s, }  },"
            % (i, ELM[r[0]], PORT.get(r[1], "GGE_MIPI_PORT1"), "GGE_MIPI_REG_W", USID.get(r[0], "MIPI_USID_INIT0"), subs))

SRC = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/l1_rf/MT6795_2G_MT6169_CUSTOM/l1d_custom_mipi.c"
text = pathlib.Path(SRC).read_bytes().decode("utf-8", errors="replace")

count = 0
for band, base in BASES.items():
    # find the band's TX data block: starts at '/* GGE_MIPI_CTRL_TABLE_<band>.mipi_tx_ctrl_table.mipi_txctrl_data[] */'
    anchor = "GGE_MIPI_CTRL_TABLE_%s.mipi_tx_ctrl_table.mipi_txctrl_data[] */" % band
    ai = text.find(anchor)
    if ai < 0:
        print("MISS", band)
        continue
    # block ends at the next '*/' comment close of the struct OR next table comment; find first '{ /*  7 */' row after ai and replace rows 7..11
    # locate rows by their '/*  N */' markers within the following ~40 lines
    seg_end = text.find("mipi_txmid_ctrl_table", ai)
    if seg_end < 0:
        seg_end = ai + 4000
    seg = text[ai:seg_end]
    # replace row 7..11 block: find '{  /*  7 */' up to '{  /* 12 */'
    m7 = re.search(r"\{  /\*  7 \*/.*?(?=\{  /\* 12 \*/)", seg, re.S)
    if not m7:
        print("no rows 7-11 block in", band)
        continue
    rows = get_rows(band)[7:12]
    newblock = "\r\n".join(row_str(7 + j, r) for j, r in enumerate(rows)) + "\r\n         "
    seg2 = seg[:m7.start()] + newblock + seg[m7.end():]
    text = text[:ai] + seg2 + text[seg_end:]
    count += 1
    print("patched", band, "TX data rows 7-11")

pathlib.Path(SRC).write_bytes(text.encode())
print("done:", count)
