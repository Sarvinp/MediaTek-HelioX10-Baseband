# EVX01 — Late-Error-Branch Log Check: NO USABLE SANITIZED RECORD (2026-12-14, from 501cba4)

Offline; the r15 image and rollback untouched; no new capture or configuration change.

## 1. The print map (the late error branch 0x10DD1E→0x10DDE2)

Each DRV_ICC_print call's first argument = 4 = **the print ID** (no level
relationship established — per the instruction). The format strings (ELF .rodata,
verified):
- The first series → the l1ctm interface/state diagnostic dump (`.l1ctm->…`) —
  **raw controller/driver state**;
- A second series → `driver/devdrv/usim/src/icc_switchControl_mtk_0.c` — **the
  file-name/line metadata**;
- `0x6d5375` = **"SIM Error : in SIM_CMD Leftlen(%d) > expSize(%d)"** — **the
  exchange metadata** (the actual-vs-expected length error);
- The [r8+2..4] reads = the param-struct response bytes (**response-buffer
  class — not opened**); the [+124]/[+128] pair and the counter array = the
  latched controller/driver state.
- Sink = the standard modem log channel (the muxraw text); proven runtime
  gating = UNKNOWN for ID 4 (the CMD-header prints prove the channel, not this
  ID's gate — per the instruction, the CMD-header output alone establishes
  nothing).

## 2. The existing sanitized trace check (r16d_a_text.txt, the r15 B0 87→521 session)

- `Leftlen` = 0; `SIM Error` = 0; `SIM_CMD` = 0; `icc_switchControl_mtk_0` = 0.
- The 59 case-insensitive "error" lines = the AT-channel (+CME ERROR: 100/3) and
  the boot-class (database-signature) strings — none from the driver's error path.
- The B0 87 context = the CMD-header print + the L2 flush lines; no ID-4 record.

## 3. Outcome: **NO USABLE SANITIZED RECORD**

The late error branch's emission is absent from the only attributable trace.
Per the rule, missing output leaves **the branch outcome UNKNOWN** — the r15's
B0 87 exchange may have died at the 521 allocation before the branch, or the
branch ran with the ID-4 gate closed, or the capture window missed the record.
No positive or attribution-uncertain result exists; the actual RX length and the
validated SW remain open.

## 4. The smallest missing witness

**A single verified runtime emission of ANY print-ID-4 record** — that one
witness resolves the gate question and, if it appears in the same attempt as the
B0 87/fatal-521 window, simultaneously proves the branch was (or was not) taken.
It requires a runtime observation; no offline artifact can substitute.

## The normal-completion design assessment (0x10DC68–0x10DCAC)

The actual-count and SW processing region (per the directive) is the correct
normal-path observation point — the fields are established and still attributable
there, unlike 0x10D900 (controller setup, corrected). A minimal trampoline at the
0x10DC68–0x10DCAC site (register-preserving, metadata-only: the count + the two
SW bytes + the attempt marker) would capture the normal-completion W2 fields and
is independent of the ID-4 gate. The design remains at the assessment stage; no
candidate is built (the runtime gate question is unresolved and the ID-4 witness
is the cheaper first measurement).
