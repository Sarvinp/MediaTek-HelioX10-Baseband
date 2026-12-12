# r14 deployment blocker — no supported deployment path under the stated constraints (2026-12-13/14, Hermes)

Request: run the r14 handset test **if a supported deployment path exists**;
keep firmware verification enabled; do not use or rely on a modified loader or a
signature bypass; otherwise make no handset changes and report the exact blocker.

## Verification performed (read-only; no handset writes)

- Handset attached (FA5C1BJ00501), boot completed, modem UP
  (`md1:4/3/3`), SIM `NOT_READY`, SELinux Enforcing.
- The live modem firmware file was read back and matched the **r13b** image
  exactly: site bytes @0x10CAEA = `00 20 00 bf` and page-2197 md5
  `620f0b67a91f7f74151bc5be745b7110` — identical to the r13b reference.
  The MD is **executing that custom image right now**.

## The exact blocker

r14 is an **unsigned, self-built MOLY image** (EVX01-tree relink; no campaign
patches beyond the ready candidate's one table byte). Loading any self-built
image on this handset requires the **htcfix6 boot kernel — a 12-byte
signature-bypass patch** (`sec_ccci_file_verify()` forced success, kernel
0x68b524/0x68b544). This is the campaign's foundational, byte-level-proven law
(phase-285): self-built image signatures **can never match** (no HTC signing
keys exist; the signature is body-bound to the image with the 148-byte EEEE
tail), and with verification enabled an unmodified stock boot kernel refuses
the image at load — SFMT verify fail → `md1:1/0/0`, zero MD execution, the
falsifiable signature proven across the r262-era 370-sample chronology.

Routes examined against the constraints:

| route | status under "verification enabled, no bypass" |
|---|---|
| file-replace of `/system/etc/firmware/modem_1_lwg_n.img` + htcfix6 boot | **excluded** — htcfix6 is itself the signature bypass |
| file-replace + stock boot kernel | verification fails; MD never loads (proven) |
| SP Flash / bootrom write of r14 | still fails at boot-time verification; full-ROM flash is destructive and adds nothing |
| vendor signing / re-sign with patched keys | requires the missing HTC keys, or a modified loader — excluded |
| NVRAM / DB / AT routes | do not participate in image loading |

Additional consequence worth recording: the stated constraints would also
invalidate the **current** running baseline — r13b (and r11/r13 before it)
execute only under the bypassed boot chain. There is no custom-MOLY state,
including a revert, that satisfies "verification enabled, no bypass".

## Handset changes made

None. Read-only checks only; state after: r13b live, modem UP, SIM `NOT_READY`,
SELinux Enforcing, rollback image staged at `/data/local/tmp/modem_r11.img`.

## What would make r14 deployable

An explicit decision to run the trial on the existing bypassed boot kernel (the
campaign's standard route used by r7→r13b). If authorized, the candidate is
ready: `modem_1_lwg_n-EVX01-sweep-r14-simstack4048.img`
(md5 `aed28d9d59d7cad72e2df9a35caa4e07`, sha256 `3d3dde3d…`, mirrored at
`/tmp/codex-r11-source-audit.xBVG4MaJ/r14-candidate.img`), one byte vs live
r13b, full flash + on-handset verification procedure (KSATSIM allocation 4,032
via the EDBGINFO verifier, then the 521/READY verdict tree) staged with a
one-file rollback.

## References

- Phase-285 signature-gate root cause: `docs/campaign/` (REVISED-PLAN.md line
  references; EVX01-TRIAL handoff).
- Prior rounds: EVX01-R13-R13B-SIM372-20261213.md (flash #9-10),
  EVX01-R14-CANDIDATE-COORDINATION-20261213.md (candidate + Codex coordination).
- This report committed to `campaign-results` on 172.16.150.217.
