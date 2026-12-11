# REPORT-r211c — by-band MIPI NVRAM LID fix (r211c source rebuild)
2026-11-03 — per INBOX 2026-11-03 10:47, executed in D:/htc-modem/phase-213-byband-lids/.
Analysis detail: phase-213-byband-lids/LID-MAP-AND-FIX.md. Phone stays on r206b
cbddd922 — NO flashing by opencode (Hermes-only, per standing rules).

## Deliverables (both files must be flashed together per FOUNDATION §3)

| file | md5 | size |
|---|---|---|
| modem-ver-211/r211c.img | `9eedc7c31bf3c897618f05960dc67617` | 9,003,044 B (64 hdr + 9,002,744 payload + 236 trailer) |
| modem-ver-211/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24.r211c | `b65fb743b92fcd36a94dd4b9319c1d5a` | 7,930,556 B |

Container: hdr64 (SSSS, family ba376865) + trailer236 byte-identical to the
boot-proven stock container (verified vs modem_1_lwg_n.img). Embedded payload =
fresh MDBIN md5 `29affabb92ca9fe2a8887fb820c7c9d7`.

## 1. Step-1 deliverable: LID → fsd file mapping (compiled r211c/r211b ELF)

Sources of every row: compiled `logical_data_item_table_ul1` parsed from the
build ELF (LID numbers, record codes, sizes, COMPILED vernos) + EPHY per-band
group structs @0xf277fb04 (6×16 B) and bypass @0xf277fbdc (4×5 bands) + the
descriptor table @0xf277fb64 read from ELF data; consumers disassembled with
arm-none-eabi-objdump. fsd names are Z:/NVRAM/CALIBRAT/<CODE>_<verno> (file =
record + 2 B checksum).

| family (nvram_editor_data_item.h name) | LIDs | codes (fsd files) | rec size | EPHY grp → working table |
|---|---|---|---|---|
| EL1_MIPI_RX_EVENT_1..14 | 0x0119–0x0126 | EL31–EL3E | 300 | grp0 → 0xf2797bf0 |
| EL1_MIPI_TX_EVENT_1..14 | 0x0127–0x0134 | EL3F–EL3S | 300 | grp1 → 0xf2798894 |
| EL1_MIPI_TPC_EVENT_1..14 | 0x0135–0x0142 | EL49–EL4M | 72 | grp2 → 0xf2793f78 |
| EL1_MIPI_PA_TPC_SECTION_DATA_1..14 | 0x0143–0x0150 | EL3T–EL46 | 1820 | grp3 → 0xf279c8b0 |
| EL1_MIPI_RX_DATA_1..14 | 0x0151–0x015E | **EL52–EL5F** | 2400 | grp4 → **0xf2793378 = LTE_MIPI_RX_DATA_TABLE (assert walker input)** |
| EL1_MIPI_TX_DATA_1..14 | 0x015F–0x016C | **EL5G–EL5T** | 2880 | grp5 → **0xf27aac78 = LTE_MIPI_TX_DATA_TABLE** |
| EL1_MIPI_BYPASS_TX_EVENT_1..5 | 0x0173–0x0177 | EL4S,EL4T,EL4U,EL6C,EL6D | 300 | bgrp0 |
| EL1_MIPI_BYPASS_TPC_EVENT_1..5 | 0x0178–0x017C | EL4V,EL4X,EL4Y,EL6E,EL6F | 72 | bgrp1 |
| EL1_MIPI_BYPASS_PA_TPC_SECTION_DATA_1..5 | 0x017D–0x0181 | EL4Z,EL50,EL51,EL6G,EL6H | 1820 | bgrp2 |
| EL1_MIPI_BYPASS_TX_DATA_1..5 | 0x016D–0x0171 | **EL5U,EL5V,EL5W,EL6I,EL6J** | 2880 | bgrp3 → BYPASS_TX_DATA_TABLE |
| EL1_MIPI_FEATURE / EL1_MIPI_BYPASS_FEATURE | 0x0106*/0x0172 | EL4R = bypass flag | 4 | flag records |
| 11-record set (EPHY custom) | 0x010D–0x0118, 0x0114, 0x0172, 0x0173 | mixed NVD/CALIBRAT | 2–364 | @0xf277fb64; 0x0114 = MIPI nvram-update flag @0xf278033a |

Walker chain (re-confirmed in this build): EPHY_RF_READ_NVRAM_DATA_ALL
@0x1e9454 → ephy_read_nvram_rf_by_band_data @0x1e935c → **nvram_external_read_data
@0x483230** → rows into LTE_MIPI_RX/TX/BYPASS_TX_DATA_TABLE →
mipi_subfreq_pre_scan @0x1EAFD8 → EPHY_ErrorCheck_SubFreq_Zero
(ephy_rf_error_check.c:105) assert. UL1D_MIPI_StoreNvramDataToMipiRxDataTable
@0x30a84 (memcpy 0x770B) consumes the same nvram-populated arrays.
*0x0106 approximate (FEATURE LID number read from the ltable region before
EL31; the FEATURE record itself is named EL4R only for the BYPASS flag).

## 2. Step-2 deliverable: why the 75-VERNO bump missed the by-band family

1. File name = CODE_<compiled fileverno>; fileverno = the VER(LID) macro → the
   NVRAM_EF_<LID>_LID_VERNO strings in nvram_editor_data_item.h (nvram_util.c:393).
2. The s3b bump covered 75 LIDs but ALL were the EVENT / PA_TPC / BYPASS
   families + the two FEATURE flags. It never touched EL1_MIPI_RX_DATA_* /
   EL1_MIPI_TX_DATA_*: those compile to "001" in the generic tree — the SAME
   version stock wrote on disk → same filename → file found → read as-is →
   **no invalidation, HTC calibration bytes stay**.
