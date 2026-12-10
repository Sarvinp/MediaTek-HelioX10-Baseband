# Round 162 — root cause found: mux never completes handshake
# (modem-ver-162)

## Radio-log deep dive (r161c)
gsm0710muxd: opened serial, configured, watchdog started,
"Configuring modem" — then:
    poll_modem_ready(): serial device buff: <empty>
    +EIND: 64
The mux sends its config to MD and waits for modem-ready;
MD never answers (buffer stays empty; only +EIND: 64 arrives).
RILD init never completes → AP-side SIM/registration stack
NEVER STARTS. SIM NOT_READY is an AP-side symptom of the mux
handshake failing, NOT an MD SIM problem.

+EIND: 64 = unsolicited 'service' indication. In stock, after
+EIND the mux completes. Our MD emits it then goes silent.

## Why MD doesn't answer the mux
The mux runs over the AT channel (ttyC*). MD's ATCI task
handles mux config (AT+CMUX-ish / channel setup). Our custom
build's ATCI may be dead/wedged — OR the assert resets at
T+888s keep killing it before RILD finishes its multi-second
init sequence. KEY FACT from the log: the 387 asserts loop
forever (every ~8s, count=3+ in dmesg window at 140536s+ =
hours of uptime with resets). Each assert = MD reboot = mux
channel dies mid-handshake.

## Reconciling
So the REAL blocker for SIM/registration remains the runtime
387 assert loop (T+888s, every 8s after). MD reboots every 8s;
RILD mux can't complete a handshake inside those windows.
Everything else (tables, force-USIM-not-present) is fine.

## The one remaining target: runtime 387 record
EE resolves records (file,line) from IDs. r51 knew: 'assert
args all zero = NULL-table sanity check in DSP FMC'. para0/1/2
= 0 in our 387s too. The record comes from the DSP FMC RF
on/off sequence — the SAME RFD_MIPIevent-family check.
The DSP STILL hits a NULL table at a later RF-on stage.
Remaining NULL classes in wcustomdata.c: AFC DAC (NULL),
AFC CAP (NULL), plus GPIO band-detect (function ptrs), AuxADC
LUT (HAS data? check), INITIAL_CW/SLEEP_CW (NULL).

## Next (r162 con't)
Fill INITIAL_CW + SLEEP_CW + AFC from Band1 equivalents
(same copy), rebuild r162, re-measure. If TTF grows again →
keep chasing classes; the DSP walk will eventually complete
and the asserts stop entirely. Then mux handshake completes,
SIM goes READY, CIMI test.
