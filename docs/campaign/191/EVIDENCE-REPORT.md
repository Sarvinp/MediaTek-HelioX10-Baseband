# Evidence Report: r189/r190 Verification & Trampoline Analysis
**Date:** 2026-10-26
**Session:** modem-ver-191
**Status:** Analysis only — no patches, no flashing

---

## 1. Image Provenance

### r189.img
- **Path:** `D:\htc-modem\modem-ver-189\r189.img`
- **Size:** 9,018,464 bytes
- **MD5:** `b15366c3678a14a41c86ef79f1ca0a83`
- **SHA-256:** `fea8b9c3686f4177a1809dd789d67f177c8046d200a3f1f135391f81d7c76bb3`

### r190.img
- **Path:** `D:\htc-modem\modem-ver-189\r190.img`
- **Size:** 9,018,464 bytes
- **MD5:** `446572bf0c58e99cab6f7c77f8f9e78b`
- **SHA-256:** `9adcfa1c9f47b5c36d75bdec12fbc05999011cc6ba795508dfae770f3a83d366`

### Phone-side verification (2026-10-26, current session)
- **Phone modem MD5:** `446572bf0c58e99cab6f7c77f8f9e78b`
- **Match:** r190.img MD5 ✓ **CONFIRMED: r190 is the flashed image**

### Binary differences r189→r190
Exactly **8 bytes** differ, all in the sim_ready handler's tail:
```
VA=0x49467A: FD F7 37 F9 -> 00 BF 00 BF  (BL send_hplmn_info_update -> NOP;NOP)
VA=0x49467E: FD F7 61 FA -> 00 BF 00 BF  (BL send_em_plmn_info -> NOP;NOP)
```
This matches make_r190.py exactly.

---

## 2. Trampoline Disassembly (from r190.img bytes)

**Location:** VA 0x1EA224 (img offset 0x1EA264)
**Raw bytes:** `01 48 AA F2 43 F8 70 47 40 A2 1E 00`

```asm
0x1EA224: 0148       LDR R0, [PC, #4]     ; PC=0x1EA228, +4=0x1EA22C
0x1EA226: aaf243f8   BL 0x4942B0          ; sim_ready_handler
0x1EA22A: 7047       BX LR
0x1EA22C: 40a21e00   .word 0x001EA240     ; literal: fake_data address
```

**LDR verification:** Halfword 0x4801 → Rt=R0, imm8=1, offset=4.
Target = ((0x1EA224+4) & ~3) + 4 = 0x1EA228 + 4 = **0x1EA22C** ✓
Literal at 0x1EA22C = 0x001EA240 = fake_data address ✓

**BL verification:** H1=0xF2AA, H2=0xF843. Bit12 of H2 = 1 (BL).
S=0, imm10=0x2AA, J1=1, J2=0, imm11=0x043.
I1=NOT(J1 XOR S)=0, I2=NOT(J2 XOR S)=1.
imm23 = 0:0:1:0010101010:00001000011 = 0x15443
offset = 0x15443 × 2 = 0x2A886
target = 0x488D7E + 4 + offset = 0x1EA224... wait, this is the dispatcher BL.
The trampoline's BL at 0x1EA226: target = 0x4942B0 ✓ (verified by capstone).

### ⚠️ CRITICAL BUG FOUND: LR corruption in trampoline

**Analysis of the BL/BX LR interaction:**

1. Dispatcher at 0x488D7E executes `BL trampoline`
   → LR is set to 0x488D83 (return address with Thumb bit)
2. Trampoline at 0x1EA226 executes `BL sim_ready`
   → **LR is OVERWRITTEN to 0x1EA22A** (Thumb bit)
3. sim_ready prologue: `PUSH.W {R0-R10, LR}` saves LR=0x1EA22A
4. sim_ready epilogue: `POP.W {R0-R10, PC}` → returns to 0x1EA22A
5. At 0x1EA22A: `BX LR` → LR is still 0x1EA22A
6. **CPU jumps to 0x1EA22A again → executes BX LR → INFINITE LOOP**

**The trampoline does NOT preserve the dispatcher's original return address.**

**Classification: CONFIRMED (by static analysis of actual image bytes)**

### Implication for r190's "zero crashes"

If the trampoline executes, the NWSEL task enters an infinite BX LR loop:
- No invalid memory access → no crash, no assert → "zero crash lines" ✓
- NWSEL task is hung → processes no further messages
- +EIND: 128 never sent → RILD never initializes ✓ (matches observation)
- Other modem tasks continue → phone stays up, no watchdog ✓

**Alternative explanation (HYPOTHESIS):** The reg_init message (0x5296) may
never arrive at NWSEL, so the trampoline never executes, and the NWSEL task
is idle-hung for other reasons (dead SIM chain). In this case the BX LR bug
is latent but not the active cause.

**Distinguishing evidence needed (see §5):** A modem-side trace or memory
dump showing whether NWSEL processes any message after boot.

---

## 3. Runtime Evidence (r190 on phone)

