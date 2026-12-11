# Round 204 - EIND trigger chain decompiled + link-by-link test

## Phone: r202b (ab0a742c) - stable, rollback anchor

## Build chain
| build | base | md5 | change | result |
|---|---|---|---|---|
| r202b | r198 | ab0a742c | stable 4-range whitelist | 40+ min zero-fatals |
| r202m | r202d | a6867238 | + 0x775 skip + DHL print | 8 min zero-fatals |
| r203f | r203e | aeadc290 | + 0x4C62 trap @0x3E7BC0 | code 0x4C62 FIRED - handler entry reached |
| r203g | r203e | 33ca4fd5 | + 0x4C61 trap @0x3E7C2C | code 0x4C61 FIRED - splice site reached |
| r203h | r203e | 2c6ee7e0 | tcm_ready-only BL restored from r198_base (WRONG: not splice) | no EIND (expected: at_ready never called, port never switched) |
| r204a | r203h | 98c52cb1 | full splice + CMUX range + count fix (MULTI-VARIABLE) | crash @183s - CONFOUNDED |
| **r204b** | r203h | TBD | **full splice BL ONLY (02f6d8f8)** | **current** |

## Corrections to Phase 3.3
- r203h byte error: had bl 0x3A28F8 (tcm_ready only), NOT bl 0x1E9DE0 (full splice).
  EIND-negative result VOID as an infrastructure test.
- Chicken-and-egg: HYPOTHESIS pending CMUX test (Phase 2, r204d).
- r204a was multi-variable (splice + CMUX + count) - crash confounded.
- r203b traps on r202b base were structurally deaf (L4 dropped at door).
- r203c traps on r202m base: BOTH SILENT with L4 alive and dispatching.
  Sender-dead-upstream now supported by experiment on correct base.

## Decompiled EIND trigger chain (IDA, user-verified)
NVRAM task (ALIVE, whitelisted)
  -> nvram_startup_cnf_hdlr (0x38D358)
  -> l4c_send_msg_to_uem(2897,...)
msg 0x605 (UEM startup cnf)
  -> l4cuem_startup_cnf_hdlr (0x38BE18, l4c_cnf_ft[31])
  -> l4c_act_tcm_req (0x398A90): if TCM not activated
     l4c_send_msg_to_tcm(2313 = 0x909 = l4ctcm_start_req)
TCM task: tcm_at_handler_main (0x3F4BCC) dispatches 2313
  -> tcm_l4ctcm_start_req_hdlr (0x3F4144) [= fn_A!]
     fast path [a1+8]==0: tcm_send_rat_tcm_l4ctcm_set_cnf(1634, 1, 255)
     [1634 decimal = 0x662]
0x662 -> l4c_cnf_ft[124] -> l4ctcm_start_cnf_hdlr (0x3E7BC0)
  -> splice (0x1E9DE0) -> tcm_ready + at_ready -> EIND:64/128

## Open questions
(a) r202m vs r202n print-timing delta (soak r202m 15+ min to resolve)
(b) Who sends dest 0x775 (invalid, >= 0x400)
(c) Does the natural NVRAM->UEM->TCM->L4C chain fire on our build?
    r204b tests this: if the splice fires (via natural chain), EIND appears.
