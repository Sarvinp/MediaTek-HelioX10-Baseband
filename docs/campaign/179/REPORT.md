# ROUND 179 — Instrumented asserts: identify the poison pointer
## Builds: r177, r177b-e, r177f
## Parent: modem-ver-176 (r175-r176d) | Next: modem-ver-180

## What was done
- r177: patched assert to report (row_ptr, evt) → pointer = 0xF27911F5
  = B39_RX_DATA+277 (mid-DATA garbage, not a valid table)
- r177b: disabled set-swap → same crash (swap NOT the vector)
- r177e: patched assert to report (band, evt) → band=10, evt=11
- r177f: 8 validating slot-loads with threshold+SAFE → :135 GONE

## Key finding
The pointer-array slots contain runtime garbage pointing INTO B39 RX_DATA
table content. The walker walks DATA bytes as EVENT rows → 10 "valid" rows
then garbage at row 10 → :135 assert.

## Crash progression
| build | crash | meaning |
|---|---|---|
| r177 | :135 (0,ptr,11) | ptr = mid-DATA garbage |
| r177b | :135 same | swap not the vector |
| r177e | :135 (0,10,11) | band 10 = slot 11 = BandNone |
| r177f | :85 | :135 fixed, DATA problem exposed |
