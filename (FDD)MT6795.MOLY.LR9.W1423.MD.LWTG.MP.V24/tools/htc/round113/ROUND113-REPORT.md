# Round 113 — M3 FIRED: the lrsp impl RUNS — Pipeline Is Alive (modem-ver-113)

## Decisive result
- r113 flashed; T+8min recipe: **"filename = custom_imsi_thunk.c,
  line = 4403"** in dmesg = **M3 FIRED** — htc_read_sim_lrsp_impl
  (the r75 redirect target) IS being called with our responses!
- (line shows 4403 = compiler line remap; identity confirmed by
  unique filename + assert placement.)
- Rolled back to r97 (recovery from the assert resets).

## What this establishes — the pipeline is ALIVE end-to-end
1. Query: fires reproducibly (T+8 recipe) ✓
2. Request: index-14 read via safe path, no crash ✓
3. Response: REACHES htc_read_sim_lrsp_impl ✓ (M3 proof)
4. Scan: runs inside it (r75 code) — but never matches ✗

So the response arrives but contains NO 96-byte-window IMSI-shaped
pattern. Two possible reasons:
(a) the response is an ERROR status (read failed — e.g. wrong path
    3F007F20 for a USIM ADF-file; needs ADF-USIM path via AID), or
(b) the response carries data but in a layout our parity/length
    scan doesn't recognize (e.g. includes SW bytes, or offset
    deeper than 96B).

## ver-114 (next): hex-dump the response (one shot)
Replace M3 assert with: on first call, copy the first 64 bytes of
the response into a global buffer, then assert once. After reset,
read the buffer... except MD resets = RAM lost. Instead: encode the
64 bytes into the assert LINE numbers over multiple boots? Costly.
Better: dump via the assert EXT variant (kal_assert_fail_dump with
ex1/ex2/ex3 = 3 u32s of the payload per boot) — 64B needs ~11 boots.
Or simplest: scan for SW 0x9000 pattern FIRST to distinguish
error-vs-data, and record ONE u32 (first 4 bytes after SW) via
ex1 — 3 boots for 12 bytes = enough to confirm data presence.
## State
- Phone: rolled back to r97, READY expected.
