# EVX01 — W2-on-r15 Feasibility Review (2026-12-14, from af15587)

Read-only; the phone stayed on r15; nothing was changed, flashed, or pushed.

## 1. The r15 image, provenance, and what a rebuild would change

- **Image:** `modem_1_lwg_n-EVX01-sweep-r15-simstack4832.img`, md5
  `b7c813b3864513b2e486a139a5665e82`, 9,011,856 B.
- **Provenance:** the cumulative img-BYTE-patch lineage (the original EVX01 image +
  the campaign's byte patches; the final step = the one byte @img 0x6D04D1
  0x0F→0x12 = the stored 0x12E0 = 4,832 → **the verified 4,800-byte SIM stack
  allocation**, read live from the dumps). NO source rebuild ever produced r15:
  its layout = the archived-ELF layout (the SetCustomData literal 0xF31A10E4 —
  the r15-vs-fresh-link discriminator, Round 13/16).
- **Image-only changes vs the original EVX01:** the accumulated byte patches of
  the r11→r15 lineage (the r11 reporter-nop @0x10E3C0 + the stack-size bytes
  0x6D04D1/0x6D04D0-region + the earlier sweep patches), all DATA/prologue-level
  — none relocate code.
- **What a source rebuild would change:** everything that matters — flash #18
  proved the fresh-link class (v3/v3b/v4) dies pre-SIM at the ephy
  Data_Seq_Type assert. **A source rebuild cannot reproduce the r15 SIM-reaching
  behavior; the r15 lineage is only continuable by img-byte patching.**

## 2. Can the B0 87 completion metadata be recorded on r15?

- **No existing diagnostic interface:** the r15 image contains no DIAG instrument
  (the v3's instrument = a source change; its image crashes pre-SIM).
- **The minimal r15-based candidate = an img-byte instrumentation** (the proven
  technique of this project's second workspace: the cave patches — e.g. the r246
  DFSR-capture cave, 22 insns in unowned space, capstone-verified):
  redirect ONE (or two) SIM_CMD return site(s) in the r15 image to a small cave
  that reads the completion state — **expected/actual length, SW1/SW2, the
  error/TOUT flags, the HISR/interrupt state** — and emits it through the
  EXISTING print plumbing (the DRV_ICC_print/TRC channel that r15 already uses
  for its CMD-header prints). No payload bytes, no subscriber data.
- **The error exit v3 missed:** the same technique covers the @4069-class exit —
  a second redirect — because on r15 the patch is placed at the actual return
  instructions in the r15's own bytes (no source coverage problem exists).
- **Completion vs an exchange interrupted by fatal 521:** the completion line is
  printed AT the return, before any subsequent command or fatal. Three outcomes
  are distinguishable in one attempt: (a) a completion line with the fields, then
  the next CMD — a completed exchange; (b) a completion line with error state —
  a completed-but-erroneous exchange; (c) NO completion line and the fatal 521 in
  the window — the exchange was interrupted by the cascade. The attempt markers
  (the CMD-header stream + L1usim_Reset OK + the fatal/restart markers) already
  exist in the r15 trace format.

## 3. Offline-checkable vs runtime verification

| Checkable OFFLINE (now) | Needs RUNTIME (a future approved capture) |
|---|---|
| The r15's SIM_CMD return-site VAs and instruction bytes (the r15 layout = the archived ELF layout — the symbol/offset work is offline) | The patched image reaching B0 87 (the r15's SIM phase = historically reproducible) |
| The cave-space candidates in the r15 image (the unowned/0xFF regions; the branch-distance feasibility of the Thumb redirects) | The reproduction of `B0 87 → 521 → restart` in the SAME attempt |
| The byte-exact patch set and its verification diff vs r15 | The DIAG lines' actual emission through the print plumbing |
| The print-plumbing path (the existing CMD-header prints prove the channel is live on r15) | The interpretation of the fields (the W2 routing table) |

**The capture informs the r15 failure ONLY IF** the instrumented image reaches
B0 87 and reproduces the 521 → restart sequence in the same attempt — the r15
lineage is the only class that does this (established), so the img-patched r15 is
the correct carrier.

## Verdict: **FEASIBLE**

- **The evidence:** the r15 reaches the SIM phase and reproduces the 521 chain
  (the established behavior); the img-byte instrumentation technique is proven in
  this project (the second workspace's cave lineage); the print channel is live
  on r15 (its own CMD-header prints); the return sites and cave space are
  offline-derivable from the r15 image + the archived ELF.
- **The smallest proposed change:** one redirect at the RX-complete/SW return
  site in SIM_CMD (the r15 image's own bytes) + a ~40–60 B cave printing
  `exp/act/SW/err/tout/brr` + an attempt marker (the exchange/reset counter) —
  optionally a second redirect at the error exit. Metadata only.
- **Verification against r15:** (i) the offline diff = exactly the redirect
  bytes + the cave (nothing else, hash-recorded); (ii) the ELF-symbol check that
  the untouched code is byte-identical; (iii) the runtime criteria: the same boot
  phases, the same B0 87 → 521 → restart chain, and the new DIAG line at the
  exchange; (iv) the r15 rollback = the current verified image.
- **Stop point:** no implementation, no patch authored, no device work — this
  review ends at the feasibility verdict. The implementation + flash would
  require the user's separate approval.
