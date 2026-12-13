# EVX01 Modem Campaign — Daily Report (2026-12-14)

**Device:** HTC One M9e (himaruhl, FA5C1BJ00501) — **current state:** stable r15 build (verified), SIM NOT_READY (known state)
**Mode:** offline analysis + 3 controlled flashes; phone left on r15; no subscriber-identifier content anywhere in this report.

---

## 1. Executive summary

Today the campaign produced its **first complete crash mechanism for the RF/RX assert** and
**closed the origin question of the zeroed RX calibration record**: the zero comes from the
calibration file on disk, not from RAM corruption and not from our code. Two diagnostic
flashes (#16, #17) crash-looped before the SIM phase; both were safely reverted and the
failure is now attributed to the instrumentation changes and — more importantly — decoded
into a single assert line with a register-level witness. The SIM null-byte storm of the
r15 build was **not** the subject of today's failure analysis and remains the campaign's
main open issue; today's RF findings are a separate subsystem discovery that the next
session can either chase (a healthy reference calibration pair) or set aside.

---

## 2. What we did

1. **DIAG silence root-caused.** The r16-diag instrument produced zero DIAG lines despite
   86 SIM commands. Source audit found two uncovered return paths inside `SIM_CMD`
   (line 3301 behind `#ifdef NoT0CTRL`, line 4069 = the `is_err` error exit).
2. **Built and flashed r16-diag v3b (flash #16)** with those returns covered, an interrupt
   status record (`sim_last_int_g`), and a `lint=` field. Full-file readback verified.
3. **Discovered a new failure class:** #16 crash-looped **before the SIM phase**
   (~17-second session rotation, ~90 sessions in 20 minutes, zero SIM activity in traces).
4. **Built and flashed a clean-config control (flash #17)** — same crash loop. This
   isolates the cause to the v3b-only instrumentation changes (v3 had booted normally).
5. **Restored the phone to r15** (full-file readback verified) and left it stable.
6. **Syscomp forensics:** established via link-map + payload-diff that the SIM-stack-size
   field lives in the mtk_rel binary region (`pcpc.obj` / `ul1_hs_plus`), i.e. r15's
   4,800-byte parity cannot be produced from source/config — only as an img-byte patch.
7. **RF/NVRAM origin hunt (jointly with the second AI), entirely offline:**
   pulled the #15/#17 EE dumps, the full modem NVRAM tree (132 NVD_DATA + 321 CALIBRAT
   files + mapping files), corrected the dump memory mapping, identified the calibration
   source files byte-exactly, decoded the assert chain in the ELF and IMGs, and compared
   the code across all four builds.

---

## 3. What we found

### 3.1 The crash mechanism (golden)

- The assert is identified **to source line and expression**:
  `modem/ephy/ephy_rf/ephy_rf_error_check.c:85 — Expression: Data_Seq_Type`
  with arguments (found=0, expected=1, 0).
- The mechanism: `mipi_combine_data` switches on the record type (`subs r0,#1; cmp r0,#4;
  bhi → assert`); a record whose type is outside 1..5 (zeroed record → type 0) lands
  directly in `EPHY_ErrorCheck_Data_Seq_Type` → the assert.
- **Register-level witness in #17:** the executor selector equals 1 (matching the event
  field), the walk selected range 2..5, and the saved r5 points exactly at the type field
  of record 4. This is the direct cause of the #17 failure.

### 3.2 The zeroed record originates in the calibration file (golden)

- `EL52_001` (RX Data, LID 0x151) matches the RAM block **byte-exactly, 432/432**;
  its record 4 (bytes 192..240) is **all-zero on disk**.
- `EL31_000` (RX Event, LID 0x119) matches the RAM RX Event block byte-exactly (300/300).
- The Band-1 event entry demands **range 2..5**; the data file supplies only records
  2–3 populated. **The calibration pair is internally inconsistent as stored** — Band-1
  RX calibration is partially missing at the source.
- Both LID→file mappings are confirmed twice: byte-match to RAM, and the modem's own
  trace (`CCCI_FS CMPT_Read …CALIBRAT\EL52_001` inside the boot sweep).

### 3.3 The code is exonerated (golden)

- All seven code ranges hash differently across the four builds — but that is
  placement + literal pools. After re-aligning each build's functions (placement-
  independent signature search), **the instruction streams are identical**: the same
  logic in r15, v3, v3b, v4.
