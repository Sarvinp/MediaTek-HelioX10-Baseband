# Round 76 — LINE-ENCODED DIAGNOSTIC: lrsp called with msg == NULL (modem-ver-76)

## Result
r76 (assert-at-line-49 = "msg==NULL" / line-63 = "no pattern"):
MD assert fired with `filename = custom_imsi_thunk.c, line = 49`
=> **l4c_smu_read_sim_lrsp IS dispatched (redirect works, routing
works) but receives msg == NULL.**

## Interpretation (final state of the MD-side IMSI chain)
The dispatcher invokes this lrsp slot with a different calling
convention than assumed (likely no args / args in a context we haven't
mapped — the stub was never implemented by MTK, so the slot's true
contract is undocumented). The read RESULT likely lives in an SMU
context structure reachable another way.

## Session arc summary (ver-69 → 76, the IMSI campaign)
- GET_IMSI chain: framework → rild CIMI → MD handler — WORKING
- SMU cache empty: root-caused to MTK's empty lrsp stub
- Redirect: works, called — but NULL arg contract
- Card/transport/EF reads: all proven working
- Phone left on: **r76 is an ASSERT build (MD resets each time lrsp
  fires with NULL — expected every few min). FLASH r75b (stable) for
  daily use!** (r75b img on PC+server)

## Next session options (pick one)
A. Map the true lrsp contract: disasm the DISPATCHER call site (find
   the table entry that references 0x6a6f86 — xref the address in
   ROM) to see what it passes; adjust impl signature accordingly.
B. Abandon MD internals: rild v5 — AP-side 6F07 read via rild's own
   CRSM channel + cached GET_IMSI answer (fully under our control,
   no MD guessing).
C. Try the OTHER response slot: l4c_sim_read_imsi_cnf_hdlr
   (@0x394f44) whose message format we already decoded ([r0+4] flag,
   [r0+6..9] data) — route the request through whatever flow feeds it.

## Artifacts
- D:/htc-modem/modem-ver-76/: img + source
- All committed through this round on the server
- Phone: r76 (DIAGNOSTIC — reflash r75b for stability!)
