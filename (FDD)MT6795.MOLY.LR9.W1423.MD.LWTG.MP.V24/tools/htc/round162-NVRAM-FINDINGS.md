# Round 161 finding — NVRAM cal data status (modem-ver-161)

## NVRAM analysis (offline, no device writes)
- Pulled all 321 CALIBRAT records + raw nvram partition
  (mmcblk0p2, 5MB).
- 39 records are ALL-ZERO, 24 more are header-only (<1% data):
  EL5Q/R/S/T, EL54-5F, EL6I/J (2882/2402B each = MIPI/rfcal
  families), UL13/14/16/17/19/1A, ULB0/1, EL09, EL43-46,
  EL6C/D/G/H, EL3C/D/E/Q/R/S, MPA2, EL2Y_003.
- The DSP FMC walk needs exactly these (r51: NULL-table sanity
  check). BandNone:=Band1 in-image tables don't cover what the
  NVRAM-backed tables supply.
- Raw partition holds only ~6.5KB of real cal blobs (2-3
  records' worth) — the factory cal data for the other 39+ was
  LOST BEFORE this project started (not our damage; consistent
  with r51's 'stale EL4*' note).

## Consequence
The 529 gate cannot be fixed by restoring data we don't have.
No RUU/factory backup available for this device.

## Remaining viable paths to bars/IMSI
A. Make MD TOLERATE the null tables: find the FMC walk's
   NULL-check (DSP-side per r51 — but the assert EMITTER may
   be ARM-side: 'eventTable_p->mipi_data_s' handler at
   0x21ecxx region references the string block). Disasm the
   wrevent_mipi.c handler fn and neuter ITS assert call
   (careful: return values may matter, unlike 4776aa).
B. MOLY-generic tables: populate EL5Q-EL6J /data files with
   the DEFAULT values from a MOLY-generic device (the
   'MOLY-generic UMTS = stable r50 baseline' knowledge!) —
   r50 ran with MOLY-generic tables and REGISTERED. Find where
   r50's data came from (in-tree defaults?), write those to
   the /data NVRAM files (reversible, /data only, no radio
   config invented — defaults from the source tree).
C. HTC's own default NVRAM template: check MOLY tree
   custom/NVRAM or the HTC ruu_backup for EL5x defaults.

Path B is the most promising: r50 baseline = MOLY-generic
tables + registration worked. If the tree ships default
binaries for these NVRAM LIDs, writing them back is exactly
the 'stable baseline' state.
