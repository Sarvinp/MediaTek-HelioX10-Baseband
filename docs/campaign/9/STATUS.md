# MOLY-on-HTC Frontier — modem-ver-9 (2026-09-19)

## Where it stands
MOLY firmware now BOOTS and RUNS on the HTC One M9e (past the pre-clock hang that
blocked rounds in modem-ver-7/8). It dies ~2s into init on RF custom-data
validation asserts. Phone restored to stock (READY/LTE).

## The key that unlocked boot (modem-ver-9/pristine-moly.img)
SSSS header + payload + **HTC-style EEEE sign tail** (tail format:
`...01000000 45454545 06000000 02000000 00...008090010000000000 6976422F7F442D77FBF7E40FB36E93E8CD168269 45454545 FFFFFFFF`).
Zeroed tail (ver-8 round 1) = sign-check mangling. Bypass kernel boot-htcfix5
must be on mmcblk0p40 (md5 09969c5bfd8268086d233303dace1121).

## Assert-totem chain (each patch reveals the next check)
| Round | Assert | Fix applied |
|---|---|---|
| r2 | ephy_rf_error_check.c:171 para1=5 | EPHY stub 171 -> bx lr @0x1ecf78 |
| r3 | ephy:177 para1=5 | + stub 177 @0x1ecf94 |
| r4 | ephy:85 para1=1 | + stub 85 @0x1ecde4 (generic matcher: push 07b5 + `movs r2,#line` + pop 0ebd) |
| r5 | mml1_rf_mipi.c:387 | + NOP 10B @0x4776aa (movw r2,#0x183; ldr r1; blx veneer) — falls into `movs r0,#0; pop` |
| r6 | ephy:135 para1=1 para2=3, then mipi:387 AGAIN (Gen_Data re-entered, seq-generator returns fail) | + stub 135 @0x1ecee0 |

## Root-cause understanding
Gen_Data 387 = unknown/invalid write-sequence type from RF custom tables.
EPHY checks = table content invalid for sub-band 5 / TRx type 3.
The MOLY build's RF custom data (custom/modem/el1_rf/MT6795_LTE_MT6169_CUSTOM,
custom/modem/mml1_rf/MT6795_MMRF_DRDI_CUSTOM) does not match HTC himaruhl's RF
front-end. Stock HTC modem carries the correct tables (binary, RE'd PDFs in
D:\htc-modem: EPHY_CUSTOM_CustomDataPointerArrayInit, LTE-RF-custom-pointer-
initializer). Source-fix = port HTC's tables; not available as source in any
tree we have.

## CAUTION
Next asserts would be bypassed deeper into MIPI/RF init — wrong MIPI sequences
physically drive HTC's PA/antenna front-end. Continuing to blind-patch risks
real RF hardware stress. This is the principled stop line.

## Image lineage (all in D:/htc-modem/modem-ver-9/)
- pristine-moly.img        7bf7c0c4f5e9  (EEEE tail, boots-to-assert baseline)
- moly-nosbmipi.img        6476262e5dd2  (r2: 171)
- moly-nosbmipi-r3.img     5d53394f37d2  (r3: 171+177)
- moly-nosbmipi-r4.img     9817d4c0e2aa  (r4: 85+171+177)
- moly-mipi387-r5.img      253295fc5041  (r5: +mipi387)
- moly-r6.img              a34bda017f7e  (r6: +135)
- stock_modem_1_lwg_n.img  (restore = cp to /system/etc/firmware + reboot)

## Proper fix paths (if resumed)
1. Obtain HTC MOLY source drop (has himaruhl el1_rf/mml1_rf custom folders) →
   copy into tree, rebuild, repackage with EEEE tail. Clean, likely boots.
2. RE HTC's tables from stock_modem_1_lwg_n.img (runtime data, relocated) —
   weeks of work, PDFs are the starting map.
3. Continue stub-neutralizing — NOT recommended (see caution).
