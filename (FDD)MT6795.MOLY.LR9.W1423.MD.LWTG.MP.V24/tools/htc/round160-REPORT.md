# Round 160 — DSP MIPI table fix attempt + regression cycle
# (modem-ver-160)

## What was done
1. **Root-caused the r159 RFD_MIPIevent@FMC:134 assert** via
   server tree: r51 already knew this is DSP-side; the DSP
   MIPI walk needs non-NULL tables. r51e's FULL UMTS port
   (8bc19fb) was REVERTED in e0f4f98 after data-aborts.
2. **Minimal source fix (r160 build)**: instead of the full
   r51e port, copied Band1's HTC RX/TX event rows over the
   BandNone rows in ul1d_custom_mipi.c (the DSP walks
   BandNone first — NULL rows = its sanity assert).
   Rebuilt on server (m remake custom), packed, fetched:
   r160_bandnone_band1.img sha 195475a9.
3. Flash T+10.5: regressed to ephy:85 (fresh build lacks the
   13-site binary nop stack of r97_forceusim).
4. Derived the nop equivalents for the new layout (stub heads
   0x1ec474/0x1ec494/0x1ec4b4/0x1ec550; callers
   0x1eb102/0x1eb3a2/0x1eb3da/0x1eb776) + context-matched the
   4 r97 sites (mipi387 EE, gge2354, 529-pair).
5. **Two failed flashes** (my errors, owned):
   - r160_nops2 (sha e56613be): context-match offset formula
     was wrong (m+8-n instead of m+8) → nop'd 10B at 4776a0
     instead of 4776aa → PREFETCH ABORT loop.
   - r160_nops3 (sha e10e539b): "fixed" sites still caused
     UNDEFINE — the r97-derived 4776aa/2354c4 offsets don't
     transfer (code around them changed in rebuild).
6. **r160_epi_only (sha c40f7db9)**: ONLY the 4 decoded-bl
   ephy caller nops → clean boot back to mml1_rf_mipi.c:387
   (the known runtime-line assert; ephy family GONE via source
   layout shift + 4 nops).

## State (T+10.5)
- mml1:387 assert loop (8s cadence), SIM NOT_READY, RSSI 99.
- No data aborts / undefines with ephy-only nops. SAFE.

## Next
- Port the remaining r97 nops into the r160 build at their
  TRUE r160 addresses by re-deriving each from disassembly
  (not context match): the 387-emitter caller set + 529 pair.
  The 387 assert reappearing actually HELPS: its emitter is
  findable in the fresh image the same way as before (veneer
  call to 0x3fb... stubs).
- Then re-test the DSP behavior with BandNone:=Band1 tables
  (this round's source change is still unvalidated because
  asserts mask it — the DSP walk needs a boot WITHOUT the
  assert loop resetting MD every 8s).
