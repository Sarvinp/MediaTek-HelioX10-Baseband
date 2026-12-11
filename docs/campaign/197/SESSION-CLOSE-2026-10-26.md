# Round 197 — Session Close (Oct 26 night)

## State at close (all verified)

| Item | State |
|---|---|
| Phone firmware | **r196c** (`1de3c148e96e32f78128fb093f7530cc`), md5 confirmed on device |
| Phone condition | Stable 28+ min, no reboot loop, no watchdog |
| CALIBRAT | **320/320 records** restored (from Oct 24 pull), `radio:radio 660` |
| NVD_DATA | **134/134 records** restored (from Oct 21 snapshot), `radio:radio 660` |
| Raw mmcblk0p2 | Clean — byte-identical to Oct 24 dump (r181's "raw corrupted" theory debunked) |
| Bars | None — `wrevent_mipi.c:529` (0,0,0) asserts every ~9 s in UMTS/RF bring-up |

## What r196c achieved (firsts for the custom modem)

1. `+EIND: 64` **and** `+EIND: 128` emitted (bitmap-gate NOP + splice on `l4ctcm_start_cnf_hdlr`'s BL at VA 0x3E7C2C)
2. muxd: no more 128-timeout watchdog loop — enters mux mode, all 12 logical channels allocated
3. RILD connected, AT frames flowing over `/dev/pts` — modem speaks
4. Custom build survives hours instead of crash-looping

r196c image diff = 52 bytes vs r190, 4 regions, all decode-verified:
- Edit 1: NOP `bpl` @0x3A1EE0 in `l4c_at_ready_rind` (un-gate EIND:128 bitmap check)
- Edit 2: splice @0x1E9DE0 (dead `EPHY_RF_READ_NVRAM_DATA_ALL` body): `push {r4,lr}; bl tcm_ready; port=42 via rmmi_ptr_g@0xF32747E0; bl at_ready; restore; pop {r4,pc}`; BL redirect @0x3E7C2C
- Edit 3: LR-safe sim_ready trampoline @0x1EA224 (fixes r190's BX LR infinite loop)

**Process lesson:** opencode's r196b had the redirect encoded as B.W (bits15:14=10) instead of BL (11) — infinite-loop-by-construction. Caught by independent byte decode. Rule: decode the FULL instruction class (prefix + bit12), never bit12 alone.

## The A/B result (decisive)

| Boot | NVRAM | Image | Result |
|---|---|---|---|
| Oct 26 ~21:20 | fresh clean regen | stock 60ec997c | **zero asserts, registered, bars** |
| Oct 26 ~21:35 | same clean regen | r196c | `:529` every ~9 s from RF bring-up |

→ `:529` is **custom-build-specific**. Not NVRAM (both record sets restored byte-exact; raw partition clean; fresh daemon regen). Not ownership (radio:radio 660 verified).

Also learned: `:529` never fired on r190 because the muxd deadlock prevented the modem from ever reaching RF-init. r196c unblocked the modem *into* this wall.

LTE-only RAT test: FAILED to stop `:529` — UMTS L1 initializes regardless of RAT preference on this platform. No shortcut.

## NEXT SESSION — the UMTS/WCDMA MIPI table transplant (the road to custom bars)

Goal: stock-exact UMTS/WCDMA MIPI tables in the custom source, same as the LTE transplant (commit `1253ff1`).

1. **Source of truth:** `real-phone-backup\firmware\stock_verified_20261021\` (modem `60ec997c`, DSP `69420b60`, MD5S.txt). DO NOT use the old mislabeled `real-phone-backup\firmware` folder (custom-era DSP).
2. Extract stock's UMTS/WCDMA MIPI tables from the stock image (decode MD1 section packing; the ULM*/UL1* LID namespace maps the record families; wrevent_mipi.c is the consumer — UL1T MIPI RxEvt LIDs 1039-1043 per DECODE-STATE).
3. Diff against the custom tree's UMTS tables (generic MOLY tables with NULL/zero entries where HTC stock has real rows).
4. Transplant **byte-exact** — the r174 lesson: row content AND sizes AND NULL terminators. The ":135 era" was caused by a hand-derived "stock pattern" shortcut; never repeat it.
5. Clean rebuild on 172.16.150.217 (FORCE_GEN), binary-verify diff, flash on user OK.
6. Acceptance: `:529` gone on r19x, Voice Regist 1, ServiceState 0, IR-MCI.

## Evidence archive

- `modem-ver-197\r196c_529_evidence\` — full radio log, dmesg, props/telephony dump from the clean-NVRAM assert-boot, image md5 receipt
- `modem-ver-197\cal_now\` — pre-restore CALIBRAT state (100 files, rollback snapshot)
- `modem-ver-197\dmesg_*.txt` — the full assert-history series across tonight's restore steps
- References: `modem-ver-176\nvram-pull\CALIBRAT_pull` (320), `real-phone-backup\nvd_snapshot_20261021` (134)
- Rollback chain: stock_verified_20261021 (60ec997c) / r190 (446572bf) / r196c (1de3c148)
