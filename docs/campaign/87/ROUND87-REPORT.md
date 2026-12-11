# Round 87 — PHB Dispatch MAPPED End-to-End; the Genuine Read Engine Located (modem-ver-87)

## Complete chain decoded this round
```
l4c_phb_read_usim_req(type, cb, a, b)
  → msg 0xD1C (fields: [4]=type, [5]=a, [6..7]=b)
  → phb_main @0x40326c dispatch (cmp 0xD1C @0x40342c)
  → phb_read_usim_handler @0x409580 (348B, GLOBAL)
      - branches on type == 4 / == 6 (EF set selection)
      - phb_alloc_control_block / phb_data_desc_get_record_num
      → phb_issue_IO_read @0x4104d4   ← THE GENUINE CARD READ ENGINE
        (the one phonebook uses daily — PROVEN working on this card)
  → async → phb_read_confirm @0x408d04 → … → l4c_phb_read_usim_lrsp
    (empty stub — our capture point, r75 redirect trick)
```

## ver-87 build plan (next session — all pieces known)
1. Decode phb_read_usim_handler's type→EF mapping (types 4/6 branch,
   record-num via phb_data_desc) to shape a request whose read lands
   on EF_IMSI (or discover phb_issue_IO_read's explicit file args one
   level deeper and bypass the PHB EF table entirely)
2. try_fill issues the request; lrsp-stub redirect captures the
   response data into my_imsi (pattern scan as before)
3. CIMI thunk answers digits; live-transition recipe (R84) forces the
   framework to ask

## Notes
- 0xb861a from R86 was a false 0xD1C hit (0x2700; my T2 imm decode
  bug) — corrected via disassembly text search in phb_main.
- phb_read_usim_handler is GLOBAL → also directly callable, skipping
  the msg layer (needs its 4 args decoded: likely (msg, len, src, ...)).

## State
- Phone: r81 + v4, READY, stable (no flash — pure RE round)
- Committed
