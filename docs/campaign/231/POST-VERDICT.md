# phase-306 POST-VERDICT ADDENDUM (2026-11-09, after Hermes 02:3x verdict)

Hermes verdict: **CAPTURE-REGRESSION, FAIL-BOOT → ROLLED BACK TO r228**
(STATUS 02:2x/02:3x lines; r230.img 4f52f0ec was flashed pre-DONE per the
no-bottleneck law at core-gate-green, then rolled back from
/sdcard/r228_staging.img md5 06997396 EXACT). This addendum is a NEW file —
REPORT.md stays byte-frozen at its verified md5 bcd83075160843d82757fd805c2dd7a1
(00_md5s.txt snapshot integrity).

## WHAT THE SOAK PROVED (the capture itself was decisive)

- type(6) x3 (t=117.8/131.0/144.4, ~13.2s WDT cadence), **code1 = 6961041 =
  0x6A3791 = STUB VA 0x6A3790|1** — the capture SELF-IDENTIFIED: the stub was
  entered while r4 held the stub's own address|1, i.e. the entry was a
  **register-held function-pointer dispatch** (`blx r4` class) whose target
  register aliased into the stub's entry r4. code2 = garbage (entry-state
  mismatch with the DclSIM_Control datum contract — r4/r5 are handle/cmd ONLY
  at the DCL join, not at this entry).
- ZERO dcl_sim.c:740 asserts whole boot: the MD died at first
  sim_al_reset (~117s), never reached the DCL stage. r230 = REGRESSION vs
  r228 (~300s cycles, DCL stage reached).

## ROOT CAUSE OF THE CAVE-CHOICE FAILURE (honest post-mortem)

The phase-306 census proved **zero STATIC references** into
`custom_configmem` (edges: none of BL/BLX/B.w/Bcc.w/Bcc/b/CBZ/CBNZ/ARM-B/BL;
literals: none image-wide incl. VA|1) — the census LAW as written (and as
dispatched) was satisfied exactly. But static zero-reference is **necessary,
not sufficient**: the **U-299-1 RUNTIME-INDIRECT class** (function address
computed/loaded into a register and dispatched — no static trace exists by
construction) was not excluded, and `custom_configmem` is in fact
runtime-dispatched during init (the capture named it: its own address came
back in code1). The static census could never falsify this class; only a
runtime soak can. The empirical-safety class that DID hold across
r220-r228 was the already-runtime-exercised cave family
(UL1D_MIPI_MetaGetTpcCW region — but it is consumed; 8B slack < 24B needed).

## OPTIONS FOR THE NEXT ROUND (for Hermes adjudication — no build delivered)

- **P1 (RECOMMENDED, zero-cave, zero-dispatch-risk): in-place assert-argument
  capture at the join.** The type(5) assert print already renders
  `filename/line/para0/1/2` through the EXISTING assert path
  (`blx __kal_assert_fail_line_veneer 0x3FB458` @0x109F34, UNTOUCHED in
  r230/r228). Decode `__kal_assert_fail_line_veneer/__kal_assert_fail_line`
  (server READ-ONLY objdump/nm) to find which argument register/stack slot
  carries para0 — then patch the join's LOW-VALUE argument setup in place
  (the `ldr r0,[pc,#0x4c]` loads the expr-string pointer 0x006CD1D5 — a
  constant string, low information) to carry **r4 (handle)** and a second
  slot to carry **r5 (cmd)** — e.g. `mov r0,r4` (2B) replacing the 2B ldr,
  and/or the para-carrying register setup. The assert STILL FIRES (print
  path unchanged, no cave, no branch, no dispatch risk), and the kernel
  print itself carries the datums (para0=handle, para1=cmd — or whichever
  slots the decode proves). Byte-delta ~2-6B INSIDE the join, zero new
  windows. NOTE: r0's original value (0x006CD1D5 = expr string ptr) is
  replaced — confirm via the veneer decode that r0 is a print-cosmetic slot
  (or relocate the swap to a proven-irrelevant slot) before building; STOP +
  options card if the decode contradicts.
- P2: runtime-indirect-safe cave hunt — only provable by soak; each candidate
  costs a flash cycle. Rank below P1.
- P3: keep r228 (current state), bank the U-299-1 lesson, wait for a
  different observable.

## LAW AMENDMENT PROPOSAL (house census law)

Cave placement law gains an explicit residual: *"static zero-reference is
necessary but not sufficient; runtime-indirect dispatch (U-299-1) is
undecidable statically — new cave regions require either a prior
runtime-exercised soak proof for that exact region, or a Hermes-accepted
residual-risk note."*

Rollback anchors unchanged: r219b f85ff9a5 + DB 1ca5dce3; r226 de22ce71
/sdcard one-swap; **r228 06997396 ON DEVICE (restored)**. Phone untouched by
opencode throughout (zero device contact law held).
