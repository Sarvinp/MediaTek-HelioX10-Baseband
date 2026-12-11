# Round 189-190: THE STABLE CUSTOM MODEM (zero crashes!)

## 🏆 Achievement
**r190 = the first custom modem build in project history that runs INDEFINITELY
with ZERO crashes.** Phone stays up (no watchdog reboot), modem alive 6+ minutes
(confirmed, likely indefinite).

## Build lineage
- r189: Fixed the ONE-BYTE LDR offset bug (r188's trampoline read literal from
  wrong address → garbage pointer → handler crash)
- r190: r189 + nop'd the handler's final notification BLs (send_hplmn_info_update,
  send_em_plmn_info) which crashed due to uninitialized notification targets

## r190 patches (base: r180f + r186 stubs)
```
P1  0x491690  IMSI validator → always return true (01 20 70 47)
P2  0x488D7C  dispatcher: LDR R0,[R4,#8] (60 68)
P3  0x488D7E  BL → trampoline @0x1EA224
P4  0x1EA220  EPHY_TX_PRACH_Config → nop (00 20 70 47)
P5  0x1E9CE4  per-band NVRAM read → bx lr (70 47)
P6  0x1E9DDC  EPHY_RF_READ_NVRAM_DATA_ALL → nop (00 20 70 47)
P7  0x49467A  send_hplmn_info_update BL → NOP NOP (00 bf 00 bf)
P8  0x49467E  send_em_plmn_info BL → NOP NOP (00 bf 00 bf)
TRP 0x1EA224  ldr r0,[pc,#4]; bl sim_ready; bx lr; .word 0x1EA240
DAT 0x1EA240  256B fake SIM data (zeroed, IMSI 43211... at +4)
```

## Current state on phone
- Modem: STABLE, zero crash lines, responds to muxd AT init
- SIM: NOT_READY (framework)
- Signal: 99/uninitialized
- Phone: NO watchdog reboot (first time on custom!)

## THE FINAL BLOCKER: +EIND: 128

Radio log evidence:
```
+EIND: 64                                    ← modem sends phase 1 ✓
Wait +EIND: 128 timeout! Continue...         ← phase 2 NEVER ARRIVES ✗
RadioManager: RILD initialize not completed  ← rild loops forever ✗
```

The chain: EIND 128 = "AT layer ready" (bit 7 of RMMI_EIND bitmap).
SIM task dead → SMS/PHB subsystems never ready → AT_READY bit never set →
EIND 128 never sent → muxd times out → RILD never initializes →
no AT exchanges → no signal queries → no bars.

## Next session plan (r191)
Find the RMMI URC output function (the one that queues "+EIND: 128" into
the TX ring buffer at rmmi_common_ptr_g+51200+220, then calls
rmmi_uart_send_data). Candidates to investigate:
- Functions in 0x3A5000-0x3B0000 range that write to rmmi_common_ptr_g+offset
- The URC output is likely called from the boot-complete notification chain
- Alternative: find where the EIND bitmap at rmmi_ptr_g+120 is checked and
  force the AT_READY condition

## Key addresses discovered tonight
```
nwsel_select_context     0x488A90  (computes static addrs, never NULL)
nwsel_common_context     0xF32D6EDC (4480B, 2 contexts × 2240)
nwsel_global_ptrs        0xF32D811C (16B: 4 pointers)
rmmi_ptr_g               (points to rmmi context, +120 = EIND bitmap)
rmmi_uart_send_data      0x3A55A4  (ring buffer flush, owner-based)
rmmi_init                0x3A5400  (AT layer init)
rmmi_eind_hdlr           0x3EEA60  (AT+EIND command handler)
+EIND: 128 string VA     0x71FB96 (rodata, referenced via MOVW/MOBT)
```
