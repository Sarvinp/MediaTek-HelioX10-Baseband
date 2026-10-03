# Round 85 — Dispatch Table Hunt: False Leads Resolved; PHB Engine = Next Data Source (modem-ver-85)

## Investigated (with live R69 dumps as ground truth)
1. The "2206-entry dispatch table" @0xf712a170 = FALSE POSITIVE
   (string data; entries 10-13 landed inside ASCII 'access...NO
   ANSWER'). Dispatch is NOT a simple pointer table in captured
   segments.
2. reqeustUiccIO pointer absent from all captured segments => the
   request->handler mapping lives outside the 3 mapped segments (or
   is switch-based code).
3. '+CIMI' string: still zero references in ANY form (pointer, pool,
   ADR, ADD-pc) — the GET_IMSI response parser reference is
   runtime-composed too. Rild-side string patching: CLOSED.
4. rmmi_process_one_cmd @0x3a562c found (processes one AT line from a
   channel) — could inject 'AT+CRSM=176,28423,0,0,9' from the thunk,
   BUT the +CRSM response would go to the channel and break the
   pending CIMI exchange. Rejected.

## The remaining data source (ver-86)
The PHB engine: R26 proved phonebook reads work over the card
session. l4c_phb_read_usim_req @0x3e9144 (GLOBAL, 116B) and
l4c_smu_read_sim_req are siblings — if PHB reads succeed, the
underlying channel CAN read EFs; the difference is in which internal
context is alive. Next: trace what PHB read requests do
successfully and route a 6F07 read through the SAME API shape
(l4c_phb_read_usim_req with a crafted EF reference, or its
sim-layer sibling).

## Recipe bank update
- Live-transition query recipe CONFIRMED (R84) — reusable anytime
- r81 still installed and stable; v4 rild installed

## State
- Phone: r81 + v4, READY, stable (no changes this round — pure RE)
- All committed
