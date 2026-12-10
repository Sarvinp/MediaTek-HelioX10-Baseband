# Test 1 Results: Post-Reboot Observation on r190
**Date:** 2026-10-26 07:29–07:35 (session timestamps)
**Image:** r190.img (MD5 446572bf, SHA-256 9adcfa1c...)
**Changes made:** NONE (reboot only, no image/patch/hot changes)

---

## Capture manifest

| Label | Timestamp | Uptime | Radio lines | Main lines | System lines | dmesg lines |
|-------|-----------|--------|-------------|------------|--------------|-------------|
| pre_reboot | 07:29:26 | 2514s | 6 | 350 | 28 | 2594 |
| post_boot_t0 | 07:30:40 | 58s | 5107 | 5577 | 3819 | 2387 |
| post_boot_t2min | 07:32:16 | 154s | 5527 | 5591 | 3543 | 2580 |
| post_boot_t5min | 07:35:19 | 337s | 5769 | 6001 | 4257 | 2600 |

Files stored in `D:\htc-modem\modem-ver-191\` as `test1_{buffer}_{label}.txt`.
Hashes in `test1_manifest.txt`.

---

## Confirmed observations

### 1. +EIND pattern — Confirmed (across 4 muxd instances)

The gsm0710muxd daemon starts, receives +EIND:64, times out waiting for
+EIND:128, and then its own watchdog fires (ERROR_CODE=8). The muxd exits
and restarts. This cycle repeats:

| Time | muxd PID | Event | Source file |
|------|----------|-------|-------------|
| 18:00:09 | 2583 | +EIND: 64 received | test1_radio_post_boot_t0.txt |
| 18:00:18 | 2583 | Wait +EIND:128 timeout + watchdog ASSERT ERROR_CODE=8 | same |
| 18:02:53 | 6051 | +EIND: 64 received | test1_radio_post_boot_t5min.txt |
| 18:03:03 | 6051 | timeout + watchdog | same |
| 18:03:10 | 6059 | +EIND: 64 received | same |
| 18:03:20 | 6059 | timeout + watchdog | same |

Also at pre-boot: PID 917 died at 18:00:06 (SIGALRM, force_assert_flag=1),
replaced by PID 2583. The cycle is continuous throughout the observation.

### 2. Zero modem crashes — Confirmed (5-min-37s post-reboot window)

dmesg crash markers at each capture point:
- t0 (58s): 0
- t2min (154s): 0
- t5min (337s): 0

This claim covers only the inspected dmesg ring buffer at these timestamps.

### 3. RILD never initializes — Confirmed (entire observation window)

`RadioManager: RILD initialize not completed, wait for 200ms` repeats
continuously at ~200ms intervals across all captures (~2761 matching lines
at t5min alone). The framework reports RADIO_NOT_AVAILABLE for all requests.

### 4. Phone stays up — Confirmed (5 min 37 s observed)

All three post-boot captures succeeded at increasing uptimes.
No reboot occurred during this window.

### 5. Modem internal activity (ccci_fsd) — Confirmed

At t5min, the main buffer shows extensive cci_fsd (CCCI filesystem daemon)
activity: NVRAM file reads/writes (MT03, MT6K, MT0Z, MT0Y, MT72, MT80, MT81,
MT1K, MT82, MT9W, MT3K, MT3M) at 18:03:10.
Source: test1_main_post_boot_t5min.txt

**Interpretation:** The modem is not completely hung — its file system
subsystem is active. This is modem-side task activity but does not
specifically indicate NWSEL status.

### 6. NWSEL visibility — Confirmed absence in Android logs

Zero lines matching "nwsel" (case-insensitive) in radio, main, or system
buffers across all captures. This is expected — NWSEL is a modem-internal
task whose state is not directly visible in Android logcat.

---

## Hypothesis assessment after Test 1

### Hypothesis A: Trampoline BX LR loop hangs NWSEL
**Status:** Unresolved — Android logs cannot observe NWSEL task state.
The ccci_fsd activity shows the modem is partially alive, but this doesn't
confirm or deny NWSEL specifically.

### Hypothesis B: reg_init message never arrives
**Status:** Unresolved — same reason.

### New finding: muxd restart cycle
The gsm0710muxd's own watchdog (ERROR_CODE=8) kills it after the EIND:128
timeout, creating a continuous die-restart cycle. This means the RILD is
trying to connect through a muxd that keeps dying. Even if EIND:128 were
sent, the muxd might have already exited by that point.

**Classification:** Confirmed (muxd cycle observed with timestamps)
**Causality:** Unknown (whether EIND:128 absence causes the muxd death,
or whether both are symptoms of a deeper modem state)

---

## What would distinguish A from B

Evidence needed that Android logs cannot provide:
1. **Modem-side trace (MDLogger/CCCI debug):** Would show if NWSEL processes
   any message after boot, and whether it enters the sim_ready handler.
2. **Runtime memory dump of PC/SP for NWSEL task:** Would show if the PC is
   stuck at 0x1EA22A (Hypothesis A) or in the idle loop (Hypothesis B).
3. **AT command response from modem:** If the modem's AT interpreter is
   responsive (beyond the muxd's basic handshake), it would indicate the
   AT task is alive.

## Recommended next non-destructive test (Test 2)

Attempt to query the modem directly via a CCCI debug channel (not ttyC1
which is rild-exclusive). If the modem responds to AT commands, the AT
task is alive and the blocker is further up the chain. If not, the modem
is more deeply hung.

Alternatively: check if MDLogger or MTK's modem debug tools can be enabled
without modifying the modem image (via setprop or am broadcast to the
existing MTK logging infrastructure).

---

## File inventory

```
D:\htc-modem\modem-ver-191\
  BASELINE.md                        — pre-test baseline record
  EVIDENCE-REPORT.md                 — full evidence report (r189/r190)
  test1_capture.py                   — capture script
  test1_analyze.py                   — analysis script
  test1_manifest.txt                 — capture manifest with hashes
  test1_radio_pre_reboot.txt         — 6 lines
  test1_radio_post_boot_t0.txt       — 5107 lines
  test1_radio_post_boot_t2min.txt    — 5527 lines
  test1_radio_post_boot_t5min.txt    — 5769 lines
  test1_main_pre_reboot.txt          — 350 lines
  test1_main_post_boot_t0.txt        — 5577 lines
  test1_main_post_boot_t2min.txt     — 5591 lines
  test1_main_post_boot_t5min.txt     — 6001 lines
  test1_system_pre_reboot.txt        — 28 lines
  test1_system_post_boot_t0.txt      — 3819 lines
  test1_system_post_boot_t2min.txt   — 3543 lines
  test1_system_post_boot_t5min.txt   — 4257 lines
  test1_dmesg_pre_reboot.txt         — 2594 lines
  test1_dmesg_post_boot_t0.txt       — 2387 lines
  test1_dmesg_post_boot_t2min.txt    — 2580 lines
  test1_dmesg_post_boot_t5min.txt    — 2600 lines
  radio_full_r190.txt                — pre-test radio capture
  verify_r190.py                     — patch verification script
  find_eind_ref.py                   — EIND reference search
  find_eind_ref2.py                  — EIND reference search (program headers)
```