- Therefore the #16/#17 failure is a **runtime activation difference**, not a code
  regression from our instrumentation.

### 3.4 Execution-path difference quantified

| Metric | #15 (booted, SIM ran) | #17 (pre-SIM crash) |
|---|---|---|
| 4G / 3G DNL calibration lines | 191 / 119 (Band 1 covered, TX stage) | 0 / 0 |
| "AudioTask Wait EL1 RF Init" | 491 (init completed) | 228 (never completed) |
| L1usim_Reset OK | 2 | 0 |
| Invalid-database-signature fatals | 3–4 (benign; #15 booted with it) | 6–7 (same class) |
| RX Data / RX Event blocks | bit-identical to #17 (static config) | bit-identical to #15 |

### 3.5 Forensics method fixed (golden)

- The fixed dump-to-memory offset (0x13B71FC) is valid only for the 94 MB dump family;
  the 92.8 MB #17 dump is shifted **+0x130** (base 0x13B732C). Proven with four
  independent pointer-slot pairs. Two earlier conclusions of mine that rested on the
  misaligned read were formally retracted in the report.
- The #17 dump contains a duplicated region (>1 MB); duplicate copies were excluded
  from evidence.

### 3.6 Diagnosis hygiene notes

- Both my "NVRAM exonerated" claim (wrong base) and my "strong determinism" argument
  (overreached) were corrected in the report after the second AI's review — the final
  state of every claim is recorded with its evidence level.

---

## 4. Current state

- Phone: **r15 build**, verified by full readback; SIM NOT_READY (the known flood state).
- SELinux/engines hygiene to be restored at the next capture window.
- GitHub push still pending the access token (never stored, per campaign law).

---

## 5. Open questions and next steps

1. **Why did the event activate in #17 but not (visibly) in #15?** The selector chain is
   decoded (constant 1 manufactured in `mipi_dram_data_composite`, carried as arg6/arg8
   through two post-process stages). The needed datum: the runtime selector value in a
   #15-equivalent run. No existing dump contains that transient frame; obtaining it
   requires instrumenting the chain entry — a new flash, needing separate approval.
2. **Calibration-validity verdict:** requires a healthy same-variant reference pair
   (`EL31_000` + `EL52_001`, variant 1506V24P59) from a working device. Comparison and
   hashes will be recorded on receipt.
3. **The main campaign issue unchanged:** the r15 SIM null-byte storm (first 42 APDUs
   identical to stock, divergence at EF_IMSI read; TOUT never fires) — today's RF/RX
   assert is a separate subsystem discovery.

---

## 6. Evidence chain

- Report + corrections + full analysis: `EVX01-RF-NVRAM-CHECK-20261214.md`
- Today's commits on `campaign-results`:
  `7827435 → 5c7eeb0 → 341ef66 → 0873c11 → 38771cf → 37f63c0 → a5a1016`
- Artifacts: r16diag v3b source diff, per-build IMG set (r15/v3/v3b/v4), #15 and #17 EE
  dumps, the pulled NVRAM calibration tree, per-build slice disassemblies.
- Earlier session artifacts: `EVX01-TRACE-ALIGN-20261214.md`, `EVX01-CLK5FIELD-20261214.md`,
  `EVX01-CARD2-TEST-20261214.md`, `EVX01-NOSIM-TEST-20261214.md`, `EVX01-R15-RESULT-20261214-hermes.md`.
