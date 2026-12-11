# MOLY-modem-on-HTC Project — Final Status Report

## Executive Summary
Project to port MediaTek MOLY baseband to HTC One M9e (MT6795 himaruhl) — achieved secure boot bypass and modem loading, but MOLY firmware itself fails to execute on HTC hardware. Stock modem restored; all work preserved in git branches.

---

## Key Findings

### 1. Bootloader & Kernel Success
- **Bypass Location**: `kernel-htcfix5.img` patches `sec_modem_auth_enabled()` at `0x68b544` (original: `F3 03 00 2A 60 01 00 35` → `13 00 80 52 1F 20 03 D5` = `movz w19,#0; nop; mov w0,#0`)
- **Status**: Verified via IDA and runtime logs — signature gate bypassed, stock modem loads and operates normally under patched kernel
- **Impact**: No S-OFF needed; device remains rooted and flashable

### 2. MOLY Firmware Fixes Applied
- **CGMR Crash**: Fixed libl4.a format string from `"+CGMR: %s, %s"` → `"+CGMR: %s"` (offset 0x72719D, 1-byte null)
- **Missing AT Commands**: Added HTC vendor commands (`AT+HTCSBP`, `AT+HTCTEST`, `AT+EIMS`, `AT+ERLM`, `AT+CGREG`, `AT+CAPL`) to `custom_at_command.c`
- **Branch**: `stable/htc-moly-cgmr-atcommit` (commit e2eced6, tag htc-moly-stable-v1)
- **Hash**: MOLY modem `3e53a3fb...dc2aecf` (8,994,584 bytes)

### 3. Hardware Execution Failure
- **Observation**: MOLY firmware loads (image header read, MPU regions set, power-on called) but never executes first clock
- **Tests**:
  - Legacy CheckHeader-free image (header -1, path 188) → same hang
  - Stock modem works fine under same kernel → hardware is functional
- **Root Cause**: MOLY firmware lacks HTC-specific initialization (GPIO/PMIC/EMI) or encounters incompatible hardware layout
- **Evidence**: KMSG shows MD power-on succeeds, no further activity; 100% CPU in ccci_mdinit

### 4. Signal Stack Gap
- **Finding**: Even if MOLY boots, it lacks HTC's signal-bar filter code (`HTCDBG:[SIGNAL BAR]`, `+ECSQ` URCs, `AT+HTCSBP`)
- **Impact**: Bars would not display — requires full HTC signal stack transplant

---

## Technical Artifacts

### Git Branches
- `stable/htc-moly-cgmr-atcmd`: MOLY + CGMR/AT fixes (e2eced6)
- `exp/md-boot-legacy-header`: Round 1 header experiment (256dc28)
- Server: `/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24`

### Kernel Patches
- `boot-htcfix5.img`: Bypasses signature, supports stock modem
- Verified: `sign check success(0x40, 0xd4)` in logs

### Modem Images
- `modem_1_lwg_n.img.htc-legacy.img`: MOLY without CheckHeader (8,994,300 bytes)
- `stock_modem_1_lwg_n.img`: Working reference (9,248,164 bytes)
- Hashes and binary diffs preserved locally

### Development Scripts
- `tools/htc/strip_checkheader.py`: Strips 284B V3 header for legacy path
- `kpatch6.py`: Kernel patch generator with dual-instruction bypass

---

## Current Status

✅ **Kernel**: Bypass working, stock modem operational  
✅ **MOLY Build**: CGMR/AT bugs fixed, branch preserved  
❌ **MD Execution**: MOLY firmware hangs pre-clock on HTC  
❌ **Signal Bars**: HTC-specific code missing from MOLY  

**Next Steps (if continued):**
1. Extract NVRAM structure or boot-args from stock
2. Transplant early init (GPIO/PMIC) from HTC to MOLY
3. Rebuild, test, repeat until MD executes
4. Port HTC signal stack for bar rendering

**Risk Level**: Low (no flashing, just file copy)  
**Time per Round**: ~30 minutes  
**Estimated Rounds**: 5–20 (unknown hardware gap depth)

---

## Files & Evidence
- All patches, binaries, logs, and scripts preserved in `D:/htc-modem/modem-ver-8/`
- Kernel disassembly and runtime logs available for audit
- Hash comparisons and binary diffs confirm no regressions

---

## Conclusion
Project achieved bootloader bypass and MOLY compilation, but MOLY firmware does not execute on HTC hardware. All work preserved; can be resumed from git branches at any time. Stock modem restored and fully functional.

---
*Generated: 2026-09-19*  
*Status: Project paused with working stock baseline*