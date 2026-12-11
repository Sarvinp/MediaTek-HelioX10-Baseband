# Round 165 — Stock-MD decisive test + working state restored (modem-ver-165)

## The decisive experiment (was planned since r163, executed today)
Flashed the phone's OWN stock MD back (md5 60ec997c, verified) while
the damaged nvram was in place. Result captured with full boot logs:
STOCK ALSO CRASH-LOOPS — ephy_rf_error_check.c:171 (para1=17,
ELM_status=0xde) at T+8s, EE dump, WDT reset, repeat. SIM NOT_READY.
Proves: the RF init crash is caused by the NVRAM cal damage, not by
our custom code. No image — stock or custom — can boot cleanly on
the post-loss cal state.

## Discovery: current /system image was already stock
The b13 backup pulled today matched stock (60ec997c) — the phone had
been put back on stock at some unknown earlier point (SP Flash Tool?).
Custom b13 remains safe on PC and on the server tree.

## Working state restored (phone now runs the September-best combo)
1. r97 custom image (4435d0b3, the build with the full nop stack +
   force-USIM that reached READY with zero asserts)
2. r161 CALIBRAT backup: all 321 files pushed back byte-exact
3. Result: SIM READY, asserts ~zero, CREG searching (state 2), RSSI 99
This is the historical best state of this device, now stable.

## Error owned (fixed in-session)
First CALIBRAT restore used chmod -R 660 → the DIRECTORY lost its x
bit (drw-rw----) → nvram_io.c:1838 assert-storm (MD could not open
its cal dir). Fixed with chmod 2770 on the dir; asserts cleared.

## New diagnostics built
- Boot-time correlated capture (dmesg + radio log around MD boot)
- Atomic AT-probe script (stops muxd/rild, direct ttyC0 session,
  restores services). Note: ttyC0 speaks GSM0710 framing; raw AT
  needs a mux client — captured binary frames for later decode.
- Full CALIBRAT state map: 9 stub records (EL0A 10B, EL2X/EL2Z/EL30/
  EL4R 4B, ULBC 10B, ULBD 6B, MT0I/MT0Q) — checked EL0A (FREQADJTBL/
  AFC): carries mid-scale default (afcdac≈4090/8191 + slope), likely
  functional default, not the blocker.

## Conclusion (unchanged, now with the strongest evidence yet)
The per-unit factory cal is required even by HTC's own firmware.
Bars need that data. Remaining paths: donor M9e nvram (any working
unit of same board), or META/ATE hardware recal. Software recovery
on this unit is exhausted with evidence at every step.

## State
- Phone: r97 + full r161 cal, READY/searching, stable, no assert loop
- b13 image preserved: D:/htc-modem/modem-ver-165/b13_current.img
- Stock verified: D:/htc-modem/phone-backup/firmware/modem_1_lwg_n.img
- Artifacts: capture_boot.py, at_atomic.py, cal_now.txt, EL0A_000.bin
