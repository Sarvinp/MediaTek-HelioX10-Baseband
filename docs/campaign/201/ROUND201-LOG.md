# Round 201 — Enable MD EX logging + identify the garbage-TCB sender

Outcome: MD EX logging is NOT reachable from the AP on this build (details below). Pivoted to
r201a: a queue-pointer sanity guard that kills the crash loop at the faulting instruction.

## MD EX logging investigation (all runtime-safe, nothing persisted)
- AP prints 'Dump MD EX log disabled' on every MD exception; string is in the built-in ccci
  driver (not a module, no debugfs node, no kernel sources on the build server)
- emdlogger1: starts then dies silently (same pattern as muxd); debug.mdlogger.Running=1 set
- /proc/ccci_ex_info exists but read BLOCKS forever (empty); /proc/ccci_log same
- MD side DOES build a full register dump: Data_Abort_ISR 0x517C9C -> Save_Register 0x517CBA
  -> common_exception_handler 0x37EF7C -> ccci_exception_handshake 0xFB245; debug-log buffer
  base is HANDED BY AP (ccci_excep_dbg_log_base_hs2 0xF28F6464) — AP never configures it
- 'log ptr ffffff8000800800 size 2048' = vmalloc'd kernel buffer; its phys is not derivable
  (vmallocinfo zeroes addresses on this 3.10 kernel); /dev/mem is STRICT_DEVMEM (RAM EFAULT)
- code1/code2 in kmsg ARE the MD's exception record: fatal_error_handler 0x37F1D0 stores
  DFAR/type into TCM 0xF326DB5C/DB64 which the AP driver reads+prints
- => Full registers unobtainable AP-side without kernel sources. CLOSED this track.

## r201a — kal_enque_msg queue-pointer guard (from r200b base, a7210d30)
- Cave @0x30A50 (48B): r0==0 -> ret2; [r0+0x4c] (queue ptr) read is the SAME read the
  original does at 0x37F47C (proven safe); ptr in [0x8000,0x750000) = code region =
  the corruption signature (garbage TCB yields code addresses like 0x37F459) -> clean
  error return 0x37F4BE; else -> normal flow resumes at 0x37F41E
- Hook: 0x37F412 cbnz -> b.w 0x30A50
- Audit PASS: stack balanced on all 3 exits, r0/r1/r4-r7 preserved (r2 scratch post-align,
  r3 saved to r6 pre-hook), valid TCM enqueues untouched
- md5 3bbb2b2a3bd4d3269964dcb6af92a39f, diff vs r200b = 52 bytes
- r200b edit set intact (sentinels f0f0f0f0 at 0x6D0DAC/0x6D0DC4)


## Recon so far (this round, phone-side, all runtime-safe / no persistence)
- 'Dump MD EX log disabled' printed by AP kernel driver ([ccci1/ken]) on every MD exception
- Exception metadata arrives from MD: 'MD exception timer 1! ee=23d', 'ee=23f' (timer2 path
  prints offender/ELM_status then the disabled dump line)
- emdlogger1: starts via 'start emdlogger1' then DIES silently (same pattern as muxd) — no mdlog dir
- setprop debug.mdlogger.Running 1 (runtime only)
- debugfs mounted manually; NO ccci node exposed (driver registered none)
- /proc/ccci_ex_info exists but reads empty (0-byte)
- /proc/ccci_log exists (0-byte)
- No AP kernel source on build server (/root has MOLY tree only)
- ccci built into kernel (not a module)

## Next
- Find MD-side exception dump code in MOLY tree (driver/ dir at tree root)
- Check modem ELF symbols for exception/ccci EX handlers
