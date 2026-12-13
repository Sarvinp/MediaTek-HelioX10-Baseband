# r16-diag build — ready for review (2026-12-14, Hermes)

**Change:** diagnostic logging in `SIM_CMD` (driver/devdrv/usim/src/
icc_switchControl_mtk_0.c), metadata only — no response payload bytes are ever
printed (the target READ BINARY is SFI 7 = EF_IMSI; raw-payload logging stays
deferred to a dummy-USIM stage per the SFI-7 review note).

At every `SIM_CMD` completion (success AND error paths) one line is emitted:

`[SIM_DRV]DIAG: exp=<expected rcvSize> act=<recDataLen> SW=<SW1><SW2>
err=<Error> tout=<SIM_TOUT reg> brr=<SIM_BRR reg> cause=<N> imask=<SIM_IRQEN reg>`

`cause`: 1 = the TOUT interrupt completed the exchange, 2 = the count/RXTIDE
completion, 0 = neither observed (itself diagnostic). Additionally a one-byte
interrupt-state record (`sim_rx_done_cause_g`) is set in the interrupt handler's
TOUT and count-complete branches and cleared at each exchange start.

## Edits (7, all applied; diff in r16diag_source.diff)

1. global `sim_rx_done_cause_g` before SIM_Rxhandler
2. cause=2 in the count-complete branch
3. cause=1 in the `SIM_STS_TOUT` branch (after the existing TRC70 tag-0x8 print)
4. `SIM_DIAG_DUMP` helper (kal_sprintf + register reads — no struct SW fields)
5. cause reset at SIM_CMD entry
6. dump before both `return SW` completions
7. dump on the entry error exit

Compile: the EXACT original command recovered from build/LCSH6795_LWT_L/LWG/bin/
log/devdrv.log:199 (via-file response build, -Werror) — clean pass, zero warnings.
Object replaced into `lib/libdevdrv.a` (member count verified 1); relink via an
adapted relink.sh (the control==archived assertion relaxed — a source change
legitimately alters the payload; both control and trial link the new source).

## Artifacts and hashes

| artifact | size | md5 |
|---|---|---|
| trial payload (diag + trial-stack config) | 9,011,268 | `a486f4f93acb0ef6f490f24cdcd24fe5` |
| control payload (diag + original config) | 9,011,268 | `fcb2d402af573102c8a2837012654b6e` |
| trial-vs-control diffs | 1 byte | the stack-config byte (trial.syscomp.obj, the r14-level +1 KiB) |
| payload padded to the r15 region (288×0xFF) | 9,011,556 | `4d9dcce95b6701e9658ef117e10303b3` |
| **r16-diag flashable IMG** | **9,011,856** | **`902b3edc8199424f4baca7a46e1e5afc`** |
| r16-diag IMG sha256 | | `93a384a594c0e1d868d6f3cebf651ba938246b87847c8ab271e6116948d4ee13` |

IMG construction: r15 donor hdr64 (unchanged) + padded payload + r15 tail236
(unchanged) → identical size/envelope to r15; the DIAG string verified present in
the payload. Note: the relinked binary carries the ORIGINAL task-table layout —
the img-level stack byte-patch mechanism does not apply; the diagnostic run's SIM
stack comes from the trial config (4,032 B, the r14 level). If the fatal still
fires, every exchange up to it will already have printed its DIAG line.

Rollback: r15 (`b7c813b3…`) staged and verified; the restore is the proven
one-file flash.

## Files

- `r16diag_source.diff` — the review diff (2,790 B)
- `modem_1_lwg_n-EVX01-sweep-r16-diag.img` — the flash candidate (NOT flashed;
  flash #15 awaits separate approval)
- server: /root/moly-build-evx01-20261203 (edited source + .orig-r15base backup),
  /root/r16diag_mtk_0.obj, /root/r16diag_payload_padded.bin,
  /tmp/codex-r11-source-audit.xBVG4MaJ/relink_r16diag/ (control + trial bins,
  payload-diff.txt, logs)
