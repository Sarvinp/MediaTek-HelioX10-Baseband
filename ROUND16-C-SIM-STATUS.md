# ROUND16-C — Original SIM Investigation Status (2026-12-14)

Independent of the RF assertion investigation. All items carry their build
attribution (the r15 build unless noted).

## Observed behavior (the documented facts)

1. The stock fingerprint (the stock modem + the stock DB) reaches **SIM READY and
   registers** on the same hardware — the last verified full success.
2. The r15 build boots `md1:4/3/3`, stays **NOT_READY**, and asserts fatally
   (kal_assert 521) in the SIM task after repeated re-selection cycles.
3. The APDU-level alignment: the first 42 exchanges identical to stock; at
   exchange #43, after `b0 87 00 09` (READ BINARY, SFI 7 = EF_IMSI), the r15 build
   skips `b0 86`/`b0 92` and issues a re-select.
4. The empty-tray test: zero storms, clean reset retries — the storm is
   card-traffic-dependent.
5. The card-2 test (a different card, a different ATR/speed): the same class of
   failure — not card-specific.
6. The stack-size axis (3,008/4,032/4,800): all fatal; the fault PC moves with the
   size — not a stack overflow.
7. The clock-gate static comparison: 13 functions identical, including the SRCLK
   writes — the digital config matches.

## Proposed explanations (still open)

- The receive corruption at/after the EF_IMSI read (the response rejected as
  invalid) — consistent with the re-selection; the byte-level cause unobserved.
- The TOUT/controller-timing divergence (the stock fires SIM_STS_TOUT per exchange;
  r15 emits none) — the trace-level fact stands; the mechanism unproven.
- A divergent driver-state check rejecting a valid response — not excluded; no
  direct evidence either way.

## Retracted explanations

- The [EXC][L1DMA] lines as per-exchange corruption evidence (the TRACE-ALIGN
  retraction: the early-boot channel-table dump).
- The SIM_ADDDMA split (undefined in the tree).
- The stack-size hypothesis (closed by the 3-size test).
- The card-quirk hypothesis (closed by the card-2 test).
- The free-running noise hypothesis (closed by the empty-tray test).

## Unresolved questions

- Receive corruption vs the driver's post-receive decision — undistinguished
  (the response metadata never captured).
- Whether the first behavioral divergence **causes** the eventual fatal: the
  evidence shows the divergence precedes the re-selection loop and the loop precedes
  the 521, but the causal chain from a rejected response to the task assert
  (via repeated allocations/watermark corruption) is **inferred from the task
  structure, not directly observed**. The current reports do not independently
  verify each link.
- The v3 build's SIM behavior — unmeasured.

## Missing observations

- The divergent exchange's response bytes/length/SW (requires the working RX-metadata
  instrument, or the raw-payload logging against a dummy USIM).
- A timing measurement of the SIM clock/TOUT at the hardware level (a scope/analyzer).
- A valid v3-runtime trace (would validate the instrument design before any future
  flash).

## Negative-evidence discipline

The absence of a diagnostic print (e.g., the 1170 TOUT lines in r15) is **not**
treated as proof that the hardware event never occurred — only that the message was
not seen in the capture. All "zero lines" statements in the prior reports carry this
reading after Round 16.

## Privacy note

No subscriber identifiers, authentication material, or private response payloads
were accessed or are quoted anywhere in the SIM corpus.
