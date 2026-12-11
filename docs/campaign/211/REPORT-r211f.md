# REPORT-r211f — Band5_TX terminator fix (assert class closed)
2026-11-03 — follows REPORT-r211e.md.

## Diagnosis (from the r211c/9eedc7c3 verdict evidence, Temp/r211c_9eed_dmesg.txt)

The 11:36 verdict: assert MOVED to para(1,10,0) — TX pass, TABLE[10].
Mechanism, fully resolved:
- With VERNO-002 + correct SIZE_TABLEs, the by-band records now regenerate
  from nvram_el1def.c defaults (= static table rows, SIZE_TABLE[band] bytes)
  and the nvram read-path hook hands the consumer clean records. RX band1 no
  longer asserts (r210a/c-r211a/b behavior gone).
- BUT the walker then continued across the TX family and hit
  LTE_Band5_MIPI_TX_DATA (= Band_ind 9 = TABLE[10], the table pointed to by
  the TX_DATA_TABLE initializer comment "// Band_ind=9"): its 13th row is a
  legacy EMPTY row `{ 8490, 2, 63, 0x0000, { all-zero sub-entries } }` —
  word0 = 8490 (non-zero, so the walk does NOT stop) but all five sub-slot
  halfwords at +8/+16/+24/+32/+40 are 0 → EPHY_ErrorCheck_SubFreq_Zero,
  para(1,10,0), ephy_rf_error_check.c:105.
- The regenerated records COPY the static rows verbatim, so no NVRAM-side fix
  can avoid this row: the static row itself had to become a terminator.

Full walk audit (exact walker algorithm: 48 B rows, slots +8/+16/+24/+32/+40
non-zero, stop at word0==0) over all file-backed RX/TX/BYPASS_TX band tables
in the r211e ELF found exactly ONE offender: Band5_TX row 13. Tables that are
bss-backed (BandNone RX/TX/BYPASS, Band7/38/40/41_RX) are zero-initialized at
load, so any walk past their nvram-copied rows lands on zeros = clean stop.

## Fix

lte_custom_mipi.c (backup .orig-s3f = the r211e state): Band5_TX row 13
replaced with the standard r211a-convention terminator
`{ LTE_MIPI_NULL, 0, 0, 0, {{0,0,0} x5} }` + explanatory comment.

## Build + verification

- perl make.sh new BUILD_DONE_0, zero errors (r211f_new.log).
- ELF walk audit: 26 tables walked, **0 offenders** (every walked table now
  terminates: file-backed by an explicit LTE_MIPI_NULL row, bss-backed by
  zeros). By construction the mipi_subfreq_pre_scan walk can no longer raise
  SubFreq_Zero on any band, any pass.
- SIZE_TABLEs (RX/TX) still == ground truth; EL1_MIPI vernos still "002";
  nvram_external_read_data validation hook intact.
- Delivered: modem-ver-211/r211f.img md5 1d70cad502be43c994721ae126ae46ca
  (9,003,044 B, payload 10b1d7e4234c52ac3aa94bce603f677d, hdr/trailer
  byte-identical to boot-proven container) + paired DB
  67f8270783f1c8d59285f402e72dcbf0.
- Payload diff vs r211e = 16 bytes total (the single fixed row + link
  residue) — surgical.

## Flash decision key (Hermes)

FLASH r211f.img + r211f DB (paired). Supersedes r211e (and 9eedc7c3 r211c,
df48da2b, poisoned r211d).
- PASS signal: no type(5) assert at all; radio comes up; then measure the
  S1 signal gap (CSQ/URCs) and watch the r20x 3661119 question separately
  (S4).
- If ANY assert remains: the dmesg "filename/line/para" now decides directly —
  different filename/line = a NEW raiser (log it, re-attribute); same
  line 105 with a new (pass,band) would contradict the audit (record the
  dmesg + fsd log and stop guessing: it would mean a consumer outside the
  audited table set).
Rollback anchors: .pre = r206b cbddd922 + stock DB 5353d505.
