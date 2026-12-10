# Round 161 — FINAL RESULTS (modem-ver-161)

## The chain has fallen — all static assert gates defeated
r161 build = BandNone:=Band1 (events) + RX/TX DATA + TPC
copied from Band1 (HTC rows) into BandNone + force-USIM.

Suppression stack (all single-verified sites from r161
disasm):
- ephy stub callers: 85@0x1eb102, 92@0x1eb3a2, 99@0x1eb3da,
  135@0x1eb464, 129@0x1eb776 (all 'bl', cut)
- 387 emitter #1: 0x69cfba block (10B cut)
- 387 emitter #2 (LAST static): 0x1c77a6 (movw r2,#387+ldr+bl
  0x1aeaf0; 10B cut)

## Progression (TTF of first assert per build)
| build | first assert | note |
|-------|-------------|------|
| r97-era | 387 @ 8s | the old wall |
| r161 base | ephy:85 @ ~735s | 529 GONE (data tables!) |
| r161b | 387 @ 808s | ephy gone; 387 late |
| r161c | 387 @ 888s | even with last emitter cut |

## Interpretation
1. 529 never returned after the data-table fix — CONFIRMED
   the DSP walk now has events+data+TPC.
2. 387's TTF stretched 8s → 888s (111x): the walk goes
   further with every table class filled. The remaining 387
   is NOT from the static emitters (cut) — it's runtime-fed
   (like 529 was), from a check the EE runs AFTER a DSP
   record arrives. It now only triggers when a specific
   deeper DSP stage completes (~15min in).
3. SIM still NOT_READY at 13.5min. The DSP walk hasn't
   completed; r50's MOLY-generic build registered home at
   5-12min with 0 RSSI, so our remaining blocker is one more
   table class OR the 387-check aborting RF-on.

## Next round options (r162)
A. Identify the runtime 387 record source: the EE resolves
   'mml1_rf_mipi.c' + 387 from a record ID sent by DSP/ARM —
   find the EE resolver table (IDs → file/line pairs) and
   cut the 387 entry (like the b4 'bx lr' trick but on the
   resolver).
B. Find remaining NULL tables the DSP needs (AFC DAC/CAP,
   GPIO detect, AuxADC) — fill from Band1 equivalents.
C. Compare against r50's 12-min registered boot: what did
   r50 NOT have that we do (force-USIM?) — maybe force-USIM
   blocks registration (USIM AID select loop?).

NEXT: C first (5-min check: build r161d without force-USIM,
see if registration returns) — cheapest high-info test.
