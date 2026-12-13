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

## 5-bis. The 1170/TOUT discovery — the exchange-interrupt divergence (same night, follow-up)

The numbered prints are `DRV_ICC_print(sim_printEnum, …)`; the enum maps
TRC45=1145 … TRC66=1166, TRC70=1170 (sim_drv_HW_def_MTK.h:481-575). Grep of all
three traces: r15 and card2 emit ONLY 1007/1009/1012; **stock emits dozens of
`[SIM_DRV] 1170 : 8, 3, <time>, 6, 0`** — `SIM_PRINT_L1SIM_CMD_TRC70` calls
inside the SIM interrupt handler's status branches:

- tag 0x7 = `SIM_STS_TXERR` (→ State = SIM_SERIOUSERR)
- **tag 0x8 = `SIM_STS_TOUT` — stock fires it DOZENS of times during NORMAL
  exchanges (State=3 SIM_PROCESSCMD, cmdState=6)** — the MTK driver uses the TOUT
  interrupt as the end-of-response marker in T0.
- EVX01 r15: **ZERO 1170 lines — the TOUT interrupt never fires during its
  exchanges.** The same source tree (V24) contains the identical TRC70 calls
  (mtk_0.c:2004-2358); the divergence is runtime, not code.

Also found: the DMA/non-DMA dual path is config-gated by `SIM_ADDDMA` — which is
UNDEFINED in the EVX01 build tree (no definition anywhere) → EVX01 compiles the
non-DMA byte path, same as stock's observable behaviour. The config does not
split the builds either.

What remains after this: on EVX01, responses complete via the RXTIDE
(expected-count) path (mtk_0.c:1929 `SIM_SetRXTIDE(recsize+2-recDataLen)`) while
stock's exchanges cycle through TOUT completions. **Zero TOUT interrupts on EVX01
means the controller's timeout mechanism never triggers there** — consistent
with a controller timing/clock-programming divergence at runtime, and it makes
the TOUT/BRR register values the next runtime capture target (they are plain
MMIO registers of the SIM controller: SIM_TOUT/SIM_BRR).

## 7. v2 review fixes applied — FINAL build (2026-12-14, later)

Codex review fixes, all applied and rebuilt:

1. **`saw_tout` / `saw_rxtide` recorded separately** (two globals), and the REAL
   exchange end path recorded separately (`end`: 1 = TOUT-interrupt end, 3 =
   SW-success end — the SW-complete branch before `SIM_SetEvent_MTK(SIM_SUCCESS)`;
   0 = other).
2. **Independent print buffer** `sim_diag_buf_g[400]` — the DIAG line no longer
   shares `sim_dbg_str` with the normal SIM trace.
3. **Stack parity with r15 restored:** the trial.syscomp.obj stack stored value
   patched 0x0FE0 (4,048) → 0x12E0 (4,832) → runtime allocation **4,800 = r15**;
   verified single-anchor (`e0 0f` occurs exactly once) and confirmed in the link
   (trial-vs-control = exactly 1 byte = this config byte).

FINAL flashable IMG (`modem_1_lwg_n-EVX01-sweep-r16-diag.img`, 9,011,856 B):
- md5 `5ab31b754d63c1d0d1eaa630995e7afe`
- **sha256 `3a1582c681f061cb3e8c0ffbed4807105dd69dc4d77904bd3a8546afab52c75b`**
- DIAG line format (metadata only, independent buffer):
  `[SIM_DRV]DIAG: exp= act= SW= err= tout= brr= saw_tout= saw_rxtide= end= imask=`
- payload integrity: padded-payload md5 `141ecdc3d917bc921806ba61b84eea91`
  verified against the server-side value; the new DIAG format string confirmed
  present in the payload.

The earlier `93a384a5…` image = the superseded v1 build (single `cause` field,
shared buffer, 4,032 stack) — withdrawn. Flash #15 remains deferred until this
build's review is accepted.
