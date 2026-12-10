# Session Handoff: r196c + UMTS Table Transplant Plan
**Date:** 2026-10-26/27
**Phone state:** r196c (md5 1de3c148), stable, no bars
**NVRAM state:** Clean (regenerated from stock defaults)

---

## What r196c achieved tonight (first time ever on custom)

- +EIND: 64 sent
- +EIND: 128 sent (Edit 1: NOP bitmap gate + Edit 2: splice cave)
- CMUX negotiation: +CMUX: READY
- 12 DLC channels opened (ch 2,3,5,7,8,9,10,27)
- "Channel Setup Procedure Complete"
- RILD connected and sending AT commands
- AT frames flowing on /dev/pts/1 and /dev/pts/7
- Phone stable (no crash loop, no watchdog reboot)
- LR-safe trampoline (Edit 3: PUSH/POP fix for BX LR infinite loop)

## What's blocking bars

`wrevent_mipi.c:529` assert fires every ~9 seconds. The UMTS/WCDMA
MIPI tables in the custom source have NULL/zero entries. Stock doesn't
assert (has correct HTC tables). LTE-only RAT preference does NOT skip
UMTS L1 init — the walk runs regardless.

## Next session: ONE TASK

### UMTS/WCDMA MIPI table transplant from stock to custom source

**Source:** `real-phone-backup\firmware\stock_verified_20261021`
(NOT the old mislabeled firmware folder — use ONLY this verified image)

**Method:** Same as commit 1253ff1 (LTE table transplant):
1. Extract UMTS MIPI tables from stock binary (scan for UL1* structures)
2. Generate C source arrays (byte-exact: content + sizes + NULL terminators)
3. Replace the generic MOLY UMTS tables in custom source
4. Clean rebuild: `FORCE_GEN=TRUE ./make.sh 'LCSH6795_LWT_L(LWG).mak' new`
   on root@172.16.150.217
5. Flash, watch for :529 stop + registration

**Key files on server:**
- Custom UMTS source: `custom/modem/el1_rf/MT6795_LTE_MT6169_CUSTOM/`
  (UL1D/UL1T MIPI tables — check for WCDMA equivalents)
- Build tree: `/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/`
- Branch: `exp/htc-rf-transplant`
- Last commit: `1253ff1` (LTE tables)

**Build server:** root@172.16.150.217

## r196c patch set (for reference — these carry forward)

```
Edit 1: 0x3A1EE0: BPL→NOP (at_ready always sends EIND:128)
Edit 2: Splice cave @0x1E9DE0 (BL tcm_ready + BL at_ready with port switch)
         B.W redirect @0x3E7C2C → splice
Edit 3: LR-safe trampoline @0x1EA224 (PUSH {R4,LR}/BL/POP {R4,PC})
P1:     0x491690: IMSI validator bypass
P2/P3:  0x488D7C/0x488D7E: dispatcher redirect to trampoline
P4:     0x1EA220: PRACH nop
P5:     0x1E9CE4: per-band NVRAM read stub
P6:     0x1E9DDC: full NVRAM read stub
```

## Rollback images

| Image | MD5 | Path |
|-------|-----|------|
| Stock | 60ec997cf1af01ede6270801b902f33c | D:\htc-modem\phone-backup\firmware\modem_1_lwg_n.img |
| r190 | 446572bf0c58e99cab6f7c77f8f9e78b | D:\htc-modem\modem-ver-190\r190.img |
| r196c | 1de3c148e96e32f78128fb093f7530cc | D:\htc-modem\modem-ver-197\r196c.img |

## Recovery procedure (proven, from modem-ver-173)

1. Flash stock (60ec997c)
2. `chown -R radio:radio /data/nvram/md/NVRAM/*`
3. `rm -f NVD_DATA/* NVD_CORE/* NVD_IMEI/* SWCHANGE*` (DO NOT touch CALIBRAT)
4. Reboot → registration returns

For full wipe (when CALIBRAT is also corrupted):
1. Flash stock
2. Wipe CALIBRAT + NVD_DATA + NVD_CORE + NVD_IMEI + SWCHANGE
3. `chown -R radio:radio /data/nvram/md/NVRAM/*`
4. Reboot → modem regenerates from compiled-in defaults
