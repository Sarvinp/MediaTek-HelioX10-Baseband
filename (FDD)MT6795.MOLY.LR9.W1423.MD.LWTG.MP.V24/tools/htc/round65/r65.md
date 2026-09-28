# Round 65 — rild GET_IMSI Hunt: Static Xrefs Exhausted; Tooling Upgrade Needed (modem-ver-65)

## Progress this round
1. Full AT-command string map of mtk-ril.so extracted (300+ commands)
   — `reqeustUiccIO` (0x403bc, exported, 1484B) = the SIM_IO/CRSM engine
2. Live evidence the READY state unlocked the whole app flow:
   - `requestOpenIccApplication: App is 0, Session is 1` — session OPEN
   - `getIccApplicationStatus: entering` — the EPIN stage RUNS NOW
   - **Framework parsed `mcc/mnc:432/11` (MCI Iran) from the ICCID** —
     subscription record created with real carrier identity!
3. Xref hunting for AT+CIMI's caller: 5 encoding forms scanned (ADR T1,
   ADDW/SUBW, MOVW/MOVT, literals, pointer tables) — ZERO hits. The
   string is only referenced from dead/boot code or via GOT-indirect
   chains that static scans can't resolve on this stripped PIC binary.
4. /proc/pid/mem dump attempts blocked by toybox dd limitations (32-bit
   arithmetic / missing flags); mtkrild respawns too fast to script.

## Conclusion
The remaining rild GET_IMSI surgery needs proper tooling:
- **gdbserver attach** to mtkrild: break on at_send_command, capture the
  GET_IMSI caller directly — or
- **Ghidra/IDA** on mtk-ril.so for decompiler-grade xrefs

## Phone state (unchanged, golden)
MD r61l + rild v4: **READY stable**, session opened, EPIN stage running,
carrier identity (432/11) known to framework, attach machinery engaged,
SIM_IO working. IMSI = the last missing byte-stream.

## Next session plan (ver-66)
1. Install gdbserver (static arm binary) on device OR Ghidra on PC
2. Break on the AT+CIMI send; get the handler address
3. Redirect handler: internal reqeustUiccIO(READ BINARY 6F07) →
   nibble-swap → respond
4. Then: signal path fix ('invalid <rxlevel>' — the RSSI format error
   already visible in logs, needed for bars AFTER attach)
