# EVX01 TRACE-SESSION — MD trace-port enablement + muxraw/EDBGINFO decode (2026-12-12/13, Hermes)

Session goal (per HANDOFF-TO-TRACE-SESSION.md): enable the MD trace port on the live
r11 boot, capture the crash loop, decode with the pstrace DB. Both goals hit; the
full binary decode is scoped for the next session with the container law banked.

## 1. The trace-port enablement path (works, reproducible)

Why emdlogger1 "ran but captured nothing": THREE stacked gates, none of them MD-side:

1. **AP-side mode file**: `/data/mdlog/mdlog1_config` (4-byte LE u32) = the saved
   logging mode. It was 0 (idle) since Nov 25. Mode 0 = idle-resume, no file sink;
   mode 1 = USB sink (/dev/ttyGS3, streams to an absent host); **mode 2 = SD mode**
   (writes MDLog1_<ts>.muxraw under /sdcard/mtklog/mdlog1/MDLog1_<ts>/).
2. **MD resets kill the session**: each MD death closes the CCCI control port →
   `eemcs_read: got POLLERR` → "reset MDLogger" → LogWriter deinit; the buffered
   data never flushes and the muxraw.tmp is discarded. Under the crash loop a
   single session cannot survive.
3. **SELinux Enforcing**: fifo opens (`Open servFifoFd FIFO -1`) and the DB copies
   fail/pause in the emdlogger1/shell domain even as root.

The working recipe (all on-device, root):
- write `02 00 00 00` to /data/mdlog/mdlog1_config (push a 4-byte file, `cat >`)
- `setenforce 0` for the capture window (restore `setenforce 1` after)
- run **serial** emdlogger1 sessions, ~25 s apart, kill -15 + -9 between, so each
  MD boot window gets a fresh session; loop script staged at
  /data/local/tmp/mdlog_loop2.sh (12 iterations ≈ 8 min).
- NO overlap: opening /dev/ttyC1 twice = EBUSY (err 16) — kill the previous
  instance fully before starting the next.
- the data channel is /dev/ttyC1, control is /dev/ccci_md_log_ctrl; SPLM
  handshake (msg 5/6, "Set Logging Level Success! level = 3") is MD-side WORKING
  on the EVX01/r11 boot — the MD answers immediately on every fresh session.

## 2. Capture inventory (r11 + pristine stock DB live, md5)

In evx01-trial/r11-mdlog-capture/:
| file | size | md5 |
|---|---|---|
| s1-234540/MDLog1_2026_1212_234503.muxraw | 5,596,520 | a643918175b715e4c13edd2102dfc7f1 |
| s1-234540/MDLog1_2026_1212_234516.bin | 94,226,959 | 4decc2c6440dc513f88ac6abbfa43789 |
| s2-235011/MDLog1_2026_1212_235011.muxraw | 5,503,678 | 753600874ff1b6eb2a6038687ae2d29c |
| s2-235011/MDLog1_2026_1212_235022.bin | 50,332,994 | 78901976ea5064b71d9fec7d5aec6ae5 |
| s1/s2 muxraw text extractions + stock text | | 6b49d8a2…/c8367f96…/98929639… |

Parser scripts (scratch, to be repo'd next session): parse_muxraw.py (frame layer),
muxraw_text.py (ordered text extraction), bin_scan.py + map_dump*.py (EDBGINFO).

## 3. The muxraw frame law (verified: stock ref + 2 r11 captures, 0 sync losses)

    frame := ac ca | type u8 | flag u8 (= 0xff - type) | len u16 LE | payload[len]

type 0 = pad/printf channel; 3,5,7,9,11,13(,15) = data streams. Stock session:
2498 frames, payload = binary records only, ZERO text (healthy MD never flushes
the text channel). r11 session 1: 43,421 frames, 1.7 MB of TEXT — the exception
path flushes plaintext prints into type-0 frames.

## 4. What the r11 trace says (text layer)

- **[EXC][L1DMA] block ×2508** in one session (15 lines each: l1dma_read_irq_stat,
  buf_rptr/stop_ptr per buffer id, DSP log flush bounds). 2508 exception-path
  prints in ~8 min — the crash "loop" is a per-exception print storm, not 2508
  full boots (only 3 `L1usim_Reset OK` lines total across both sessions).
- The **full SIM init conversation** is in the trace: `vsim0:1.86V`, `turn on
  vsim0`, `[SIM_DRV] 1007 : 0,0,0,0,0`, `int Status:2` ×4, `[DRV] SIM HISR int:
  80/81`, APDU stream (SELECT a4/READ BINARY b0/GET RESPONSE c0/VERIFY 20),
  `+EUSIM: 1`, NVRAM reads (CALIBRAT MP09_001, NVD_DATA MT6K_004, NVD_IMEI MP0B_001),
  `+CEREG=1` AT traffic on the muxed channel.
- `[SIM_DRV]: L1usim_Reset OK voltage: 4, T: 0, app: 1, speed:3` — decoded from
  source (icc_switchControl_mtk_1.c:4781): args = usim_dcb->power/phy_proto/
  app_proto/card_speed. **voltage 4 = CLASS_C_18V** (sim_sw.h) = 1.8 V class —
  VALID and consistent with vsim0:1.86V. T=0, app=1. **SIM power class is
  ELIMINATED as the null-byte flood root.**

## 5. The .bin = EDBGINFO MD memory dumps (container law, partial)

Magic "EDBGINFO" + [u32 ver=2][u32 0xfffffff5][0x230 B metadata] header, then a
RAW LINEAR MD IMAGE: dump_offset = VA + 0x240 for the ROM region (verified with
SIM_Rxhandler/sim_nullByteIssueGptTimeout_0/kal_prompt_trace byte-pattern probes).
ROM region ends at VA 0x750718; subsequent regions each start with the signature
[u32 tag][u32 N][0xfffffff5][encoded metadata] (e.g. @file 0x750958). Markers in
the dump: STACKEND ×195, MTK_ROMINFO_v09, HDR2BEGNEEBD ×2.
Known runtime VAs for the next decode step (evx01.sym):
**usim_cb @ 0xf295e240 (0x800)**, SimCard_cb @ 0xf2963f80, sim_error_tag @
0xf29645a4, simResource @ 0xf295e1ac, dhl_state @ 0xf2968bc0.

## 6. State + next session

- Phone: r11 + stock DB unchanged, SELinux back to Enforcing, no log engines
  left running, SD card keeps the two session dirs (~350 MB total).
- Next: (1) finish the EDBGINFO region table → read usim_cb/SimCard_cb per crash
  → the null-byte counters + RX FIFO bytes at the fault moment; (2) pstrace
  binary record decode (tst layer, formats in codegen_single_Modem.ptr — 125
  TRACE format defines + sim_trc_gen.h enum); (3) then the fix decision:
  clock/baud repair vs card-swap bisect.
- Push of this report + the capture artifacts is PENDING the GitHub token
  (private repo; the inline token was not stored per campaign law).
