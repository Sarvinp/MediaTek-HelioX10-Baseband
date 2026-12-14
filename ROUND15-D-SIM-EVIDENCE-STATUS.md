# ROUND15-D — Original SIM Problem: Evidence Status (2026-12-14)

## Milestones (all attributed to the **r15 build** after the provenance correction)

- **The last documented successful initialization:** the stock-fingerprint era
  (flashes #13/#14): the stock modem + the stock DB → **SIM READY, registered on
  IR-MCI, zero storms**. This proves the device, the antenna path, and the DB can
  reach READY.
- **The r15 build (the campaign base):** boots `md1:4/3/3`; SIM NOT_READY; the
  null-byte storm (~2,497 [EXC] + the fatal 521 per the earlier capture; the card-2
  test = 2,216; the no-card = 0).
- **The first documented failure milestone:** the APDU divergence — the first 42
  exchanges identical to stock; at exchange #43, after `b0 87 00 09` (READ BINARY,
  SFI 7 = EF_IMSI, 9 B), the r15 skips `b0 86`/`b0 92` and issues a re-select
  (`a4 8 4 2`) instead.
- **The TOUT observation (the r15-build trace):** the stock fires dozens of
  SIM_STS_TOUT (enum 1170) per exchange; r15 emits zero — the runtime
  controller-timing divergence, unexplained.

## Attribution corrections applied

- r16d_a.muxraw and the 86-CMD/521/DNL data = **the r15 build** (the round-14
  re-attribution). Any earlier statement assigning them to the v3/#15 build is
  superseded.
- The v3 build's runtime = unmeasured; the v3 DIAG-silence claim = withdrawn.

## Which conclusions remain unsupported

- **Receive corruption vs the driver's post-receive decision:** the current evidence
  cannot distinguish them. The trace shows the driver's re-selection but not the
  response bytes, lengths, or status words of the divergent exchange. The DIAG
  instrument (v3) never emitted, and that trace is not available for the v3 anyway.
- **The TOUT non-firing cause:** the controller-timing root is unproven; only the
  absence in the trace is documented.
- **The dump-machinery contamination** of the KSATSIM watermark (the ghost frames):
  a hypothesis from the r15 inner-frame analysis, never confirmed.

## What the existing evidence IS sufficient for

At a general level, the evidence supports: **the r15 build reaches the EF_IMSI read,
receives a response it does not accept as valid, and takes the re-select path,
repeating until the task assert (521)**. Whether the response was actually corrupted
on the wire/clock (a receive failure) or was valid but rejected by a divergent
driver-state check cannot be resolved without the response-byte metadata.

## Requirements for the future protocol-level validation

- An isolated laboratory environment (no live network dependency).
- A synthetic test USIM with dummy credentials (the campaign law: no real
  subscriber identifiers in the logs; the raw EF_IMSI payload logging = allowed
  ONLY against the dummy card).
- A build with the working RX-metadata instrumentation (the v3 instrument's
  uncovered-returns fix is designed but never validated at runtime).

## Explicitly unresolvable from the current artifacts

- The exact byte content of the divergent response.
- Whether the SIM clock/TOUT timing divergence is the cause or a symptom.
- The v3 build's SIM behavior (never measured).
