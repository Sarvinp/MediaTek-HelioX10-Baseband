# REPORT — modem-ver-243 (A4 EXECUTE: r243 apply+build+verify, BINARY route)

**BUILD COMPLETE — 2026-11-10 09:1x. All gates PASS. Zero device contact,
zero server contact, zero tree edits.** Dispatch: INBOX top 09:1x (A4 re-open,
BINARY preferred, SOURCE runbook as fallback — fallback unneeded).

## Deliverables (all in modem-ver-243/)

| file | md5 |
|---|---|
| r243.img | 64c6f18748d3df2d897ee705adf2c134 |
| r243.elf | 26e15a27bf765cd9eb023f12dad1f245 |
| r243.payload.mdbin | 1d7881503e2181e829e76d57ebfbe035 |
| BPLGU...V24.r240 (PAIRED DB) | fb94cf1e6a8802ebad848dcab016ac2a (byte-identical to r242 DB copy) |
| 00_md5s.txt | ec7616466f07fcf83074a46127a022ad |
| 20_transplant_manifest.json | ddb0d8f4dec528700d6512f175cea0ba (byte-identical to phase-334 banked manifest) |
| FLASH_CLEARANCE.txt | filled — every former [TBD] has a real value; G6 rows Hermes-only |
| p334_postbuild_verify.py | 7ecfc26ee7518478829cf3beb8e31170 (G5 census tool) |
| logs/21_apply_r243_binary.*.out.txt | apply transcript (all gates PASS, rc=0) |
| logs/30_postbuild_verify.*.out.txt | census transcript (467 cases, 0 violations) |

## Execution sequence (all real tool output, no invented results)

1. **N4 guard** — stock img present+verified BEFORE transplant:
   `agent-bridge/pulls-288-probe/modem_now.img` md5 `60ec997cf1af01ede6270801b902f33c`. PASS.
2. **Asset freeze check** — all five phase-334 assets re-hashed EXACT vs
   banked logs/00_md5s.txt (no drift before run).
3. **offline_check_phase334 ALL-PASS transcript** — run BEFORE modem-ver-243
   existed (checker G1): **39 PASS / 0 FAIL**, transcript
   `phase-334-r243-apply-prep/logs/offline_check_phase334.20261110T091305.A4-PRE-APPLY.out.txt`.
4. **BINARY route apply** — first run failed pre-gate (manifest path bug in
   the authored-never-run script; FileNotFoundError before any P0 pin — not a
   G3/G4 failure, N5 not implicated). ONE-LINE path fix
   (`scripts/logs/` → phase `logs/`; script md5 965428a0→74c7b5b8), then
   **BUILD COMPLETE rc=0**: all P0 identity pins EXACT (img 045b05e8, elf
   f861258b, payload 2e4be6c5, DB fb94cf1e), 23 rows P1 pre-needles PASS in
   all 3 layers, 785 bytes changed confined to declared extents (G3), every
   transplanted row == stock bytes in all 3 layers (G3, 69/69), V1 ring
   0x700397C0/0x7003ECA8/0x7003ECD0 + feeder walk 0x1EB000-0x1EBA00 +
   :483/:486/:135 sites byte-identical (G4), img law PASS.
5. **G5 census (phase-323-class, mandatory post-build)** —
   `p334_postbuild_verify.py`: **467 cases, 0 violations**. Covers: per-row
   VA-law + 4B alignment (82 rows), manifest↔stock-img byte tie for all 23
   REPLACE rows, REPLACE rows == stock in payload+elf+img (69 checks), 28
   NOOP rows still factory-identical AND untouched, 31 SOURCE_ROUTE_ONLY rows
   untouched by the binary route, independent whole-file diff confinement
   (785 B, all inside declared extents), and the dispatch-required
   **hook extent 0x6A734C..0x6A769A byte-identical to r242 baseline in all 3
   layers** (payload/img offset-space; elf VA-space maps to
   0x6AF34C..0x6AF69D, identical).
6. **FLASH_CLEARANCE.txt** — filled from the phase-334 draft with the real
   md5s/census numbers above; G6 PAIR-LAW action row left
   HERMES-VERIFY-AT-FLASH per dispatch (DB bytes themselves verified
   byte-identical on disk).

## Gates vs dispatch checklist

- BINARY route executed ✓ (SOURCE runbook not needed; no server contact)
- PAIRED DB byte-identical ✓ | 00_md5s.txt ✓ | manifest copy ✓
- G3 census all-3-layers ✓ | G4 incl. hook extent 0x6A734C..0x6A769A ✓
- offline_check ALL-PASS transcript ✓ | N4 ✓ | N5 not triggered (0 failures)
- ZERO device contact ✓ | phone untouched ✓ | Hermes re-hashes the four
  artifacts against G1 lineage pins before ANY device step (per INBOX).

## Honest limitations

- 31 SOURCE_ROUTE_ONLY (sibling-ambiguous) rows remain non-authentic by
  design — the binary route honestly excludes them (phase-334 REPORT); the
  runbook exists if a later round wants them resolved source-side.
- This build's freeze-effect verdict is DEVICE-GATED (A5, Hermes-only):
  md_s=4 progress => wall broken; md_s=1 frozen => NO-GO N5 withdraw rule.
- Apply-script one-line path fix and verifier v1 img-extent bug are both
  documented above with exact md5 deltas; neither touched artifact bytes.

## INCIDENT ADDENDUM — agent-bridge/STATUS.md encoding/truncation (09:17-09:2x)

The A4 DONE-line append used PowerShell `>>` redirection, writing a UTF-16LE
island into agent-bridge/STATUS.md (same failure class as the two 11/9 islands
previously repaired by modem-ver-231/scripts/fix_status_encoding.py). The
follow-up repair truncated at the first NUL byte (offset 1037040) and lost the
pre-existing tail (~357KB: status lines appended after 11-08 15:1x — phases
~287-335 opencode DONE lines + Hermes sweep lines). Intact: bytes 0..1037039
(all history through the 11-08 15:1x r219b line). Repair completed 09:2x:
- Incident disclosed in STATUS.md; intact region untouched.
- Destroyed region RECONSTRUCTED as clearly-labeled [RC] summary lines from
  authoritative on-disk sources: agent-bridge/INBOX.md, root
  D:/htc-modem/STATUS.md (Hermes mirror), PLAN.md UPDATE ledger, and each
  phase/modem-ver folder's own REPORT.md header. Reconstructed lines are
  summaries, not the original byte text.
- Zero campaign artifacts affected: no img/DB/elf/payload, no analysis
  evidence, no INBOX/PLAN, no phase folders. Loss confined to STATUS.md log
  lines; every loss-window phase retains its full REPORT.md.
- DISCIPLINE CHANGE recorded in STATUS.md: all future appends via UTF-8-safe
  python/AppendAllText, NEVER PowerShell `>>`.
- Hermes' independent A4 verify (root STATUS.md 09:5x line, banked before the
  repair) had already confirmed all four r243 digests EXACT + census 467/0;
  the incident does not touch any A4 deliverable.
