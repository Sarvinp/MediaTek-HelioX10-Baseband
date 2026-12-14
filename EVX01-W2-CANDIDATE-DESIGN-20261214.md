# EVX01 — W2 Limited Candidate: DESIGN COMPLETE, ASSEMBLY PENDING (2026-12-14)

From `4ff1d92`, under the offline-candidate authorization. The r15 image and
rollback untouched; no patch bytes committed to any image. Stopped per the
"If the limited design cannot meet these checks" rule — the exact remaining
step is named below.

## The corrected print map (per the directive, confirmed in the binary)

- The `Leftlen(%d) > expSize(%d)` string = the NORMAL-path count-guard warning
  (the sprintf+tst_sys_trace pair @0x10DC7C–0x10DC8A, buffer @literal 0x10DE08).
- The late error branch @0x10DD1E emits the numeric ID-4 records (incl. the
  response-buffer byte reads). A generic ID-4 emission ≠ branch evidence.

## The full decode of the instrumentation region (this pass)

- **0x10DC58/0x10DC60:** the two error-flag tests ([r5+44], [r5+43]) —
  nonzero → the late error branch 0x10DD1E. **The branch-entry = 0x10DC5E/0x10DC66.**
- **0x10DC68:** `cbz r7` — **r7 = the expected length**; zero → skip the guard.
- **0x10DC6A–0x10DC74:** the guard: `[ctrl+120]` = the controller residual
  (the actual count), `cmp r2,r7`, `bls` → in-range.
- **0x10DC76–0x10DC8A:** the OUT-OF-RANGE fallback: `strh r7,[r9]` (rcvSize :=
  the expected length — NOT a valid actual count), then the Leftlen print.
- **0x10DC8C–0x10DC8E:** the in-range: `subs r7,r7,r2; strh r7,[r9]`
  (rcvSize := expected − actual).
- **0x10DC92–0x10DCAC:** **the SW assembly** — `[ctrl+124] | ([ctrl+128]<<8)`
  into r8 — the merge point of BOTH normal outcomes, with the residual still
  live in r2 and the rcvSize value in r7.

## The candidate design (two trampolines, metadata-only)

**Site A — normal completion @0x10DC92** (both outcomes covered by one record):
replace `6863 f8b3 807c` (6 B) with `BL caveA` + NOP; caveA (re-executes the
two replaced instructions, then returns to 0x10DC98):
`W2N: res=%d rcv=%d SW=%04x` — reads `[ctrl+120]` (the raw residual), r7 (the
rcvSize value: exp−act on the in-range path, the fallback expected otherwise),
and the assembled SW bytes. **The fallback is detectable from the record itself
(res > exp ⇒ rcv is the fallback, not an actual count)** — satisfying scope 1's
explicit-fallback requirement.
**Site B — late-error branch entry @0x10DD1E:** replace `6863 f8b3 207c` (6 B)
with `BL caveB` + NOP; caveB (re-executes, returns to 0x10DD24):
`W2E: exp=%d f1=%d f2=%d` — r7 (the expected length) + the two error flags
([r5+44]/[r5+43]). **Branch-entry marker only** — execution reaching the marker
≠ SIM_CMD returning (scope 2); the actual RX length and the validated SW are
left unavailable on this branch.
**The records:** separate strings, printed through the sprintf+tst_sys_trace
pair (the Leftlen mechanism, buffer @literal 0x10DE08 reused — the sequential
single-task prints), **no response-buffer reads, the response-buffer logging
settings untouched** (scope 3).
**Attempt association:** the records interleave with the existing CMD-header
stream, the L1usim_Reset markers, and the fatal/restart markers on the same
session timeline (scope 3); missing output = inconclusive.
**The cave:** payload offset 0x8482A8 (a ≥256-B 0xFF region, verified in the
r15 image), VA-reachable by BL from both sites (delta ≈ +0x7376xx < ±16 MB).

## Preservation argument (to be machine-verified at build time)

- The replaced 6-byte sequences = re-executed verbatim inside the caves before
  the return; all other bytes byte-identical (the diff = 2×6 B redirected +
  the cave region).
- The count guard, the fallback write, the fault checks (the kal_assert sites
  @0x10DC50/0x10DC54 untouched), the return values (r8/r9 writes unchanged),
  and the rollback image = preserved.
- **Added stack use:** the caves push {r4,lr} (8 B) transiently within the SIM
  task's own stack — the deep-stack headroom verified in R14 (97.1% peak →
  the ~8-B transient = safe margin).
- **Logging dependency:** the tst_sys_trace gate (the same mechanism as the
  unobserved Leftlen print) — documented as the runtime unknown.

## The exact remaining step (the assembly blocker)

**The Thumb-2 encodings of the two trampolines and their BL relocations, plus
the disassembly-verified simulation of the patched image, were not completed
within this session's budget.** Per the campaign law (no unverified patch
bytes), the build stops here with the design fully specified: the sites, the
replaced bytes, the cave address, the record formats, the field sources, and
the preservation checks are all pinned above. The next session's work = the
~80-line assembler script (the cave code + the two BL/B relocations + the
format strings in the cave), the objdump round-trip verification of the patched
image, and then the SHA-256/diff/coverage deliverables exactly as the scope
requires.
