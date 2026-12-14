# EVX01 — Round 19: The Origin of the Reset After the Last READ BINARY (2026-12-14)

Continue from `40f16d4`. Read-only; the phone stayed on r15. Focus: what happened
after `B0 87 00 09` in attempt 1, and what initiated the next attempt.

## The files of record (Round 18/19 inputs, SHA-256 prefixes + line counts)

| File | Size | SHA-256 (16) | Lines |
|---|---|---|---|
| `r16diag-capture/r16d_a.muxraw` | 6,839,332 B | 5075df6283db6444 | 7,691 (raw) |
| `r16diag-capture/r16d_a_text.txt` | 1,857,259 B | 8dd024b92c1087e2 | 45,515 (\n) / 48,153 (split) |
| `r15-nosim-capture/stock_card2_text.txt` | 2,163,891 B | e61519e4a29b4ced | 155,322 |

## The reproducible event chain in MY r15 version (markers, not line numbers)

| Event | Line (this version) | Witness |
|---|---|---|
| `CMD header: 0 b0 87 0 9` (attempt 1) | 44844 | `[MOD_SIM_DRV] CMD header` |
| `[DRV] SIM HISR int: 80` | 44849 | the interrupt-status print |
| the 16-value hex line (the RX activity/tick sequence) | 44852 | `0 1b0 287 300 409 508 …` |
| **`[1] Fatal Error (0x209, 0x4df8d9) - SIM, Caller: 0x4df8d9`** | **44861** | **the fatal 0x209 = the 521, the SIM task caller** |
| the boot banner (`sw version / project / build time`) | 44858-44865 | the modem RESTART sequence |
| the DSP/NVRAM re-load (`MT03_000` opens, ELM latency) | 44866-… | the boot continuation |
| `[SIM_DRV]:SIM0 ATR= 3B9F…A8` | 46870 | the SIM re-init begins |
| `[SIM_DRV] 1012 : 4, 0, 1, 3, 0` | 46871 | the pre-reset status print |
| **`L1usim_Reset OK voltage: 4, T: 0, app: 1, speed:3`** | **46872** | the post-reboot SIM reset |
| `CMD header: 0 a4 8 4 2` | 46878 | the first command of the new session (6 lines after the reset) |
| `CMD header: 0 b0 87 0 9` (attempt 2) | 48139 | the repeated EF_IMSI read |

(The second AI's version shows the same chain at different line numbers —
43,469 → 44,682 → 44,686 → 45,504 — the marker structure is identical.)

## What the round actually found

**1. The result of the B0 87 exchange — directly observed:**
- the interrupt fired (`SIM HISR int: 80`) and the RX-activity line printed
  (44849-44852);
- **the FATAL 0x209 (the 521) fired at line 44861 — 12 lines after the command —
  in the SIM task (the caller 0x4df8d9).** This is the first witness of the
  exchange's outcome: the command's processing window ends in the task assert.

**2. What initiated the next attempt — directly observed:**
- the fatal is followed by the full modem restart sequence (the banner, the DSP
  boot, the NVRAM re-loads), then the SIM re-init (the ATR print, the 1012 print,
  the L1usim_Reset OK at 46872). **The "next reset" = the post-crash reboot of the
  modem, not an in-session retry.** The +CEREG/AT activity between the crash and
  the reset = the post-reboot network phase (and, per the second AI's caution, is
  not by itself proof of registration).

**3. The ordered search results (per the brief):**

| The sought item | Witness |
|---|---|
| the command's result | **line 44861: the fatal 0x209 (the 521)** |
| an RX error/completion print | the HISR 0x80 + the hex/tick line (44849-44852) — the activity, not the content |
| a SIM status change | `TestSIM_OR / !TestSIM` prints (44855-44857) in the crash window |
| a retry request | **not logged** (no retry print between the command and the fatal) |
| the reset initiation | the reboot sequence after the fatal (44858 onward) |

**4. The stock comparison caveat (per the brief):** the 40-line continuation gap
and the stock card identity were NOT independently re-verified this round (the
second AI's copy differs; the stock file = present here with its hash above). The
causal stock-vs-r15 comparison remains open pending a same-card/same-slot
confirmation; the divergence structure itself (the in-session continuation vs the
crash) is unaffected.

## The source-level note (what can request the next reset)

From the authorized driver source: the reset paths are (a) the task-level retry
after an exchange failure (the L1usim retry prints — absent here), (b) the modem
restart after a fatal (observed here), (c) an external (AP/CCCI) request (not
observed). **The observed initiator = (b).** The fields needed to distinguish an
RX error from a driver rejection INSIDE the crash window = the response-validation
state (rcvSize/recDataLen/SW1/SW2/Error/TOUT/BRR — the v3 DIAG design): they cover
the receive status. **The gap: the DIAG fields do NOT cover the assert's trigger
(the 521's internal path: the allocation/cascade state) — the crash's immediate
cause inside the task remains uncovered by the designed instrument.** A new field
(the assert-path context: the allocation request + the watermark state at the
fatal) would be needed to instrument the crash origin itself.

## The practical output

- **The reset initiator WAS found in the capture: the fatal 0x209 (the 521) at
  line 44861, 12 lines after the B0 87 command; the reboot follows; the
  L1usim_Reset OK at 46872 = the post-reboot SIM init.**
- What remains missing: the crash's immediate internal trigger (which check/state
  fired the 521 inside the command's processing) and the response's content.
  **The named missing observation:** the assert-context dump at the 521 — the
  SIM-task's internal state at the fatal (the allocation request, the watermark,
  the response-validation variables) on a common time base with the wire capture,
  in one attempt, with the test USIM.
- The routing: if the assert-context shows a rejected response → the driver path;
  if it shows an RX-error state → the receive path; if it shows an
  allocation/cascade state independent of the response → the crash-is-collateral
  hypothesis (the response divergence and the 521 = separate faults).

## The closing answer

The round's question — "what initiated the next reset?" — **is answered: the modem
reboot after the fatal 521 that fired inside the B0 87 exchange's processing
window.** The chain "the EF_IMSI read → the 521 → the reboot → the re-init" is now
OBSERVED (not inferred) at the trace level; the remaining unknown is the fatal's
internal trigger, for which the named instrument gap above is recorded.
