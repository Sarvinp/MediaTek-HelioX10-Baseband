# Round 60 — Deterministic pin stub Tested; EPIN Stage Never Reached (modem-ver-60)

## Test
- r60: l4c_smu_get_pin_type_req stubbed to return 0 AND write pin_type=0
  (valid out-param, single change, flash md5-verified). Boots clean, no
  regression (NOT_READY, not ABSENT — out-param mattered, r58c lesson
  confirmed).
- RESULT: still APPSTATE_DETECTED / PINSTATE_UNKNOWN.

## Key deduction
- 'cpinResult' log line appears ZERO times across ALL builds => rild's
  getIccApplicationStatus never reaches its AT+EPIN stage. The gate is
  BEFORE EPIN — in rild itself (insert-status handling / isUsimDetect
  global @0x67ad8 / radio state machine).
- Therefore ALL our MD-side pin/EPIN work was downstream of the real gate;
  the MD answers are likely fine.

## Where the gate actually is (candidates, AP side)
1. rild's `isUsimDetect` global (dynsym OBJECT @0x67ad8 in mtk-ril.so) —
   set during initial USIM detection (makeSimRspFromUsimFcp / onUsimDetected
   @0x3ff0d); if never set, app flow never starts
2. onUsimDetected (0x3ff0d, 200B) — the DETECTED-state entry; its
   continuation (to EPIN polling) may wait on an unsol we never send
3. The insert-status value semantics (rild accepts 1=inserted; flow may
   need a second URC/flag)

## Phone: r60 on-device (stable; = r52b + pin stub, single change)
## Next (ver-61): reverse onUsimDetected (200 bytes, tractable) and the
## isUsimDetect setter — find what makes rild proceed to EPIN.
