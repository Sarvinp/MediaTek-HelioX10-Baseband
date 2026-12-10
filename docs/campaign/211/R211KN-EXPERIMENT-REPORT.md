# r211k→n EXPERIMENT REPORT — root cause of custom-build radio failure FINALLY isolated
Date: 2026-11-08 | Phone: himaruhl, stock 1.10.709.2 + Magisk 25.0 root + SIM READY (restored)

## EXPERIMENT CHAIN (all file-level, all md5-gated, one step → verify → next)
| Build | Change | Result |
|---|---|---|
| r211k (8cc96e41) | sandbox-audited PA-DB vernos 001 + all S3 fixes | type(5) line-135 paras(0,1,3) at t=52s — same as r211i |
| NVRAM fix attempt | deleted 8 poisoned `_001` descriptor records → r211k regenerated them from its OWN defaults | line-135 STILL fires (t=105s) — **the generic defaults themselves contain the poison** |
| r211m (4d6695ca) | 4-byte true bypass: nop.n the bl to EPHY_ErrorCheck_TRx_Event_Type | line-135 BYPASSED ✅ → modem progressed → NEW assert: **mml1_rf_mipi.c:387 paras(0,0,0)** |
| r211n (e7ea797f) | all 15 EPHY_ErrorCheck_* wrappers → bx lr (entire validation layer off) | got past ephy_rf_error_check.c entirely → **mml1_rf_mipi.c:387 persists** |

## DECODED MECHANISMS (capstone, byte-cited)
1. MML1_MIPI_Gen_Data @0x476C4C (r211k.elf): MIPI sequence generator. Validates mode ∈ {1,2,3,4,5}
   and bit-count==8 for modes 3/4/5; on violation calls the assert printer (blx 0x3fb458,
   r0=filename 0x72e518, r2=387/384) and **returns 0** (generation failed).
2. Our generic tree's MIPI tables contain rows whose mode/bit-count values are OUTSIDE the
   closed MML1 stack's accepted set → generation fails → MD exception → radio never up.
3. THREE independent closed-stack layers reject the generic data: libephy line-105 → line-135 →
   mml1_rf_mipi:387. This is not an NVRAM-version problem anymore — **the generic LCSH6795_LWT_L
   tree's RF/MIPI data format is structurally incompatible with this device's closed libs.**

## STRATEGIC CONCLUSION (matches PLAN.md's primary S2.4 suspect)
Project flavor mismatch CONFIRMED at data level: generic LCSH6795_LWT_L vs HTC MT6795_HIMAR
LWG_DSDS_CUSTOM. The tree, built with the generic flavor, produces RF/MIPI tables its own closed
libraries reject. Fixing this inside the LWT_L flavor means porting HTC's RF glue row-by-row
(open-ended). The alternative the evidence now points to: **build the HTC flavor
(MT6795_HIMAR LWG_DSDS_CUSTOM) from the same tree** — its generated tables/config would match
the device family by construction. Decision belongs to Hermes/user.

## PHONE STATE (restored, verified)
- /system: stock modem 60ec997c + stock HTW DB 5353d505 (r206b-named backups on /sdcard + PC)
- boot: 04d23523 Magisk boot; root working; magisk.db permanent grant intact
- SIM READY, baseband 1.1506V24P59.2508.1112_HTW, signal metrics live
- Artifacts kept: r211m/n imgs + make_r211m.py, r211k backups, dmesg evidence (TEMP/dmesg_r211{m,n}.txt)
- RECOVERY-PLAYBOOK.md (phase-214-restore-rebaseline/) covers every failure mode encountered.
