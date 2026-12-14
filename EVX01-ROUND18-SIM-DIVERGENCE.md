# EVX01 — Round 18: SIM NOT_READY Multi-Track Investigation (2026-12-14)

Continue from `6ced94e`. Read-only; the phone stayed on r15. The goal: the first
measurable stock-vs-r15 divergence, or the precise missing observation.

## 1. The comparison, narrowed to the first divergence

**The capture attributions (with the evidence):**

| Trace | Build | Card | Evidence |
|---|---|---|---|
| `stock_card2_text.txt` (2,203 CMD headers) | **stock** | card 2 (per the filename) | the full APDU continuation sequence; the stock print set |
| `r16d_a_text.txt` (86 CMD headers) | **r15** | card 1 or 2 (uncertain: the session 221958 sits after the card-2 test; the [EXC] count ≈ the card-1 class) | the session ROM = r15 (the round-14 chain) |
| `stock_reference_text.txt` | — | — | **corrupt** ("Out of L2 trace buffer", binary garbage) — not usable, not the alignment source |

**The side-by-side at the divergence (both windows at the same reset attempt? NO —
see the gap):**

| # | STOCK (line) | command | R15 (line) | command |
|---|---|---|---|---|
| 40 | 3290 | `a4 8 4 4` | 44810 | `a4 8 4 4` |
| 41 | 3319 | `c0 0 0 21` | 44821 | `c0 0 0 21` |
| 42 | 3358 | `b0 0 0 1` | 44832 | `b0 0 0 1` |
| 43 | 3399 | `b0 87 0 9` (EF_IMSI, Le=9) | 44844 | `b0 87 0 9` (EF_IMSI, Le=9) |
| 44 | 3439 | `b0 86 0 2` — **40 lines later, same session** | 46878 | `a4 8 4 2` — **2,034 lines later, a NEW session** |
| 45 | 3477 | `b0 92 0 1` | 46887 | `c0 0 0 21` |
| 46 | 3515 | `a4 …` (continues in-session) | 46900 | `b0 0 0 a` |

**The gap content (r15, lines 44845–46877, 2,035 lines):** 1,062 empty;
113× `+CEREG=1`; 90× `OK`; 84× `CCCI_FS CMPT_Read`; 68× `[L2]`; 52× `AT_R`;
46× `AT_I`; 12× `+CME ERROR` — **the AT/network-registration phase, not SIM work.**

**The new characterization of the first divergence:** in r15, the SIM session
**terminates at the EF_IMSI read** — the continuation commands (b0 86/b0 92) are
never issued; the modem proceeds to the network phase; the re-select at #44 opens a
**new SIM session** (a later reset attempt). The stock continues in-session at the
normal pace. The two windows are NOT from the same reset attempt.
`09` = the requested length; **the actually received length has no direct witness**
(any value asserted for it would be fabricated).

## 2. The five angles

| Angle | Supporting | Contradicting/limiting | Missing | The result |
|---|---|---|---|---|
| Card/line | the session termination right after the read; the card axis closed | no byte/length/SW of the response | the response metadata | incomplete-vs-complete-vs-unlogged **cannot be distinguished** |
| Timing/controller | the stock's ~40-line normal pace vs the r15's immediate termination | the TOUT absence = a message fact only; no timing measurement | the hardware SIM_CLK/IO capture | the hardware state = **not directly recorded**; only the print difference is established |
| Driver decision | the re-select = the observed behavior; the session end = the decision point | the static driver logic = identical (the aligned comparisons) | the driver's internal error/status at the termination | which re-select path fired = **unknown**; both a corrupted and a valid response remain compatible |
| Build/config | the r15 = the same driver family; the stock = READY | the build-family statement = too coarse | the stock-vs-r15 runtime state diff at the same point | the effect = bounded only at the family level; the RF findings are excluded from this track |
| Capture reliability | the alignment = two files from two sessions/cards (the card possibly differs!) | the stock file = named card2; the r15 card = uncertain | an in-trace build/card marker | the divergence = robust (the sequence classes, not the counts); the card mismatch = a recorded caveat; the stock_reference file = corrupt and unused |

## 3. The two rival explanations, head-to-head

**A. The divergence begins BEFORE the driver's decision** (the card/line returned a
different response, or the controller received/completed it differently).
If A is true, at that exchange we would see: a short/corrupt/never-completed
response (the RX flags, a timeout, an error print), with the driver logic identical.
**B. The divergence begins IN the driver's decision** (identical data/length/SW
arrive, but the validation or next-command choice differs).
If B is true, we would see: a complete, clean response logged, then the branch.

**The decision table:**

| The next observation's outcome | It points to |
|---|---|
| The response short/corrupt + an RX error/timeout flag | A (the receive side) |
| The response complete/clean + the branch anyway | B (the driver) |
| The response unlogged entirely | undecided (the logging gap) — go to the independent line capture |
| The wire shows good bytes + the internal flags show bad | the controller-vs-line split inside A |

**The current data prefers neither**: the session termination is equally compatible
with A and B.

## 4. The minimal laboratory comparison (design only, nothing executed)

**The reproduction criterion first:** with a test USIM and a synthetic subscriber
profile, run the stock and the r15 on the bench. If the test card does NOT reproduce
the reported divergence, the result is recorded as "not reproduced" — nothing more.

**If reproduced, the minimal simultaneous record on a common time base:**
1. The wire capture (SIM_CLK/IO at the ISO7816 resolution) — the response bytes,
   length, and timing at the EF_IMSI exchange (independent of both builds' logging).
2. The existing diagnostic print window (the CMD-header stream) — the command
   sequence and the session boundary.
3. The internal observation (the one requiring instrumentation): **the driver's
   response-validation state at the session termination — the error/status variable
   that the re-select branch reads** (the v3 instrument's rcvSize/recDataLen/SW/
   Error/TOUT/BRR fields as designed, or the driver-state dump at the branch).
   Reason: the wire + the print stream alone CANNOT distinguish A from B; the
   branch's input variable is the only direct discriminator.

**Sufficiency:** items 1+2 = necessary but not sufficient; item 3 = the sufficient
discriminator. All three = the qualified-specialist laboratory requirement (the
isolation, the synthetic credentials, the sanitized logs — per the Round 16/17
specifications).

## 5. The closing decision (the four questions)

1. **The first divergence actually shown:** at exchange #43, after `b0 87 00 09`
   (the EF_IMSI read), the r15 build's SIM session TERMINATES (no b0 86/b0 92; a
   2,035-line AT/network phase; then a new session's re-select) while the stock
   continues in-session 40 lines later. NEW vs Round 17: the divergence is a
   session termination, not a command skip.
2. **Which explanations remain open and why:** both A (the pre-decision receive
   difference) and B (the driver's decision difference) — because no witness of the
   response's content/validity or of the branch's input exists. The timing family
   remains a sub-cause of A, unmeasured.
3. **The most valuable next observation:** the driver's response-validation state
   at the session termination (the branch's input variable). Its outcomes route
   per the decision table: corrupt+flag → A; clean+branch → B; unlogged → the wire
   capture.
4. **What obtaining it requires:** the instrumented build (the v3-class DIAG with
   the uncovered-returns fix — a flash, the user's approval) OR the specialist wire
   capture + the state dump (the laboratory). Available right now: neither; the
   design + the reproduction criterion + the exact variable names are in this
   report. The [EXC][L1DMA] counts are NOT used as SIM-exchange evidence (per the
   standing retraction).
