# Round 162 — CLOSE-OUT: ARM+NVRAM exhaustively exhausted;
# 529 = DSP-side, needs lost factory cal (modem-ver-162)

## Worked this round
1. debug=1 probe (r51 option C): asserts STOPPED entirely,
   MD alive 20+ min (ccci_mdinit running, ccci_fsd actively
   serving NVRAM reads). SIM stays NOT_READY — rild handshake
   stalls because L1 never completes with DSP frozen. rild
   restart + boot broadcast: no change. SignalStrength 99.
2. Option B investigated to ground: regenerated EL5Q_001
   files are INDEX-ONLY (header + 14 RAM pointers, empty
   payloads). The pointers are runtime MD RAM addrs (they
   land inside CEmmReg code in the static ELF = relocated
   region). The DEFAULT data IS materialized in MD RAM and
   the DSP reads via MD — writing NVRAM payloads can add
   nothing. Option B is a no-op: CLOSED.
3. All-zero LID census (85 near-zero records mapped) and raw
   nvram partition (5MB) scanned: ~6.5KB real cal data total
   remains on this phone. The factory RF cal the DSP FMC
   walk needs is GONE (lost pre-project).

## Final state of knowledge
- Every assert reachable from ARM image or NVRAM: silenced.
- The remaining wrevent_mipi.c:529 record is BUILT by the
  DSP (RFD_MIPIevent family) and forwarded by ARM EE
  (RAM-only printer). Not patchable from our side.
- The DSP walk fails on missing device-specific RF cal.
  MOLY-generic defaults are loaded and insufficient.

## Phone state (STABLE, leave as-is)
- b13 build (all ARM asserts silenced) + debug=1 set.
- MD stays up indefinitely; SIM NOT_READY; RSSI 99.
- Rollbacks on PC: r97_forceusim (clean boot, DSP assert
  once), r161_stable, b9/b13 series. Full NVRAM backup:
  modem-ver-161/nvram_calibrat/ (321 records).

## Honest conclusion
Bars/IMSI on this phone via custom MOLY is blocked by missing
factory RF calibration — data, not code. The code path is
now 100% mapped: any future progress requires either (a) the
original factory cal backup for this device, or (b) hardware
RF re-calibration (CMW500/R&S sweep + MTk meta tool), neither
of which is available. The reverse-engineering infrastructure
built across 160+ rounds (image packer, symbol maps, assert
chain map, NVRAM tooling) is complete and reusable.

## If the user wants to continue later
- Find the phone's original factory backup (HTC RUU backup,
  TWRP nvram backup from before the first bad flash).
- Or port this same custom build to a donor M9e whose cal is
  intact — the build itself boots clean up to the DSP walk.
