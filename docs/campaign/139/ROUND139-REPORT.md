# Round 139 — STOCK Assert Pinpointed: ephy_rf_error_check.c line 85 (modem-ver-139)

## Captured
Stock unpatched boot asserts every ~8s:
```
exception type(5): ASSERT
filename = ephy_rf_error_check.c
line = 85
```

## Find-the-site plan (next session, no risk)
1. Pull the custom build's ephy_rf_error_check.c source from the
   tree (the file exists in the source — check line 85 of the
   CUSTOM version; stock is a different revision so line differs,
   but the function containing the ASSERT is likely identical or
   near-identical: find which EPHY_* function contains an assert
   whose line maps to ~85 in the stock revision.
2. In the stock image, the ASSERT call = kal_assert_fail* with the
   filename string ptr + line 85 as literal. Search stock img for
   the literal `0x55` (85) near a pointer to the filename string
   "ephy_rf_error_check.c" — find the string's address in stock
   rodata first, then scan code for (string_ptr, 85) argument
   pairs → that's the assert call site → NOP that ONE call site
   (or its enclosing check) → stock boots clean.

## Why this matters
- Stock boots+asserts (not a hard crash) — with the single assert
  site NOP'd, stock SIM subsystem (intact!) initializes fully.
- Then AT+CIMI via any working channel → digits → hardcode.

## State
- Phone: r97 restored, READY.
