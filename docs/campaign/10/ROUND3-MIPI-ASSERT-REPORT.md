# Round 3 — EPHY MIPI Assert: Root Cause & Fix Preparation (2026-09-19, modem-ver-10)

Device state during this round: analysis only — no device writes.
Phone left on: stock modem (verified working) + htcfix5 kernel.

---

## 1. Where R2-A left off

R2-A (pristine MOLY image, htcfix5) was the deepest failure yet: the MD
**executed our ROM correctly** (kernel CCCI1-DUMP showed our vector stubs at
MD ROM base, loaded from file+64 via `signature_check_v2` offset — entry was
RIGHT) and then died in a boot ASSERT loop:
`exception type(5):ASSERT, filename=ephy_rf_error_check.c, line=171, para0=1, para1=5, para2=0`.

Correction of earlier rounds: the "header not exist" / "header size = -368773624"
log lines are **non-fatal noise** (verified in kernel source
`ccci_util_lib_load_img.c`: `check_md_header` sets `ret=0` and continues; the
garbage size word `08 f6 04 ea` exists at the same spot in stock's image too).
Loader logic: `img->offset = signature_check_v2(...)` = 64 → body loads from
file+64 → MOLY ROM0 with vectors. **Entry was never wrong for pristine.**

## 2. Root cause chain (all verified offline)

1. `ephy_rf_error_check.c` has no source in-tree — it lives in the prebuilt
   `mtk_rel/LCSH6795_LWT_L/LWG/lib/libephy.a` → object `ephy_mipi_data.obj`.
2. Assert line table decoded from the ELF string pool + thunk immediates:
   line 171 = **`Subband_MipiDataTable`** check.
3. `ephy_check_subband_MipiDataTable` (ROM 0x1eba40) disassembled: walks
   48-byte subband entries; requires `entry.freq_low(+8)` and
   `entry.freq_high(+40)` to equal a compiled-in u16 reference table
   (ROM 0x6fc396, 4 quadrants × 45 bands); also ascending-frequency check.
4. Reference decodes as real LTE band edges. para1=5, para0=1(TX) →
   expected 8240..8490 = **LTE Band 5 UL 824–849 MHz**; para2=0 = first
   subband entry.
5. Caller `EPHY_RF_CheckRFMipiDataTable` (ROM 0x1ecb21) iterates 14 LTE
   bands × {RX=mode0, TX=mode1} over runtime tables `LTE_MIPI_RX/TX_DATA_TABLE`
   (EXTSRAM/.bss pointers, `f2791a98`/`f27a7e8c`).
6. These runtime tables are **NVRAM-overridable**: `NVRAM_EF_EL1_MIPI_*`
   LIDs exist (`custom/modem/common/ps/ul1_nvram_editor.h` etc.) and
   `UL1D_MIPI_StoreNvramDataToMipiRx/TxDataTable` functions copy NVRAM →
   runtime tables at boot. Phone's MD NVRAM (`/data/nvram/md/NVRAM/`:
   CALIBRAT/EL1B..EL1O 2162B each, NVD_DATA/EL1A_000 2106B) was written by
   **HTC stock W15.06** firmware.

**Conclusion:** generic MOLY V24 dev-time validation rejects the HTC-written
MIPI NVRAM data (version/format skew between W15.06 and V24) → ASSERT at
boot → WDT reset loop → no radio. This is the true blocker, two layers
deeper than the signature story this project started with.

## 3. Fix prepared (not yet built into a full image, not yet tested)

Approach: keep HTC's NVRAM RF data (it is the real calibration for this
hardware — discarding it would be worse), neutralize only the dev-time
validation asserts:

- Patched `ephy_mipi_data.obj` inside `libephy.a` (server):
  - `.text.ephy_check_subband_MipiDataTable` @obj 0x1f8 → `bx lr; nop`
  - `.text.ephy_check_subband_MipiTpcSectionData.part.5` @obj 0x2a8 → `bx lr; nop`
- Same 2×4 bytes patched into the prebuilt image (correct body mapping
  file = 64 + ROM; prologues `2de9f843`/`0b4630b5` verified before write):
  `D:\htc-modem\modem-ver-10\modem_1_lwg_n.img.mipi-nop.img`
  8,994,488 B, 8 bytes differ from pristine,
  sha256 `a894d6c1a73a16370352d847c2da8ae37ec737ba8206ec62c00b1b7ab3f70710`
- Originals preserved: `libephy.a.orig`, `ephy_mipi_data.obj.orig` committed.

Server branch `exp/ephy-mipi-check-nop` (commit `ed3dd32`, from
`stable/htc-moly-cgmr-atcmd`): patched lib + originals + notes
(`tools/htc/patches/EPHY-MIPI-NOP-NOTES.md`). Tree left on stable.

Risk assessment: the checks are pure validation (they log/assert, they do
not transform data). Worst case if some NVRAM fields are genuinely
incompatible beyond format: MD asserts/crashes elsewhere later — next
assert's file/line will name it (same decode method applies).

## 4. Ready-to-run test (R3-A) — needs explicit go

Phone is already on htcfix5 (no kernel work needed); rollback proven:
```
adb push D:/htc-modem/modem-ver-10/modem_1_lwg_n.img.mipi-nop.img /data/local/tmp/md-test.img
adb shell "su -c 'mount -o rw,remount /system && cp /data/local/tmp/md-test.img /system/etc/firmware/modem_1_lwg_n.img'"
adb reboot
# after ~2.5 min:
adb shell "su -c 'dmesg | grep -aE \"exception type|filename =|line =|CLDMA clock|ccci_mdinit\"'"
adb shell "getprop gsm.version.baseband; getprop gsm.sim.state"
# rollback: cp /data/local/tmp/stock_modem.img back + reboot
```
Success criteria: no `ASSERT` loop; `gsm.version.baseband` reports
`MOLY.LR9.W1423...`; SIM reaches READY. If a NEW assert appears, its
filename/line goes through the same decode (minutes, offline).

## 5. Files this round

- `modem_1_lwg_n.img.mipi-nop.img` — test image (patched)
- `moly.elf` — pulled ELF for local analysis
- `analysis/ccci_util_lib_load_img.c` — kernel loader source (evidence §1)
- Server: branch `exp/ephy-mipi-check-nop` @ `ed3dd32`
