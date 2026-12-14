# ROUND15-A — Provenance Audit (2026-12-14)

## Canonical artifact manifest

| Artifact | Size (B) | MD5 (16) | Capture/created | Claimed build | Verified build | Identity evidence | Status |
|---|---|---|---|---|---|---|---|
| modem_…-r15-simstack4832.img | 9,011,856 | b7c813b3864513b2 | Dec 13 02:59 | r15 | **r15** | SetCustomData literal 0xF31A10E4; the second AI's ROM match vs f15_ref | confirmed |
| modem_…-r16-diag.img (flash #15, "v3") | 9,011,856 | 5ab31b754d63c1d0 | Dec 14 00:19 | v3 | **v3** | SetCustomData literal 0xF31A1264; the mode-0 table literal 0xF31E016C | confirmed |
| modem_…-r16-diag-v3b.img (flash #16) | 9,011,856 | 521fdf230e47800c | Dec 14 00:52 | v3b | **v3b** | literal 0xF31A1264; the entry @IMG 0x1E8F24 | confirmed |
| modem_…-r16-diag-v4.img (flash #17) | 9,011,856 | b61abd6731cffa66 | Dec 14 01:10 | v4 | **v4** | identical to v3b except the syscomp config byte | confirmed |
| f15_ref.bin (= 221938.bin) | 94,226,959 | 27929fd9cda99cac | Dec 13 22:21 | (was labeled "#15") | **r15 runtime** | 7,669,528 ROM bytes match the r15 IMG; the SetCustomData literal 0xF31A10E4 | confirmed |
| f17_ee_big.bin (= 011203.bin) | 92,842,262 | 35f301dab7b5d35d | Dec 14 01:12 | #17 | **#17 (v4) runtime** | the +0x130 mapping; the literal 0xF31A1264 | confirmed |
| r16d_a.muxraw | 6,839,332 | e60cadf01e9fa272 | Dec 14 00:49 | (was labeled "#15 capture") | **r15 runtime trace** | its session's dump (221938.bin) = the r15 ROM; one session = one build | **inferred** (the session-level evidence; no direct build marker inside the trace) |
| r16diag_f17.muxraw | 4,770,239 | 882c8bbc31f5a855 | Dec 14 02:47 | #17-era | **#17-era** | the session 011058 = the crash-loop window | inferred |
| r16diag_crash.muxraw | 4,797,105 | c1d031ebc6969c08 | Dec 14 01:02 | #16-era | **#16-era** | the session 003922 = the flash #16 window | inferred |
| EL31_000 (CALIBRAT) | 302 | 16155c32879c4a9d | the device pull Dec 14 02:27 | LID 0x119 | **LID 0x119** | RAM byte-match 300/300 | confirmed |
| EL52_001 (CALIBRAT) | 2,402 | 26a65219c27ea934 | the device pull Dec 14 02:27 | LID 0x151 | **LID 0x151** | RAM byte-match 432/432 + the trace CMPT_Read | confirmed |

## Superseded findings (marked, not deleted)

All live in `EVX01-RF-NVRAM-CHECK-20261214.md` (the appendix "the changed previous
results" + the rounds 11–14). Pointer table:

| Superseded statement | Where it appeared | Corrected conclusion |
|---|---|---|
| "r16d_a = the #15 capture" | the round-6 phase-4 / the summary | r16d_a = the **r15-build** trace (the round 14, the phase 1) |
| "86 CMDs / the 521 / the DNL counts of #15" | the rounds 6–7 phase 2 | belong to the **r15 build** |
| "the #15 build registered at the ELF VAs" | the round 11 | that read described the **r15 build**; the #17 registered at the +0x180 VAs |
| "the mode-0 table is zero in #15" | the round 8 | zero was read at the #17's address; the r15's own table @0xF31DFFEC is **populated** and identical to #17's |
| "the selector chain never executed in #15" | the round 8 | superseded by the round 14: the table is built in both; **the walk remains unconfirmed in r15** |
| "the v3 build's DIAG silence was observed" | the rounds 6–7 | never observed: no v3 trace exists; only the source-level uncovered-returns analysis stands |
| "f15_ref = the #15 runtime reference" | the rounds 6–13 naming | f15_ref = the **r15 runtime reference** (the name kept for continuity) |

## Acceptance check

Each observation above carries its build via the literal-anchored mapping
(the SetCustomData +0xFC literal) or the ROM byte-match — not via the filename.
Trace-level attributions that lack an in-trace build marker are marked **inferred**.
