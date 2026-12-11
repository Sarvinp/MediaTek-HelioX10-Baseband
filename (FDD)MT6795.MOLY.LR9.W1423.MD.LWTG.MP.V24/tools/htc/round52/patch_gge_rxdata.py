#!/usr/bin/env python3
"""R52b: port stock GGE RX DATA rows 3-9 into l1d_custom_mipi.c (server side).

Reads /tmp/gge_rxdata.json {hexbase: rows}. Band map by arfcn0:
 124->GSM900, 810->PCS1900, 885->DCS1800, 251->GSM850
Replaces rows 3..9 in each band's mipi_rxctrl_data block.
"""
import json, pathlib, re

CORP = json.load(open("/tmp/gge_rxdata.json"))
ARF = {124: "GSM900", 810: "PCS1900", 885: "DCS1800", 251: "GSM850"}
BYBAND = {}
for base, rows in CORP.items():
    BYBAND[ARF[rows[0][4][0][0]]] = rows

PORT = {2: "GGE_MIPI_PORT1", 3: "GGE_MIPI_PORT0"}
USID = {3: "MIPI_USID_PA0", 1: "MIPI_USID_ASM0", 2: "MIPI_USID_ANT0", 0: "MIPI_USID_INIT0"}
ELM = {3: "GGE_MIPI_PA", 1: "GGE_MIPI_ASM", 2: "GGE_MIPI_ANT", 0: "GGE_MIPI_NULL"}

def sub_str(s):
    f, a, v = s
    if f == 0xFFFF:
        return "{ GGE_NULL_ARFCN, 0x00, 0x00 }"
    return "{ %d, 0x%02X, 0x%08X }" % (f, a, v)

def row_str(i, r):
    subs = ", ".join(sub_str(s) for s in r[4])
    return ("         {  /* %2d */  %-14s,  %-18s,  %-24s,%-14s , {  %s, }  },"
            % (i, ELM[r[0]], PORT.get(r[1], "GGE_MIPI_PORT1"), "GGE_MIPI_REG_W", USID.get(r[0], "MIPI_USID_INIT0"), subs))

SRC = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/l1_rf/MT6795_2G_MT6169_CUSTOM/l1d_custom_mipi.c"
text = pathlib.Path(SRC).read_bytes().decode("utf-8", errors="replace")

count = 0
for band, rows in BYBAND.items():
    anchor = "GGE_MIPI_CTRL_TABLE_%s.mipi_rx_ctrl_table.mipi_rxctrl_data[] */" % band
    ai = text.find(anchor)
    if ai < 0:
        print("MISS", band)
        continue
    seg_end = text.find(".mipi_tx_ctrl_table", ai)
    seg = text[ai:seg_end]
    m3 = re.search(r"\{  /\*  3 \*/.*?(?=\{  /\* 10 \*/)", seg, re.S)
    if not m3:
        print("no rows 3-9 block in", band)
        continue
    newblock = "\r\n".join(row_str(3 + j, tuple(r[:4]) + ([tuple(s) for s in r[4]],)) for j, r in enumerate(rows[3:10])) + "\r\n         "
    seg2 = seg[:m3.start()] + newblock + seg[m3.end():]
    text = text[:ai] + seg2 + text[seg_end:]
    count += 1
    print("patched", band)

pathlib.Path(SRC).write_bytes(text.encode())
print("done:", count)
