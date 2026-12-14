# EVX01 — 48h Service Recovery: Input Verification (2026-12-14, read-only phase)

## Verification results (all three PASS)

1. **The stock modem image** (the flash #13 reference): located as
   `stock_modem_1_lwg_n.img` (two identical local copies) —
   **9,248,164 B, md5 prefix `60ec997c`** = the recorded archive value. ✓
   (The recorded name `modem_1_lwg_n-from-phone-stock.img` differs; the
   size+md5 identity establishes it is the same artifact.)
2. **The installed DB** (the #13 pairing): the device's
   `/system/etc/mddb/BPLGUInfoCustomAppSrcP_MT6795_S00_1_1506V24P59_2508_1112_HTW_1_lwg_n`
   = **7,973,673 B, md5 `5353d505bee56ff8…`, sha256 `5e0491f0…`** = the
   known-good stock DB — **already in place, preserved, no action needed.** ✓
3. **The r15 rollback image**: `modem_1_lwg_n-EVX01-sweep-r15-simstack4832.img`
   sha256 = **`ee3a6fc084ba430fb25d974342f1821ff42855ff33c8810b4835cc0e3b5cf170`** —
   exact match. ✓

Current device state: r15 live (the verified restore), boot `md1:4/3/3`, SIM
NOT_READY — the known stable reference.

## The recovery route (ready, pending the explicit go)

The known-good procedure from flash #13: push the verified stock image →
file-level flash to `/system/etc/firmware/modem_1_lwg_n.img` → full-file
readback verification → reboot → verify the modem boot, **SIM READY**, network
registration, one user-relevant service check, and observation through the
previous failure window. The DB stays untouched (already the stock pairing).
Rollback = the verified r15 image (sha256 above).

## The r15 decision (Day-1 parallel, already established)

- The isolated bench / synthetic USIM / SIM analyzer = ALL UNCONFIRMED ⇒
  **the r15 root-cause work (W1) remains BLOCKED**; the evidence preserved
  (W2 closed per `7dfb39e`; the W1 standby plan per `e3b1dc5`).
- The failed fresh-link builds (v3/v3b/v4, the ephy-assert family) and the
  rejected binary candidate are EXCLUDED from the deadline plan.
- The separate r15-repair success condition is RECORDED: r15 reaching SIM READY
  would require a root-cause fix on the img-byte lineage — currently blocked
  (no legal instrumentation path, no bench equipment).

## Status: ready for the recovery flash — awaiting the explicit "go"

Per the mission's own rule ("Device changes require separate authorization"),
the stock recovery flash is staged but NOT executed. The success condition for
the deadline = working SIM service on the verified stock pairing (#13's
configuration: stock modem + the already-present stock DB + the same handset
and SIM).
