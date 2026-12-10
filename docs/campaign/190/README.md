# r190: Stable Modem — Zero Crashes

Built from r189 + nop of `send_hplmn_info_update` and `send_em_plmn_info`
(the handler's final notification BLs that crashed due to uninitialized targets).

## Identity
- **MD5:** `446572bf0c58e99cab6f7c77f8f9e78b`
- **SHA-256:** `9adcfa1c9f47b5c36d75bdec12fbc05999011cc6ba795508dfae770f3a83d366`
- **Size:** 9,018,464 bytes
- **On phone:** Confirmed (phone-side MD5 matches)

## Full analysis
See `../modem-ver-191/EVIDENCE-REPORT.md` for:
- Binary diff from r189 (8 bytes: two BL→NOP)
- Trampoline disassembly and the BX LR infinite-loop bug
- Runtime evidence (+EIND:64 sent, +EIND:128 absent, RILD stuck)
- Competing hypotheses and staged test plan

## Known issue
The trampoline at 0x1EA224 has a BX LR infinite-loop bug (does not preserve
the dispatcher's return address). This may be causing the NWSEL task to hang.
Fix planned for r191.
