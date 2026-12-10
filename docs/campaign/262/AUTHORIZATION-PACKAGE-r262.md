# AUTHORIZATION-PACKAGE-r262 — the r262 flash decision (FLASHING DISARMED)
Folder: modem-ver-262/ | 2026-11-14 | opencode
STATUS: **FLASHING DISARMED. Nothing below executes without explicit user authorization.
This package exists ONLY so the user can decide.** r260+r261 remain DRAFT-HOLD.

## 1. What r262 is
The evidence-pointed single-variable source round (AUTHORIZATION-PACKAGE-E E-3 OPTION 2):
every EVENT-family compiled default table padded to its descriptor class size with zero
rows, eliminating the phantom-row :135 feed. OPTION 3 evidence first: the exact (0,1,3)
signature was REPRODUCED OFFLINE (LTE_Band1_MIPI_RX_EVENT walk window row4 =
LTE_Band3_MIPI_TX_DATA head bytes, elm=3/evt=15) and the TPC-runtime hypothesis of E1.4
was REFUTED (TPC defaults are zero rows by construction). Full trail:
phase-363-tpc-constructor-trace/O3-CONSTRUCTORS.md + modem-ver-262/REPORT.md.

## 2. Pinned artifacts (md5)
| Item | md5 | size |
|---|---|---|
| r262.img (FLASH candidate) | f40c7d395bc63f122710452ef62ab1df | 9011864 |
| r262.elf (RE only) | f214ccf045b64d1c9288ef1cc3e7487d | 14814272 |
| r262.payload (RE only) | 8082443b1110d1eddb14f112f25b810e | 9011564 |
| PAIR DB = RESIDENT stock | 5353d505bee56ff8e70e47a8fd96d09f | 7973673 (no DB write) |
| tree poststate lte_custom_mipi.c | d19e76bcc67f46156f6e9e0380847fa7 | — |
| tree rollback .orig-362 | bc591ee4d42421ca1ac870091a142abc | — |
| ROLLBACK anchors | r206b img cbddd922 + DB 5353d505 | unchanged law |

## 3. Validation evidence (all rc=0, first-party logs in modem-ver-262/logs/)
- offline_check_phase363.py on r253.elf: 13 PASS/0 FAIL (evidence gates + (0,1,3) signature).
- offline_check_phase363.py on r262.elf: 13 PASS/0 FAIL; **all 45 EVENT walk windows clean**.
- r262_inventory_chain.py: 19 PASS/0 FAIL — 41444 FUNC name-set+sizes IDENTICAL; 17
  :135-chain functions identity-mod-imm/moved-ptr-words; sub_helper range byte-law.
- Packaging: donor-envelope verify PASS. Payload census: shifted-address classes + 10464B
  growth (only relocation/section-header bytes nonzero in the growth region).
- Tree: minimal single-file edit; .orig-362 backup; in-script verify 120/120 tables at target.

## 4. Mechanistic prediction for the r262 device test
- :135 (0,1,3) class: **EXPECTED TO DIE** (the walked content can no longer contain a
  violating row; both the swap-to-default and valid-serve branches terminate the walk).
- Boot/registration/SIM path: untouched by design (EVENT tables only; function inventory
  identical; consumers unchanged). md_s=4 expected as before.
- Store: no EL-record writes required; r211i swap continues to fire on invalid served
  records but its output is now law-clean.
- If :135 persists byte-identical => the walk consumed content outside the decoded staging
  web => STOP per S-rules, bank the falsification, revert anchors (the residual class would
  be the DRDI-compressed branch content — identifiable offline first, no blind iteration).

## 5. Device-action enumeration (WOULD-BE sequence; NOT executed)
1. S0 prestate gate (READ-ONLY): on-device img md5 == 89b2bfeb (r253) AND DB == 5353d505;
   mismatch = STOP, no write.
2. push r262.img to /data/local/tmp; on-device md5 == f40c7d39 EXACT before any write.
3. Hermes-only proven su-chain: rm partition file; dd bs=1048576; chmod 644; sync; md5
   readback EXACT x2. DB NOT written (resident == pair).
4. COLD reboot with capture armed BEFORE reboot (boot_capture.ps1 law).
5. Verdict per capture-GATE law: S1 :135 class census (EXPECT ZERO), S2 assert-family
   census per phase-320 law (each line class counted separately), S3 boot health
   (md_s=4, zero 3661119, zero new assert families), S4 EL-store md5s unchanged, onset law
   t>=600s.
6. FAIL-BOOT / new assert family / 3661119 return => IMMEDIATE anchors restore
   (r206b cbddd922 + DB 5353d505, proven path) + COLD reboot.

## 6. Decision set (user only)
- OPTION A: authorize the r262 device test as enumerated (single-variable, evidence-complete,
  fully gated). RECOMMENDED by the evidence chain.
- OPTION B: hold r262 as DRAFT (banked candidate); continue offline (e.g. DRDI-compressed
  branch decode, Package-B integration design).
- OPTION C: anything else (specify).