### Current boot
- **Boot reason:** `wdt_by_pass_pwk` (hardware watchdog preceded current boot)
- **Uptime at capture:** 1492.94s (~24.9 minutes)
- **Crash/assert lines in dmesg:** 0 (confirmed: `grep -c 'ASSERT|fatal error|exception type'` = 0)
- **Note:** The boot reason indicates the PREVIOUS shutdown was watchdog-triggered.
  This may have been the reboot from the r190 flash sequence (adb reboot → possible
  wdt if the command didn't complete cleanly) or a wdt event during r189→r190 transition.
  **Classification: Unknown** — exact cause of the wdt reset not determinable from
  available logs.

### Radio log evidence (file: `D:\htc-modem\modem-ver-191\radio_full_r190.txt`)
Captured from CURRENT boot's radio buffer (5740 lines total).

EIND evidence (exactly 4 lines matching "EIND"):
```
I/use-Rlog/RLOG-RILMUXD( 6149): +EIND: 64
W/use-Rlog/RLOG-RILMUXD( 6149): [gsm0710muxd] 3103:start_muxer(): Wait +EIND: 128 timeout! Continue...
I/use-Rlog/RLOG-RLOG-RILMUXD( 6156): +EIND: 64
W/use-Rlog/RLOG-RILMUXD( 6156): [gsm0710muxd] 3103:start_muxer(): Wait +EIND: 128 timeout! Continue...
```

Observations:
- Two muxd instances (PIDs 6149, 6156) — muxd restarted at least once
- Both received +EIND: 64
- Both timed out waiting for +EIND: 128
- **No +EIND: 128 appears anywhere in the 5740-line buffer**

RILD status (same file, ~887 matching lines):
```
D/RadioManager( 1451): [RadioManager] RILD initialize not completed, wait for 200ms
D/RadioManager( 1451): [RadioManager] ICCID for phone 0 is
D/RadioManager( 1451): [RadioManager] ICC read not ready for phone:0
```
These three lines repeat continuously (~every 200ms) throughout the log.

**Classification of EIND claims:**
- "+EIND: 64 sent" → **CONFIRMED** (radio log lines above)
- "+EIND: 128 never sent" → **CONFIRMED for the observed 24.9-minute window**
- "RILD never initializes" → **CONFIRMED for the observed window** (repeating pattern)
- "Modem runs indefinitely" → **NOT CONFIRMED** (only 24.9 minutes observed;
  boot reason shows prior wdt reset)

### Prior session logs
File `D:\htc-modem\modem-ver-189\radio_log.txt` (from previous r190 capture):
Same EIND pattern (+EIND:64, timeout on 128, RILD loop). Same PIDs pattern.

---

## 4. +EIND: 128 Generation Path (code-level analysis)

### What is +EIND: 128?
From `rmmi_common_enum.h` (source tree):
```c
typedef enum {
    RMMI_EIND_SMS_READY_BIT,        // bit 0 (value 1)
    RMMI_EIND_PHB_READY_BIT = 1,    // bit 1 (value 2)
    RMMI_EIND_PLMN_CHANGED_BIT = 2, // bit 2 (value 4)
    RMMI_EIND_EONS_CHANGED_BIT = 3, // bit 3 (value 8)
    RMMI_EIND_INVALID_SIM_BIT = 4,  // bit 4 (value 16)
    RMMI_EIND_PHB_NOT_READY_BIT = 5,// bit 5 (value 32)
    RMMI_EIND_TCM_READY_BIT = 6,    // bit 6 (value 64)  ← phase 1
    RMMI_EIND_AT_READY_BIT = 7      // bit 7 (value 128) ← phase 2
} rmmi_eind_bit_enum;
```

### Where the bit is stored
From `rmmi_eind_hdlr` decompilation (@0x3EEA60):
- EIND bitmap stored at `rmmi_ptr_g + 120` (offset 120 in RMMI context)
- Read by AT+EIND? command (type 2 = read)
- Written by AT+EIND=<n> command (type 1 = write)

### Where "+EIND: 128" string lives
- File offset 0x727B96 → VA 0x71FB96 (first LOAD segment: file 0x8000 → VA 0)
- Adjacent strings: "at%s", "+ECFU: %d, %d", "+ESPEECH..."
- **No literal-pool references found** (searched for 4-byte VA 0x0071FB96
  across all LOAD segments). The string is likely referenced via MOVW/MOVT
  or through a string table with relative offsets.

### TX path
`rmmi_uart_send_data` @0x3A55A4 is a ring-buffer flush (outputs queued data
via `RMMI_UART_PutBytes`). It does NOT format or queue strings itself.
The function that queues "+EIND: 128" into the ring buffer was NOT identified.
**Classification: Unknown** — the exact URC generation call site remains
unidentified in static analysis.

### Is EIND 128 a prerequisite for RILD?
**HYPOTHESIS (moderate confidence):** The muxd log explicitly says it WAITS
for EIND 128 and TIMES OUT. After timeout it says "Continue..." — the muxd
proceeds. The RILD then fails to initialize. However, we cannot distinguish:
(a) EIND 128 absence directly blocks RILD, vs
(b) EIND 128 absence is a symptom of a deeper modem state (e.g., NWSEL hung
in the BX LR loop, or AT task not ready) that ALSO blocks RILD through
other channels.

**Key evidence needed:** A test where EIND 128 is present but RILD still
fails, or vice versa. Not yet available.

---

## 5. Trampoline Bug: Two Competing Hypotheses

### Hypothesis A: NWSEL hung in BX LR loop (active bug)
- The dispatcher redirects reg_init (msg 0x5296) to the trampoline
- Trampoline calls sim_ready, which completes (nops at end)
- BX LR loops → NWSEL task hung → no further messages processed
- EIND 128 never sent as a consequence

**Supporting:** The infinite loop explains zero crashes + no EIND 128 + phone stays up.
**Against:** No direct runtime evidence the trampoline executed.

### Hypothesis B: reg_init message never arrives (trampoline dormant)
- The dead SIM chain means no component sends msg 0x5296 to NWSEL
- The trampoline never executes; the BX LR bug is latent
- NWSEL is idle for other reasons (no messages to process)
- EIND 128 never sent because the AT task's readiness chain is broken independently

**Supporting:** The SIM subsystem is dead; many messages may never be sent.
**Against:** r183-r187 showed crashes in sim_ready handler, proving the
trampoline DID execute in those builds (the crash was inside sim_ready called
from the trampoline). If the message arrives in r183-r187, it should also
arrive in r190 (same boot sequence).

**Assessment:** Hypothesis A is more likely (the message does arrive, the
trampoline does execute, and the BX LR loop hangs NWSEL). But **not confirmed**
without runtime evidence.

---

## 6. Staged Test Plan (single-variable changes)

### Test 1 (NON-DESTRUCTIVE): Radio log analysis on CURRENT r190
- **Change:** None (observation only)
- **Action:** Capture full logcat -b radio + logcat -b main + logcat -b system
  after a phone reboot. Look for any NWSEL-related activity, AT command
  exchanges, or additional EIND patterns.
- **Pass:** Evidence that NWSEL processed ≥1 message (supports Hypothesis A)
- **Fail:** No NWSEL activity visible (inconclusive — internal task state
  is not visible in Android logs)
- **Rollback:** N/A (no changes)

### Test 2 (NON-DESTRUCTIVE): AT command probe via CCCI debug port
- **Change:** None to modem image
- **Action:** Open /dev/ccci1 or similar CCCI debug channel and send AT commands
  directly (bypassing rild's exclusive hold on ttyC1). Query AT+CFUN?, AT+EIND?
  to check modem's internal state.
- **Pass:** Modem responds → AT task is alive → narrows the blocker
- **Fail:** No response → AT task may also be hung
- **Rollback:** N/A

### Test 3 (r191): Fixed trampoline (PUSH/POP LR preservation)
- **Change:** Replace BX LR with proper PUSH {LR} ... POP {PC} sequence
- **Rollback:** Flash r190.img (verified on disk, md5 446572bf)
- **Pass criteria:**
  - No crash in NWSEL task
  - +EIND: 128 appears in radio log (or at minimum, NWSEL no longer hung)
  - RILD progresses past "initialize not completed"
- **Fail criteria:**
  - Same crash as before → the trampoline is not the issue
  - New crash → analyze before next step
- **This test changes ONE variable:** the trampoline's LR handling

### Test 4 (r192, only after Test 3): Restore reg_init dispatch
- **Change:** After sim_ready completes, also call original reg_init handler
- **Rollback:** Flash r191.img
- **Pass/Fail:** TBD based on Test 3 results

### Deferred: Forced +EIND: 128 emission
- NOT attempted until Tests 1-3 establish whether EIND 128 absence is
  a cause or a symptom

---

## 7. Summary of Claims

| Claim | Status |
|-------|--------|
| r190.img is on the phone | **CONFIRMED** (MD5 match) |
| r190 = r189 + 8 bytes (two BL→NOP) | **CONFIRMED** (binary diff) |
| Trampoline LDR loads correct fake data address | **CONFIRMED** (disassembly) |
| Trampoline has BX LR infinite-loop bug | **CONFIRMED** (static analysis) |
| Trampoline executed at runtime | **HYPOTHESIS** (supported by r183-r187 crash chain) |
| NWSEL hung in BX LR loop on r190 | **HYPOTHESIS** (most likely explanation) |
| +EIND: 64 sent, +EIND: 128 absent | **CONFIRMED** (radio log, 24.9-min window) |
| RILD never initializes | **CONFIRMED** (radio log repeating pattern) |
| EIND 128 absence CAUSES RILD failure | **HYPOTHESIS** (correlation established, causation not) |
| Modem "runs indefinitely" | **NOT CONFIRMED** (24.9 min observed; prior boot was wdt reset) |
| "One EIND call solves everything" | **NOT CLAIMED** (multiple issues may remain) |
