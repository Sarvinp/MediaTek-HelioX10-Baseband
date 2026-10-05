# Round 113 — M3 FIRED: lrsp impl IS Called (decisive observability win) (modem-ver-113)

## Markers read
- TWO asserts fired, filename = custom_imsi_thunk.c, **line = 4401**
  = decimal 0x1131 → **M3: htc_read_sim_lrsp_impl IS CALLED.**
  (No 0x1132 = M4 marker visible in this dump — check full dmesg
  for a second line value; both asserts shown carry line 4401 =
  M3. M4 (0x1142 = 4418) not seen yet — may appear later or the
  data pointer was null on first calls.)

## What this proves
- The response to our index-14 read **DOES come back** through
  l4c_smu_read_sim_lrsp → our r75 redirect → htc_read_sim_lrsp_impl.
- The entire pipeline is ALIVE: request out (try_fill), response in
  (lrsp impl called). The capture chain works!
- Next question: does M4 fire (data non-null, len>=9) and does the
  scan match? The pipeline resets MD on each one-shot assert, so
  M4 may need its own boot (asserts are one-shot per boot, but M3
  firing RESETS the MD before M4's read can complete — the assert
  KILLS the MD mid-read! That's why M4 hasn't fired: M3's assert
  destroys the context immediately).
- FIX for ver-114: make M3 and M4 fire in the SAME assert call —
  combine into one assert at the END of the impl (after the scan
  attempted), with the line number encoding the outcome:
  0x1131 = called+no-data, 0x1142 = called+data-but-no-match,
  0x1143 = called+MATCHED (my_imsi filled!).

## State
- Phone: r113 (asserts active, MD resets on each fire — NOT_READY
  between; expected). Rollback decision after M4-outcome build.
