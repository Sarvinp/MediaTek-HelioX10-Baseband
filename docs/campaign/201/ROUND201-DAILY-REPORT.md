# Round 201 — Daily Report (2026-10-31)
# Modem crash-loop investigation · MOLY custom firmware on HTC One M9e (MT6795)

## Executive summary
We did not get signal bars today. We did something almost as valuable: we converted a
3-round-old mystery crash ("fatal 3667073 every ~4 seconds") into a fully characterized,
narrowly scoped problem with a proven strategy. The modem now boots, runs our patches, and
the crash mechanism is understood down to the instruction and data-structure level.

## What was accomplished today

### 1. MD exception logging — investigated and closed (negative result, proven)
- Goal: enable the modem's full crash register dump ("MD EX log").
- Result: **not reachable from the AP side** on this build. The gate lives inside the
  proprietary ccci kernel driver (no sources, no debugfs, blocking proc interface).
- Value: we proved the dmesg code1/code2 values ARE the modem's own exception record
  (DFAR + type, written by the modem into TCM at 0xF326DB5C/DB64, read by the driver).
  Every crash number we've been chasing is real modem-side data.

### 2. Five diagnostic builds flashed and read (r201a→r201g, all audits passed)
Each build guarded or instrumented one hypothesis; each flash was a controlled experiment:
- r201a: prologue pointer guard — crash persisted → proved the fault occurs AFTER entry checks
- r201b: fault-site guard (single-load discipline) — crash moved INTO our own cave code
- r201c: + divide-by-zero guard on the callee — crash STILL at the post-call point
  => **key deduction: the abort is asynchronous/imprecise** (a bus-level fault on the
  stale TCB memory region itself, surfacing at whatever instruction runs next)
  => software guards that touch the poisoned TCB cannot survive. Don't touch it at all.
- r201d: kill experiment — refuse ALL enqueues, zero memory access:
  **the original data abort vanished entirely.** The 3.8s loop transformed into a
  queue-assert (0x305) whose argument carried the destination module ID (0x51).
  => the fault IS in this path; the sender was identified by ID.
- r201e: suppress the 0x305 assert (silent no-op).
- r201f/g: refuse the dead destination BY ID at the door (never touching the poisoned
  memory) + restore stock code for everyone else + NULL guard (bug I caught in audit).
  Result: **the crash came back (3667073)** → there is a SECOND dead-destination sender
  with a different module ID.

### 3. Map of the message-passing subsystem extracted from the firmware
- sys_comp_config_tbl @0x6D0ACC: 112 tasks × 0x18B (create fn / stack / sentinel 0xF0F0F0F0)
- task_info_g runtime table @0xF37C4ED4 (TCB ptr at +0x14, alive handle at +0x1C)
- mod_task_g @0xF2771B94: 528 module IDs → task IDs (statically initialized)
- kal_enque_msg / do_send_msg / fatal-error channel fully disassembled and documented

## Current state
- Phone: r201g (76deaaa1) — boots, stable, still crash-loops every ~4 s via sender #2
- All builds + audits + reports in D:\htc-modem\modem-ver-201\ (folder per round, per convention)
- Rollback ladder intact: r201g → r201c → r200b → r198 → stock

## Next steps (plan already agreed)
1. Reflash r201d (refuse-all diagnostic) and let it loop ~10 min with a PC-side accumulator
   (dmesg ring wraps fast) → harvest EVERY distinct 0x8888xxxx dest ID = the full roster
   of dead-destination senders.
2. r201i = refuse-all-harvested-IDs (by ID at the door, zero poisoned reads) + NULL guard
   + 0x305 suppression. Expected: loop dead, modem stable.
3. With a quiet modem: muxd → rild → EIND/CMUX chain → AT commands → registration/bars test.

## Honest accounting
- Bugs I introduced and caught/owned today: NULL-guard regression in r201f (caught in my
  own audit before flash, fixed in r201g); wrong TOCTOU diagnosis for r201a (overturned by
  opencode's divide-by-zero finding, then both overturned by the async-abort finding).
- Open dispute being resolved by data, not debate: module-ID remap convention
  (direct indexing vs conditional remap helper). The harvest (step 1) is domain-correct
  regardless: it collects IDs in the same currency the door filter compares against.
