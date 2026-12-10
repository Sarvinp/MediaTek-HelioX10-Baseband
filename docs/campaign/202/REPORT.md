# Round 202 — The stable platform
Date: 2026-10-31/11-01 | Base: r201j → r202 → r202b (ab0a742c, ON PHONE)
## RESULT: ZERO CRASHES. muxd RUNNING. First stable custom modem of the entire campaign.

## Build ladder (all in this folder)
| build | md5 | change | result |
|---|---|---|---|
| r202 | 098b7190 | r201j + __msg_send_ext_queue dest-whitelist cave4 @0x30AE8 (hook 0x37E5C8) | burst crasher persisted @125s — a whitelisted range was itself dead |
| r202b | ab0a742c | whitelist bisect: dropped L4 (0x68-0x82) + CMUX (0x153-0x156) | **ZERO crashes 12+ min (record: 4s before). muxd running, stable.** |

## What works now (r202b, on phone)
- Modem: **zero fatal errors** across boot + 12 min (all prior builds: crash within 4-10s)
- muxd: RUNNING — opened ttyC0, watchdog started, in start_muxer (waiting on CMUX response)
- ccci_fsd/ccci stack: healthy (NVRAM/DEVCCCI/SRVCCCI tasks alive — whitelist-confirmed)
- Phone boots normally, USB stable

## What's dead (proven by bisect + never-working evidence)
- **L4 task** (AT processor): messages dropped — its whitelist range was a crash source.
  Explains the never-working AT channel: the AT brain itself died on the stripped substrate.
- **CMUX task**: same — muxd's handshake stalls because nothing answers.
- UL1/LLC (UMTS L1/L2): dead (r201-era finding; module 0x51 refused)
- SIM substrate: dead (as always)

## Architecture in r202b (the keeper design)
1. kal_enque_msg entry cave @0x30A50: NULL-TCB refuse + dest-ID whitelist
   (4 ranges: NVRAM 0x01-02, SRVCCCI 0x0D-13, DEVCCCI 0x130-33/0x203-06) →
   non-whitelisted = fake success (r0=0, zero memory touched)
2. __msg_send_ext_queue cave4 @0x30AE8 (hook 0x37E5C8): same whitelist; allow path
   does first lookup only (bl 0x6A3AF0), resume 0x37E5D0 — stock remap_task_index
   at 0x37E5D4 applies the second remap exactly once (both loop/count hazards
   caught in audit: jump-into-hook infinite loop; double second-remap)
3. Range table @0x30AA8 (4 entries), loop counts 4 in both caves
4. 0x305 fatal suppression: hook 0x37D3D8 → cave3 @0x30AD0 (r0==0x305 → bx lr)
5. SIM1/SIM2 skip (sentinels f0f0f0f0 @0x6D0DAC/0x6D0DC4) + all r198 edits intact

## Next session targets
1. **CMUX task revival** (unblocks muxd handshake → virtual ports → rild init)
   — disassemble cmux task main/init, find its death point (likely another
   substrate stub chain; same class as UL1)
2. **L4C revival** (the AT processor — needed for any real AT response)
3. Alternative if corpses won't revive: implement a minimal AT responder in a
   live task (fake modem brain behind CMUX) — heavy but substrate-free
4. Then: SIM revival (the original goal)

## Files
make_r202.py, r202.img, r202b.img, verify/enum scripts, radio_r202b.log,
radio_201i.log, dmesg_201i.txt, settle_remap.py (remap dispute evidence),
REPORT.md (this file)

## Rollback ladder
r202b (ab0a742c, ON PHONE) → r201i (9de86c57) → r198 (785c9e9f) → stock (60ec997c)

---
## Phase 0 CLOSEOUT (r202k through r202n)
### Findings
1. Entry math clean at both mla sites (r202k: 0x4C46 never fired, entries all in TCM)
2. Wild write is strb-class at odd address 0x37E5DF from L4 task execution context
3. r202l: first L4 dispatch = dest 0x775 (INVALID, >= 0x400, outside 528-module map)
4. r202m (0x775 skip + DHL print): ZERO crashes � 0x775 default-tail was crash source
5. r202n (0x775 skip only, no print): crash returns at 299s � 0x775 was secondary symptom
6. ROOT CAUSE: L4 task spawns but dies later, leaving stale TCB. Messages to the stale
   TCB cause the wild abort. The 0x775 default-tail processing was a secondary symptom.
7. DHL prints not recoverable (modem-internal buffer, emdlogger no AP-readable output)

### Phase 0 verdict
L4 is ALIVE and dispatching (proven by r202l/m). The poison is one message class
(reaching L4's stale TCB through the queue), not a wholesale L4 death. The crash
is timing-dependent (r202b 40+ min silent, r202n 5 min, r202d 89s).

### Phase 1.1 verdict
Keep L4 out of the whitelist permanently (r202b base). The stomper is not fixable
without substrate-level work (the L4 task dies from stripped dependencies).

### Next: Phase 1.2 � EIND decouple
Splice (0x1E9DE0) is intact but in L4 context (never fires). Relocate to sim_ready
trampoline path (@0x488D7E -> 0x1EA224, proven firing in r198). Build r202o on r202b.


## CLOSEOUT (amended)
- r202m soak: 8 min zero-fatals (best stable custom build to date)
- AMENDED: 0x775 skip alone delays but does not prevent the crash (89s->299s).
  Stale-TCB remains HYPOTHESIS (r202m/r202n differ by print-timing, not soaked equally).
- L4 is ALIVE and dispatching (r202l proved it). The killer is one message class
  hitting L4's runtime state, not a wholesale L4 death.
- Phase 1.1: L4 kept OUT of whitelist permanently (r202b base = stable).
- Phase 1.2 (EIND decouple) continues in modem-ver-203 as r203a.
- Rollback: r202b (ab0a742c) is the last proven-stable build.


## AMENDMENT (post-closeout)
r204g VOID: cave collision (send-guard overwrote dispatcher cave @0x30B3A)
+ polarity inverted (bhi sent invalid to stock deref, valid to fake success).
The 10-min quiet was dispatcher disabled by corruption, not the guard working.
3661119 elimination UNPROVEN. See modem-ver-203 REPORT.md for corrected ladder.
