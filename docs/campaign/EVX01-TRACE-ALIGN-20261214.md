# Offline trace alignment — stock vs r15, card #1, aligned at Reset OK (2026-12-14, Hermes)

Inputs pinned: EVX01 analysis ELF md5 `a9912e68…` / sha256 `5e73f29d…`; stock
analysis ELF md5 `f3522940…` / sha256 `c9083a4f…` (analysis ELFs — distinct
artifacts from the flashed IMGs, whose hashes are recorded separately).

## 1. Literal-pool re-verification

- `boot_init_usim_clock`: pool constant `0x88000454` present in BOTH pools ✓
  (verified properly — the pool word scan hit in both binaries).
- `boot_init_gptm/cldma/uart_clock`: the fixed ±0x20 pool window captured no
  words on EITHER side (empty == empty) — these were verified via the IDA
  decompiles instead; the window method is inconclusive for them, not a mismatch.
- `MD_TOPSM_SRCLK` constants `0x800B0044/0x800B0048`: not present within ±0x60 of
  either function start on EITHER side (window too small — both builds equally
  inconclusive; the decompiled constants remain the evidence).

## 2. Event order in the r15 trace (44,672 lines) — CORRECTED INTERPRETATION

| event | line |
|---|---|
| `[EXC][L1DMA]` channel-table dump block | **1,090 — BEFORE the SIM runs** |
| SIM `L1usim_Reset OK` (first) | **41,139** |
| APDU exchanges after Reset OK | 60 captured in the window |
| **first divergent exchange** | **#43** |
| **fatal 521** | **42,426** (= Reset OK + 1,287 lines) |

**Correction to the earlier session's reading:** the `[EXC][L1DMA]` lines are an
EARLY-BOOT L1DMA channel-table dump (thousands of channels, most empty,
`buf_rptr=0`, constant `stop_ptr` values), fired long before the SIM task runs —
they are NOT exchange-correlated and are retracted as a SIM marker. The
card/no-card correlation of storm *counts* was an artifact of per-session trace
segmentation (the no-card runs produced EE_ASSERT sessions with `.bin` dumps and
different segmentation).

## 3. The APDU divergence — precise point

The first 42 exchanges after Reset OK are **identical** between stock and r15
(SELECT/READ BINARY flow over the EF hierarchy). At exchange #43:

- stock continues: `b0 86 0 2`, `b0 92 0 1` (two further READ BINARYs), then
  `a4`, `c0 0 0 21`, `b0 0 0 c`, `a4 8 4 4`, `c0 0 0 21` …
- r15: **never issues `b0 86` / `b0 92`** — instead it re-selects (`a4 8 4 2`)
  and takes a different path (`c0 0 0 24`, then `b2 1 4 32`, `b2 2 4 32` READ
  RECORDs).

The last common APDU is **`b0 87 0 9` — READ BINARY, offset 0x87, length 9** (a
SHORT read). Its response is therefore the first data point where the two builds
part ways: stock accepts the 9-byte response and continues; EVX01 rejects/re-
covers (re-select). The first corrupted response is a SHORT read — which weakens
a "long-response HDMA" trigger for this specific first corruption.

## 4. HDMA evidence

- HDMA mentions in either trace: **zero**.
- The `[EXC][L1DMA]` lines: retracted as exchange evidence (see §2) — they are a
  boot-time channel-table dump, not the SIM HDMA path.
- The HDMA hypothesis now rests solely on the factory-test source hint
  (`"use non-HDMA mode to test again"`) — still a plausible r16 experiment (the
  enable bit at controller offset +52), but it no longer has trace-side support
  for the FIRST corruption.

## 5. Net reading

Both builds run the same 42-exchange opening (identical command sequence, same
ATR, same reset state). The first behavioral divergence is at exchange #43, tied
to the response of a 9-byte READ BINARY — EVX01 recovers by re-selecting where
stock proceeds. Everything before that is identical; everything after is the
flood + fatal. The next measurement that would split "response corrupted → driver
re-selects" from "driver chose a different (erroneous) flow on good data" is the
raw response payload of `b0 87 0 9` — which the current trace format does not
carry (only the AP-layer prints downstream). An instrumented print (r16) on the
RX-complete path dumping the first N response bytes would capture it directly.

Phone: r15 live, Enforcing, engines stopped, card #1 inserted, `NOT_READY`.
