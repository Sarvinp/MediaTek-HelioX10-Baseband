# Round 67 — Stock UMTS MIPI Corpus Decoded; Source Port Staged (modem-ver-67)

## Why no bars (root cause chain, verified)
1. RFD_MIPIevent.c@FMC:134 DSP assert every 1–8 min → full radio-stack
   reset (R66) — no camping possible.
2. Our UMTS MIPI EVENT tables are SKELETONS: 1 event (ASM TRX_ON) per
   table, 23 NULL slots. Stock: full 4–6 event sequences
   (ASM/PA/ANT × ON/OFF with timings).
3. Our UMTS MIPI CW DATA tables (INITIAL/SLEEP) are skeletons too
   ({END} only) — the DSP has NOTHING to program.

## Decoded stock corpus (12B events {u16 elm, u16 st, u16 sp, u16 evt, u32 off})
- SEQ_C canonical 6-ev @0x8ab930/0x8a33dc/0x8a73a4:
  ASM[0-1]ON@260 PA[2-3]ON@312 ANT[4-7]ON@520 ASM[8-9]OFF@130
  PA[10-11]OFF@520 ANT[12]OFF@390
- SEQ_B 4-ev @0x8a1abc/0x8a71dc/0x8abce4 (PA-first):
  PA[0-4]ON@312 PA[5]OFF@520 ASM[6-7]ON@260/156 ANT[8-11]ON@520
- SEQ_A 4-ev @0x8926d4+948..1268 (inside UMTS data zone, 4 copies):
  PA[0]ON@76 PA[1-4]OFF@38 ASM[5-6]ON@768 ANT[7-10]ON@576
- Data indices run 0..12 → the CW DATA tables must have 13 entries.
- Stock DATA expand rows decoded (addr=0x20004 style + PA_SECTION_DATA
  markers 0x10000000+n), corpus saved (/tmp/htc_umts_mipi_corpus.json,
  copy at /root/corpus_r67.json).
- Enums verified against our header: ASM=1 ANT=2 PA=3; ON=1 OFF=2 TPC=3;
  US2CHIPCNT(us)=us*3.84 (200→768 confirmed in our compiled img).
- Our compiled RX tables located in our img @0x83ed8c (B1) — 288B each.

## 2G status
GGE MIPI tables were already source-ported in R50/R52 (tree comments
"R50:" in l1d_custom_mipi.c pointer arrays) — UMTS was the gap.

## Staged, NOT applied (needs explicit OK)
- /tmp/port_umts_mipi_r67.py: patches RX event tables B1..B8 in
  ul1d_custom_mipi.c to SEQ_C (backup .r67bak auto-created)
- HONEST LIMITATION: DATA/CW tables still skeletons — events would
  reference data indices 0..12 that don't exist yet. Options:
  (a) port DATA tables too before building (correct path, more decode),
  (b) flash events-only as DIAGNOSTIC to see if assert signature changes.
- No tree write / build / flash performed without approval.

## Phone
Unchanged: r52b MD + original rild, safe.
