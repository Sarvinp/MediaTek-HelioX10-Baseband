# EVX01 — W2 Viability Decision Record (2026-12-14, from f1a6920 + the follow-up audit)

Read-only; r15 and rollback untouched; no candidate, capture, or configuration change.

## The audit corrections (accepted)

- The proposed payload location 0x8482A8 = the **mml1_rf_debug object, a writable
  data segment** — not executable, not reserved. The 0xFF run = inter-section
  alignment padding, not free space.
- The normal-path merge loses the original residual on the fallback path — the
  site-A record design's residual read is not valid there.

## 1. The archived r15 build: no diagnostic extension, no reserved executable section

**Artifact:** `/root/moly-build-evx01-20261203/build/LCSH6795_LWT_L/LWG/bin/
LCSH6795_LWT_L_MDBIN_PCB01_MT6795_S00.map` (the matching linker map for the
archived ELF, sha256 prefix 5e73f29d).
**Evidence:** the Memory Configuration = ROM 0x00000000–0x00900000, RAM, VRAM,
TCM — and **no section named res/diag/scratch/spare/log exists anywhere in the
map**. The r15 image is the byte-patched stock: no source-level extension was
ever linked, and the ROM carries no documented reserved executable region. A
0xFF/zero run is padding, per the audit's rule.

## 2. No supported metadata-only method on unchanged r15

The three-way distinction required (valid normal completion / count-guard
fallback / late-error entry, same attempt) has no carrier on the unchanged image:
- **Valid normal completion: silent** — no print exists in the merge/SW region.
- **Count-guard fallback: the Leftlen print** — never observed in any trace;
  its tst_sys_trace gate is unproven at runtime.
- **Late-error entry: the ID-4 numeric series** — never observed; the gate is
  unknown; a generic ID-4 emission would not be branch evidence.
The response-buffer logging settings must remain untouched, and no external
observer of the driver's internal decision exists.

## 3. W2 implementation path: CLOSED

Both routes are exhausted: the img-patch route has **no legal cave** (no reserved
executable space; every payload location belongs to a linked object), and the
unchanged-image route has **no observation method** that makes the required
distinctions.

## The W1 bench requirements (the smallest external capture)

- **Equipment:** a SIM-interface analyzer (logic analyzer/oscilloscope on the SIM
  pads — clock + I/O) and a **synthetic/programmable USIM**. **Neither is
  confirmed available** in the current environment (both are external
  prerequisites; the project has no recorded access to either).
- **Procedure:** with the phone on unchanged r15 and the standard mdlog capture
  running, record the SIM wire during the boot/retry cycle. **Alignment:** the
  modem trace's CMD-header stream (session-scoped, with the L1usim_Reset and
  fatal/restart markers) identifies the B0 87 00 09 attempt; the wire capture's
  own clock identifies the corresponding 9-byte READ BINARY exchange (the command
  header on the wire is directly recognizable). **Reproduction = the B0 87
  exchange observed on the wire in the same session window as the fatal 521 and
  the modem restart.**
- **What a valid W1 capture answers:** what happened on the wire — the actual
  response bytes, their timing, and whether the card's reply was complete,
  short, or absent. **The driver's internal validation decision and the 521
  trigger remain separate questions** (they would still need W3-class
  assert-context evidence).

## Outcome: **W2 BLOCKED and W1 bench requirements identified**

- The archived artifact needed for any future W2 revival = a build with a
  documented diagnostic extension or reserved executable section — none exists.
- The decision-changing evidence: the linker map (no reserved executable region),
  the audit's ownership finding (the cave candidate = mml1_rf_debug data), and
  the print-gap analysis above.
