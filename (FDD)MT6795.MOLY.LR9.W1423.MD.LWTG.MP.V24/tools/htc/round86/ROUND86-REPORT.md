# Round 86 — PHB Route Mapped: SAME Empty-Stub Pattern; Consistent MTK Picture (modem-ver-86)

## PHB engine decode (complete)
l4c_phb_read_usim_req(type, cb, a, b):
  - async via message 0xD1C to PHB task (construct_int_local_para +
    l4c_send_msg_to_phb @0x392094)
  - response handler = l4c_phb_read_usim_lrsp @0x6a705c —
    **ANOTHER 2-BYTE EMPTY STUB** (same as the SMU lrsp!)
- PHB task read handlers exist (phb_handler_read.c family @0x408d..)
  but mapping msg 0xD1C → handler needs the PHB task dispatch table
  (one more RE arc).
- 0xD1C referenced exactly once (0xb861a) as immediate.

## The consistent MTK pattern (now proven 3x)
Every integrator-facing read path in this build tree terminates in an
EMPTY RESPONSE STUB:
  - l4c_smu_read_sim_lrsp (SMU reads)
  - l4c_phb_read_usim_lrsp (PHB USIM reads)
  - (+ the SMU cache never filled)
This tree was shipped with those hooks unimplemented — HTC's stock
image fills them (or never uses them because their flow differs).

## Also checked
- IMS service: absent on this 2015 build (no ISIM records via IMS).

## ver-87 options (ranked, after 18 rounds of evidence)
1. **PHB task dispatch mapping** (find 0xD1C's handler entry in the
   PHB task's msg loop; then implement BOTH the request from our thunk
   AND the response capture via the stub-redirect trick that WORKED
   for r75's call-proving). The machinery exists; phonebook DOES work
   on this card (R26) — so the PHB task really reads EFs.
2. **Full mdlogger capture arc** (R51 leftover) to finally SEE the
   MD's internal traffic and pick the exact live read path.
3. Accept IMSI-via-CIMI as unattainable in-tree and hardcode from a
   one-time stock-logic capture (last resort; needs the real digits
   once).

## State
- Phone: r81 + v4, READY, stable (no flash this round — pure RE)
- Committed
