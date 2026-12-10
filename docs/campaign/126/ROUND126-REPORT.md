# Round 126 — PARADIGM SHIFT: IMSI Problem Is Downstream of Registration (modem-ver-126)

## The realization (structural, from evidence)
- The USIM driver has 6F07 registered natively (entry 15) and the
  driver's OWN reads trigger when the registration/attach state
  machine needs the IMSI (EMM attach → USIM auth/IMSI).
- Our custom build NEVER reaches the attach stage — RF/registration
  fails first (no bars, no signal, unknown network — the ORIGINAL
  problem). Therefore the driver NEVER attempts the 6F07 read.
- All 20 rounds of "read IMSI first" fought the architecture: IMSI
  is not an input to registration on the MD — it's read DURING it.
- The r90-125 IMSI-in-custom-code chase could only succeed after
  registration works — at which point it's unnecessary.

## The correct target (back to basics)
Registration itself: the modem reaches X? state? Check what the MD
reports about network search/attach: AT+CREG/AT+ERAT/PLMN scan
results. If PLMN scan finds networks, the next blocker is the
attach sequence (auth = IMSI needed → the driver reads 6F07 →
CIMI answers via our r81 machinery → registration completes →
bars). The chain SELF-COMPLETES once RF-side registration begins.

## Immediate diagnostic (next session, no build needed)
1. AT+CFUN=1 full RF on; check AT+CREG? / AT+COPS=? responses via
   a working AT channel (ttyC0 mux or via rild logs)
2. Check MD log for PLMN scan results (found networks?)
3. The r68d-era EPHY/RF fixes got us READY + SIM READY; the next
   blocker is whatever CREG/COPS report.

## State
- Phone: r97 READY (rollback complete, stable)
