# MOLY HTC M9e Campaign — Round Reports Index (R1–R169+)

All 275 round reports (R1..R169-era + phase-era) live here, one folder per round
(docs/campaign/<round>/REPORT.md). Big .img/.elf artifacts stay OUT of git
(md5s pinned inside each report).

## The two boot preconditions (everything after R2 depends on both)

1. SIGNATURE — never solved, BYPASSED. The 148B tail is body-bound
   (hash over content); the verifying key lives in the boot chain, not
   extractable. R2 proved the check RUNS and FAILS honestly
   ([AUTHEN] verify signature failed -> [SEC_CCCI] file verify failed)
   then the htcfix5 kernel patch (12B @ kernel offset 0x68b544,
   sec_modem_auth_enabled -> always 0; boot-htcfix5.img md5 09969c5b,
   later inside Magisk boot 04d23523) makes the loader CONTINUE ANYWAY
   (sign check ret value 0x40,0xd4 -> sign check success). Every custom
   boot since REQUIRES a bypass-kernel boot partition. Report: ../9/ROUND2-REPORT.md sec 1.2.
2. ENVELOPE — donor hdr64 verbatim (64B SSSS+GFH) + build payload +
   236B donor tail (EEEE), never recomputed (r249->r251->r253 chain law).
   Header "garbage size" logs are NON-FATAL noise (also in stock;
   check_md_header sets ret=0 and continues). ROUND2 sec 1.3 / ROUND3 sec 1.

## Wall ladder in one table (what blocked, which round solved, how)

| Wall | First seen | Solved | How | Report |
|------|-----------|--------|-----|--------|
| Signature verify fails on custom img | R1 | R2 | htcfix5 kernel bypass (12B patch) | 9/ROUND2 sec1.2 |
| Round-1 legacy img mangle (hdr stripped, tail zeroed) | R1 | R2 | framing law: SSSS hdr + EEEE tail, verified | 9/ROUND2 sec1.3 |
| GFH parse "header size garbage" scare | R2 | R2/R3 | proven non-fatal (kernel source read) | 10/ROUND3 sec1 |
| DSP assert RFD_MIPIevent.c:134 @FMC (0,0,0) | R3 | R8 | HTC MIPI EVENT tables source-ported to lte_custom_mipi.c (commits 6c3c768, 006b1f8) | 13/ROUND8 |
| EPHY :171 Subband freq table check | R3 | (understood) | closed-lib libephy.a check; tables must match compiled-in band edges | 10/ROUND3 |
| r98 ARM-state veneer crash | R98 | R100 | root cause: pointer-veneer call, Thumb B.W overwrite = undefined instr | 100 |
| AT+CIMI GENERIC_FAILURE (IMSI empty 3 tiers) | R72.. | R96 verdict | SMU read path DEAD (three strikes); file_idx is DYNAMIC (R94), sweep 0..39 (R95) all empty | 92,93,94,95,96 |
| CCCI init / entry-point wall | R2 | R2 | MD entry was NEVER wrong for pristine img (signature_check_v2 -> +64); "MD never executes" conclusion falsified | 9/ROUND2 |
| ephy:135 (0,1,3) assert ladder | R160s | r161 b-series | per-gate nop peeling: mml1:387 -> ephy:135 -> wrevent:529; root data = unterminated MIPI tables | 161 |
| ephy:105 SubFreq_Zero violations | R169 | R169 | 17 violating rows in 9 LTE DATA tables; stock LTE tables transplanted (r169i) = 0 violations; ALSO stale libcustom.a objects found (must delete + full remake; SIM_HOT_SWAP=SIM_SLOT_1 required) | 169 |
| wrevent:529 DSP walk fail | R161 | R167-context | DSP needs real per-unit cal; poisoned cal root cause below | 161,165 |
| NO BARS / no registration (AT-level proven) | R166 | R167 | CALIBRAT was POISONED (39 all-zero + 24 header-only records), not missing; every restore re-planted zeros; SP Flash stock flash rebuilds NVRAM -> MD regenerates 284 records -> REGISTERED, BARS, SIM READY | 165,166,167 |

## R167 procedure (reproduced, verified - THE BARS RESULT)
1. Flash/copy stock modem (60ec997c)
2. FULLY wipe /data/nvram/md/NVRAM/CALIBRAT (backup first)
3. Reboot -> MD regenerates 284 records from compiled-in defaults
4. Result: REGISTERED IR-MCI (43211), in-service, Voice Regist 1,
   SignalStrength 17, ZERO asserts, SIM READY, data works.

## AT-command chain used through the campaign
- atcid + /dev/socket/adb_atci_socket (static ARM client built on server);
  gate "Not access to modem in User Mode" unlocked with AT+ATCI=1;
  persist.service.pct.mode=1 (AT&T PCT lock) -> 0  [R166]
- AT+CFUN=1/4 radio on/off decisive experiments [R166]
- AT+CIMI / GET_IMSI query timing: fires at T+8min of boot (kill rild
  recipe) [R84, R92]
- CGMR fix era (ver-7) and the stable/htc-moly-cgmr-atcmd branch.

## IMSI campaign verdict (R72->R96)
Query machinery PROVEN (R92: full RILJ chain visible). Answer always
GENERIC_FAILURE: my_imsi capture never matched, EMM empty, SMU empty.
R93: suspected wrong file_idx=23 constant. R94: file_idx is DYNAMIC
(flows from SIM task in cnf msg+8; never an immediate). R95: sweep
build probed indices 0..39 (~24min coverage), R96: full sweep -> still
GENERIC_FAILURE => SMU read path DEAD (three strikes). Reports: 93,94,95,96.

## Tooling milestone (R66)
gdbserver 7.6 on device + PC arm-none-eabi-gdb via adb forward tcp:5039;
attach + symbol breakpoints on mtk-ril.so WORK (base from /proc/pid/maps).

## Artifacts policy
Reports + scripts only. imgs/elfs/binaries NOT committed (md5 pins are
in each report). Server tree state per round is documented in its report.
