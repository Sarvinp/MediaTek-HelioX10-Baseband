# EVX01 — Re-entry Defect CONFIRMED (source + dump + host model) 2026-12-14

Labels: [SOURCE INSPECTION] = the pinned files; [DUMP EVIDENCE] = the pinned
verifier re-run; [HOST MODEL] = host_reentry_test.py (synthetic, metadata-only);
[DEVICE] = none this pass (no device work authorized or performed).

## 1. Pinned inputs — all verified

| Artifact | SHA-256 | Result |
|---|---|---|
| custom_imsi_thunk.c | 56c1920d…69907a | MATCH |
| custom_sim_driver.c | 3535f554…b085b9d | MATCH |
| evx01.elf | 5e73f29d…83e90b | MATCH (local copy = the pinned ELF) |
| r15 IMG | ee3a6fc0…b5cf170 | MATCH |
| f15_ref dump | 1018346f…fb5773 | MATCH |

The frame verifier was re-run on the local host (an in-process ELF32 symbol
parser replaced the unavailable GNU `readelf`; **all pins and checks unchanged**,
the adaptation documented in verify_evx01_frames_local.py). Output: 22 functions
byte-agree between r15 and the ELF; exception markers verified;
INT_Exception_SP = task base + 32; r236_fired = 1, fill_ticks = 55 (snapshot);
**81/81 saved returns matched (66 direct + 15 indirect); 6 complete cycles ×
656 B = 3,936 of 4,800** — the handoff's reconstruction reproduced.

## 2. [SOURCE INSPECTION] The defect — the block at 176 is OUTSIDE the guard

- custom_imsi_thunk.c:144 `if (my_imsi_valid) return;` → 145 `++fill_ticks;`
- **153–175:** `if (!r236_fired) { …ctx gate… r236_fired = 1; }` — the one-shot
  flag gates ONLY the readiness test + flag assignment. The comment at 174
  ("close the gate permanently") **does not describe the code**.
- **176:** a NEW block starts INDEPENDENTLY of the flag: the allocation
  `construct_int_local_para` (178) and the initialization call
  `sim_get_ps_info(0, ctx)` (219).
- custom_sim_driver.c:219–225: `sim_get_logicalNum_from_app` calls
  `htc_imsi_try_fill()` BEFORE the ordinary mapping loop.

⇒ With `r236_fired = 1` and `my_imsi_valid = 0`, every resolver pass re-enters
the helper, **skips the gate entirely, and re-runs the allocation + the
initialization** — the unbounded cycle. [DUMP EVIDENCE] agrees: the flag was 1
in the dump, the stack holds 6 complete 656-B cycles, and the crash PC is
PMCE_Allocate_Partition — the NEXT cycle's inner allocation against the 4,800-B
guard = the fatal 521 "SIM".

## 3. [HOST MODEL] Falsification attempt — the defect reproduces WITHOUT corruption

host_reentry_test.py (identical stimuli for all variants):

| Mode | Variant | ops | first dup | nested | Fatal521 | peak stack |
|---|---|---|---|---|---|---|
| sync | baseline | 8 | **#2** | 7 | **YES** | 5,248 > 4,800 |
| sync | corrected | 1 | — | 1 (deferred) | no | 656 |
| async/asyncfail | baseline | 8 | #2 | 7 | YES | 5,248 |
| asyncfail | corrected | 2 | — | bounded | no | 656 |
| allocfail | all | 0 | — | — | no | 0 (clean abort) |

- **First duplicate entry: operation #2** (nested-entry #1 while op #1 active).
- **Clean synthetic completion alone reproduces the nesting** — no receive
  corruption is needed for this mechanism (my_imsi_valid sets only AFTER the
  outer returns; the re-entry happens DURING the outer pass).
- The corrected model: max 1 active operation; the nested lookup returns its
  normal mapping; the outer completes; **a later retry after a synthetic
  receive failure legitimately starts a new bounded operation** (no masking of
  incomplete work — the in-progress guard ≠ the one-shot flag ≠ completion).

## 4. The proposed minimal correction (source level, for review)

```c
static volatile kal_uint8 r236_busy = 0;   /* in-progress, distinct from r236_fired */
/* at the top of the 176-block path: */
if (r236_busy) return;                     /* nested: defer to the outer operation */
r236_busy = 1;
… construct_int_local_para … sim_get_ps_info(0, ctx) …
r236_busy = 0;
```
Preserves: the ctx gate + r236_fired semantics; the ordinary resolver mapping;
error propagation and the allocation-failure early return; later retries; card
removal/reset behavior (state is a single task-scoped byte, matching the
existing statics' scope). Not equating fired/success; no permanent suppression.

## 5. Remaining blockers / uncertainties

1. **PACKAGING (the release blocker):** the correction is source-level; the
   deployed r15 is an img-byte-patched binary. No-relink + no-cave rules apply;
   the linker map has no reserved executable section (closed at 7dfb39e). ⇒
   **No eligible IMG route on the r15 lineage for this fix** — it is deliverable
   as source + host test only. (A fresh source build carrying the fix would
   die at the ephy assert unless the sweep nops are also ported — and a fresh
   relink is excluded by this assignment.)
2. **The async-completion semantics on the device:** the dump's stacked frames
   evidence the synchronous nesting; the exact return/completion timing of
   sim_get_ps_info (and where busy would be released in a deferred flow) is
   unverified — the correction's release point may need the completion callback
   if the real flow defers.
3. The dump-to-trace link remains session-level (historical); the host model is
   a model, not device evidence; the two indirect dispatch targets were not
   recovered (the verifier's own stated limit).

## 6. Next decision

- Host test: PASSED (failing baseline + passing correction, identical stimuli).
- Eligible IMG: **NO** (packaging blocker above). Device run: not requested
  (no candidate image exists).
- The recommended next decision: review the source-level correction, and decide
  between (a) authorizing a full source-build validation path (a fresh relink
  WITH the sweep's ephy nop law ported — outside this assignment's rules), or
  (b) keeping the fix at source level and revisiting the W1/wire evidence track.
