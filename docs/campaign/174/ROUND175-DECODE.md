# ROUND 175 — :387 DECODED — one root cause behind :85 AND :387

## Status
- Decode complete, r175 build in progress (server, FORCE_GEN clean).
- Phone baseline: STOCK modem, registered IR-MCI LTE, stable (recovery held).

## The :387 assert — decoded from ELF (r174.elf) + r173f full disasm
- Emitter: `MML1_MIPI_Gen_Data` @ `0x4775d4`, assert sites `0x477680` (:387)
  and `0x477670` (:384). Filename literal `0x72f490` =
  "modem/mml1/mml1_rf/mml1_rf_mipi.c" (full-path variant; the bare
  "mml1_rf_mipi.c" @ `0x72f4a3` is a different copy).
- Semantics (Thumb2 decode of the full function):
  - `Gen_Data(out_word, type, nbytes)` packs a MIPI sub-frame with parity
    (`mml1_add_parity_bit` @ `0x4775b4`).
  - type 1 → 16-bit reg write (13 bits); type 2 → dual (22); type 3 →
    requires nbytes==8 else assert **:369**.
  - type >= 4: `ext = type - 4`; `ext > 1` → assert **:387**; `nbytes != 8`
    → assert **:384**; valid ext = 27 bits out.
  - i.e. **:387 = command type outside {1,2,3,4,5}** — in practice a
    type-0 (NULL/zeroed) row reaching the packer.
- Callers (3, all mml1 scheduler post-process):
  - `mipi_sch_trx_subband_evt_data_configure_process` @ `0x1ebd48`
  - `mipi_tpc_pa_con_post_process` @ `0x1ec08e`
  - `mipi_imm_bsi_table_post_process` @ `0x1ec278`
- In the TRX subband path the row's own halfword `[r5+0]` is passed as
  `type` straight from the runtime composite → `Gen_Data(buf, type, 8)`,
  then `(type-3) > 1` is stored as the "extended" flag.

## Root cause (single chain explains :85 AND :387)
1. Stock `LTE_Band{38,40,41}_MIPI_BYPASS_TX_DATA{,_Set1,_Set2}` tables all
   end with an `LTE_MIPI_NULL` terminator row (verified in
   `lte_custom_mipi_stock_tables.h`; `LTE_MIPI_NULL == 0x0000`).
2. Our ported BYPASS tables lost the terminators (fbn.txt, Oct 20 09:20:
   "Total fixed: 9").
3. The el1 composite builder counts rows until NULL → without terminator
   it overruns into zeros/garbage → NULL / out-of-bounds DATA rows enter
   the runtime schedule.
4. Those rows hit the checkers in order:
   - ephy combine → **:85** (Oct 19 finding: "NULL/out-of-bounds DATA row
     fed to the combine", paras (0,2,0))
   - r174b NOP'd :85 → garbage reached mml1 → **:387** (type-0 row),
     paras (0,0,0).
5. The NULL fix NEVER reached a flashed image: r174 BIN was built 08:10,
   fbn edited source 09:20, r174/r174b were packed from the stale BIN.

## r175 content (rebuild from current server source)
- 13/13 BYPASS_TX_DATA tables with exactly 1 NULL (audited today).
- 4 RX EVENT tables stock-correct (B3/B5/B8/B17, verified B3+B5 today).
- IS_MIPI_BYPASS_FEATURE_ENABLE restored to 1 (was found reverted to 0).
- NO diagnostic NOPs (r174b's :85 NOP was image-only; fresh build is clean).
- Remaining known deltas NOT in this build (deliberate): TX event timing
  (B1/B38/B39/B8), B41 TX 2-entry special, B5 TX 6-row pattern — port only
  if registration quality demands it after this test.

## Expected result
:85 stays GREEN (nothing feeds it garbage anymore) and :387 should NOT
fire (no type-0 rows in composite). If a NEW site appears, it is the next
real layer, not this chain.
