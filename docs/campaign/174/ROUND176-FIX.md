# ROUND 176 — THE MISMATCH: 14 DATA TABLES TRUNCATED

## r175 test result (flashed, failed, stock restored)
- r175 (bypass=1, 13 BYPASS NULLs, RX events fixed, no NOPs) → asserts at
  **ephy_rf_error_check.c:135, paras (0, 10, 1)** in a ~120 s crash loop.
  Stock restored (md5 60ec997c verified), phone back on IR-MCI LTE.

## The find (full custom-vs-stock table differ — TABLE-DIFF-REPORT.md)
Every one of the 14 per-band DATA tables in our port is TRUNCATED vs the
stock-decoded reference (lte_custom_mipi_stock_tables.h):

| table | custom rows | stock rows |
|---|---|---|
| Band1/3/5/8/39/40_RX_DATA | 9 (B40: **1**!, B7: **1**!) | 11 |
| Band1/3/5/7/8/39/40_TX_DATA | 12 (B5: 13) | 14 |

Missing: the final duplicated write row AND the LTE_MIPI_NULL terminator.
All other row content is byte-identical (verified semantically).

## Why this explains EVERYTHING
The composite builder/scheduler walks DATA tables expecting stock-complete
content. Truncated arrays → the walk reads zeros/garbage past the end:
- **:85** (combine fed NULL/out-of-bounds DATA row) — r173/r174 era
- **:387** (type-0 row reaching MML1_MIPI_Gen_Data) — r174b era
- **:135 (0,10,1)** — row 10 of an 11-row-expectation walk — r175 era
One root cause, three faces. The NULL-terminator-only fix in r175 was
necessary but not sufficient — the tables were short by whole rows.

## r176 content (built from patched server source)
- 14 DATA tables restored to stock-exact row sets (incl. B40/B7 RX_DATA
  which had collapsed to 1 row)
- everything from r175: bypass=1, 13/13 BYPASS NULLs, RX EVENT fix, no NOPs
- server backup of r175 state: lte_custom_mipi.c.r175.bak

## Expectation
No ephy assert (:85/:105/:111/:135) and no :387 — the walker sees exactly
what stock sees. If bars: begin stability watch, then CFUN=1 cycle test.
If a NEW assert site appears: it is genuinely the next layer — decode with
the r176 ELF archived in source_snapshot/.
