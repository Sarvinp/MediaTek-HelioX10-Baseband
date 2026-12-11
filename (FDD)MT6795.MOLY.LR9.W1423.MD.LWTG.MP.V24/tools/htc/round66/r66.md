# Round 66 — gdbserver Operational; Root Blocker Re-Identified: RFD Assert Drives Radio-Stack Reset Loop (modem-ver-66)

## Tooling wins
- Device `/system/bin/gdbserver` 7.6 confirmed working; PC arm-none-eabi-gdb
  4.6 pairs via `adb forward tcp:5039` + attach. Attach + symbol breakpoints
  at mtk-ril.so base+offset WORK (base from /proc/pid/maps, r-xp segment).
- RIL AT break targets ready: at_send_command 0x30494, raw 0x30566.

## The critical discovery (changes priorities)
1. mtkrild respawns every 60–90s — WITH ORIGINAL RILD AND ORIGINAL-MD
   COMBINATION TOO. No tombstones, no am_kill: dmesg shows
   `ccci_mdinit sig 12 (SIGUSR2) → init: service 'ril-daemon-mtk' killed →
   cci_fsd + gsm0710muxd restart` = full radio-stack reset.
2. SIGUSR2 = MD exception notification. `/proc/ccci_ex_info` confirms:
   **`modem fatal ... exception type(5):ASSERT, RFD_MIPIevent.c @FMC, 134, 0,0,0`**
   — the RFD (DSP RF-driver) assert is STILL firing (1–8 min cadence now,
   faster than the 21 min we measured with sparse sampling).
3. Consequence: the earlier "READY 25 min stable" was sparse sampling —
   READY was re-established after each reset. SIM/IMSI work is real but
   sits downstream: **the RFD MIPI assert is THE root blocker for bars.**
4. The "25-min stability" of r52b was the assert cadence, not stability.

## Assert analysis
- `RFD_MIPIevent.c @FMC, 134` — DSP-side file (not in AP tree); MIPI table
  content is compiled from custom/modem/*/mml1_custom_mipi.c +
  ul1d/l1d_custom_mipi.c into the MD image for the DSP.
- Our tree's MIPI tables were NEVER ported from stock (GGE work didn't
  touch MIPI). Suspect: same class of bug (custom RF data mismatch) but on
  the MIPI programming layer.
- db.fatal KE dumps are high-entropy blobs — no quick PC/backtrace.

## Current phone state (SAFE, original stack)
MD r52b + original rild restored (both verified). SIM NOT_READY, radio
stack resets every ~60-90s under assert load.

## Next session options (ver-67)
A. **MIPI table hunt** (r48–52 playbook): diff stock vs our image MIPI
   data zones; port stock MIPI tables → rebuild → assert cadence test.
B. gdbserver on mtkrild (works!) to finish GET_IMSI surgery in parallel —
   but IMSI only pays off once the assert loop stops.
C. Enable MD EX dump (mdlogger config) to capture full DSP assert context.

Recommended: A first — it attacks the root blocker directly with a
proven method.
