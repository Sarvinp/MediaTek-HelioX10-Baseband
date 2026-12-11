# Round 131 — Route 2 continuation: ATCI/USB AT routes dead-ended (modem-ver-131)

## Explored this round
- atcid daemon: starts (2 copies) but binds USB serial ports
  (ttyGS0/ttyGS1 = external-test-equipment AT channel), NOT the
  modem AT channels. Writing AT commands to ttyGS0 goes nowhere
  (no USB host on the other side). Killed both copies.
- ttyC1 remains exclusive-busy (driver-level, no fd holder
  visible) — the modem ATCI channel can't be opened from shell.
- IPhoneSubInfo binder sweep: IMSI txns return null (framework
  never had the IMSI — consistent with the whole picture).

## Where the AID hunt stands
The framework's garbage AID (6A82) originates inside MTK RIL: it
pulls the AID from MD SIM state that was never initialized. To
fix AD-side we'd need to patch mtk-ril.so's AID handling — OR
find the card's real AID independently and patch it in.

## The card's real AID can be discovered WITHOUT the phone:
The AID for USIM ADF is standard-ish per operator/card vendor, but
the actual value can also be read from any previous full-logcat of
stock-boot sessions (before this project), OR from the SIM's EF_DIR
using a PC reader (user has SIM reader? unknown), OR from AT+CCHO
logs of stock boots.

## Session end state
- Phone: r97 READY, stable, all rollbacks clean.
- NVD backup: 134 files, verified (PC + server git).
- Tooling: JDK17 pipeline functional; r8.jar downloaded.
- Next-session options unchanged: (a) mtk-ril AID patch campaign,
  (b) stock NVD restore attempt using nvram_readonly_backup.img
  (5MB partition image, Aug 2026, pre-custom) — risky but now the
  fastest known route to stock boots, (c) PC SIM reader for AID.