3. Every s3b-bumped LID whose stock record was written at verno 1 likewise
   aligned instead of invalidating. Only records with NO stock file at the
   asked version regenerate: MT3S_001 (not an EL1_MIPI LID; file simply absent)
   and EL4R_001 (BYPASS_FEATURE — stock never wrote it). Hence exactly those
   two "carried the bumped version" in Hermes' 10:47 evidence.
4. The fsd log itself shows the by-band family WAS read on the r211b boot —
   Hermes' "no by-band reads" was a filter artifact: all 228 accesses are
   open/fstat/seek/read/close reads of existing files (zero W: ops), e.g.
   CALIBRAT/EL52_001 F:2402 S:0 R:2402 (RX_DATA band 1), EL5G_001 F:2882,
   EL31_001 F:302 … — the 300/72/1820/2400/2880 B families +2 B checksum.
5. r211a cross-check proves fileverno (not disk state) selects the name: with
   compiled verno 000 for events but 001 for RX/TX DATA, r211a read EL31_000
   AND EL52_001/EL5G_001 in the same boot (logcat_r211a.txt).
6. Net effect: r211b still walked stock EL52_001 (RX_DATA band 1) → zero
   subfreq slot → assert (0,1,0), byte-identical frame to r210a/r211a.

## 3. Step-3 deliverable: r211c source fix (tree edits, .orig-s3c backups)

(a) interface/service/nvram/nvram_editor_data_item.h — ALL 106
    NVRAM_EF_EL1_MIPI*_LID_VERNO defines → "002" (backup .orig-s3c; the full
    uniform bump beats stock's disk _001 for every family member, incl. the
    walker-input RX/TX DATA and the two FEATURE flags). NVRAM init will find
    no CODE_002 files → regenerate the whole family from nvram_el1def.c
    defaults (zero-fill + copy of the static lte_custom_mipi.c tables with the
    r211a terminator rows, verified walker-safe) → write CODE_002 → EPHY reads
    our defaults. Effect verified in the r211c ELF: compiled ltable shows
    EL31/EL49/EL52/EL5G/EL5U/EL6C/EL6I/EL4R all at verno "002".
(b) service/nvram/src/nvram_interface.c (backup .orig-s3c) — belt+braces in
    nvram_external_read_data (the funnel libephy/libul1 read through): LIDs
    0x0151..0x0171 (RX_DATA+TX_DATA+BYPASS_TX_DATA) with buffer_size ==
    ldi->size are validated by nvram_r211c_mipi_data_record_valid(): 48-byte
    rows, terminator row[0]==0, every non-terminator row must have non-zero
    halfwords at +8/+16/+24/+32/+40 (exactly the walker's read pattern), no
    terminator within the record = invalid. Invalid record → buffer replaced
    by nvram_get_eL1_default_value_to_write(LID, …) output (same generator
    NVRAM init uses) and the call still returns KAL_TRUE — the closed-source
    ephy path can never assert on record content again and never blind-memcpys
    poison. Disasm-verified in the r211c ELF @0x483230 (range guard
    LID−0x151 ≤ 0x20, size==ldi->size, ≤0xFFFF, %48, row walk, fallback BL
    nvram_get_eL1_default_value_to_write @0x482ad8).

Build: FULL `perl make.sh new` on 172.16.150.217 (r211c_new.log, finished
18:57:03, no errors — only the pre-existing benign kal_error_str warnings).
Build provenance: ELF 14,811,856 B @18:56:52, MDBIN 9,002,744 B md5 29affabb
@18:56:54, BPLGU DB 7,930,556 B md5 b65fb743 @18:57:01. A copy of the packed
img also remains at tree root r211c.img (server-side convenience copy).

## 4. Verification chain performed

- md5s re-verified after scp (local == server for both deliverables).
- hdr64/tail236 byte-identical to the boot-proven container.
- ELF-level: ltable vernos 002 (above), hook disasm (above), ELF size delta
  14,811,384 → 14,811,856 (+472 B = helper + hook), MDBIN delta
  9,002,664 → 9,002,744 (+80 B payload, relink-shifted — a source rebuild is
  not byte-minimal; 2,255 changed payload regions total, expected).
- Payload-level: hook prologue e92d41ff @payload 0x483230 + guard bytes
  f5a7 73a8 3b01 b29b 2b20 confirmed in r211c.img; vector pool structure
  intact (handler words relink-shifted 0x51730B/27/4F/6D; 0x700309F0 and
  0x10634C invariants unchanged).

## 5. Flash instruction + interpretation key (Hermes)

FLASH BOTH: r211c.img (modem partition) AND the r211c BPLGU DB to
/system/etc/mddb/ (replace the stock DB; keep rollback copies:
.pre_r211c img = current r206b cbddd922, DB = stock 5353d505).

Expected evidence if the fix works:
1. No more `ephy_rf_error_check.c line=105` asserts (no type(5) assert loop);
   radio comes up.
2. fsd CMPT log should show the by-band family read as _002
   (CALIBRAT/EL52_002, EL5G_002, …) — freshly regenerated from defaults; a
   handful of W:/create ops early in boot as NVRAM writes the new versions.
3. SIM state: if the modem boots clean but SIM remains NOT_READY, the next
   suspects stay per SIM-READY-MAP §S2.4 (variant/band config) — this round
   only removes the boot assert and the HTC-calibration poisoning.
If the assert recurs with a DIFFERENT raiser/line: capture dmesg frame; the
line number (real assert line, not the CCCI pool word) decides the next step.
