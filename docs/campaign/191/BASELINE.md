# r191 Baseline Record
Generated: 2026-10-26 (this session, pre-Test-1)

## File registry

### r189.img
- Path: D:\htc-modem\modem-ver-189\r189.img
- Size: 9,018,464 bytes
- MD5: b15366c3678a14a41c86ef79f1ca0a83
- SHA-256: fea8b9c3686f4177a1809dd789d67f177c8046d200a3f1f135391f81d7c76bb3

### r190.img
- Path (canonical): D:\htc-modem\modem-ver-190\r190.img
- Path (build origin): D:\htc-modem\modem-ver-189\r190.img (identical file)
- Size: 9,018,464 bytes
- MD5: 446572bf0c58e99cab6f7c77f8f9e78b
- SHA-256: 9adcfa1c9f47b5c36d75bdec12fbc05999011cc6ba795508dfae770f3a83d366
- Phone-side MD5: 446572bf0c58e99cab6f7c77f8f9e78b (match confirmed)

### make_r190.py
- Path: D:\htc-modem\modem-ver-190\make_r190.py
- SHA-256: 3045a2be80cfac388776cc7adc2dbaa69f7b08572107c1e2a812cf927ab09e79

## Binary diff r189 to r190 (8 bytes total)

| # | img offset | VA | r189 bytes | r190 bytes | Instruction change |
|---|-----------|-----|-----------|-----------|-------------------|
| 1-4 | 0x4946BA | 0x49467A | FD F7 37 F9 | 00 BF 00 BF | BL send_hplmn_info_update -> NOP;NOP |
| 5-8 | 0x4946BE | 0x49467E | FD F7 61 FA | 00 BF 00 BF | BL send_em_plmn_info -> NOP;NOP |

Note: img_offset = VA + 64 (GFH header). Diff computed bytewise across
full file; only these 8 bytes differ.

## Confirmed runtime observations (pre-reboot baseline)

1. +EIND: 64 present in radio log — Confirmed
   Source: D:\htc-modem\modem-ver-191\radio_full_r190.txt
   Lines: two instances (muxd PIDs 6149, 6156)

2. +EIND: 128 absent from the same 5,740-line buffer — Confirmed
   Observation window: ~24.9 minutes of uptime at capture time
   This is an absence claim for the inspected buffer only.

3. RILD "initialize not completed" repeating ~every 200ms — Confirmed
   Source: same file, ~887 matching lines

4. Zero crash lines in current boot's dmesg — Confirmed
   Command: adb shell "dmesg | grep -c 'ASSERT|fatal error|exception type'" returned 0
   Scope: current boot's kernel ring buffer only

5. Prior boot reason: wdt_by_pass_pwk — Confirmed
   This indicates the reboot that started the current boot was hardware-watchdog
   triggered. Cause of that watchdog event: Unknown (could be the flash/reboot
   sequence or an actual r190-period watchdog — not determinable from logs).

## Confirmed static finding: trampoline BX LR infinite loop

Image: r190.img (SHA-256 9adcfa1c...)
Location: VA 0x1EA224 (img offset 0x1EA264)
Bytes: 01 48 AA F2 43 F8 70 47 40 A2 1E 00

Disassembly (capstone, Thumb mode):
  0x1EA224: 01 48       LDR R0, [PC, #4]
  0x1EA226: AA F2 43 F8 BL 0x4942B0
  0x1EA22A: 70 47       BX LR
  0x1EA22C: 40 A2 1E 00 .word 0x001EA240

Analysis:
- LDR at 0x1EA224: PC=(0x1EA224+4)&~3=0x1EA228, offset=4, target=0x1EA22C
- Literal at 0x1EA22C = 0x001EA240 (fake SIM data address) — correct
- BL at 0x1EA226 targets 0x4942B0 (sim_ready handler) — correct
- BX LR at 0x1EA22A: LR was OVERWRITTEN by the BL to 0x1EA22A (Thumb)
- After sim_ready returns (POP restores LR=0x1EA22A), BX LR jumps to
  0x1EA22A which executes BX LR again — INFINITE LOOP
- The dispatcher's original return address (0x488D83) is lost

Status: Confirmed (static analysis of actual image bytes)

## Hypotheses

A — more likely: Trampoline BX LR loop hangs NWSEL after sim_ready completes.
B: reg_init message (0x5296) never arrives; trampoline never executes.

## Next action: Test 1 (this folder)
Phone reboot (no image change). Capture radio+main+system logcat with
timestamps. Look for NWSEL/AT activity distinguishing A from B.
