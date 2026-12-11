# ROUND 177/178 — instrumented assert → root cause → bars

Goal: custom modem registers on network (bars), no ephy asserts.

## What was achieved

1. **:135 root-caused and killed** — walker was fed a runtime-poisoned pointer
   (0xF27911F5 = B39_RX_DATA+277, odd garbage written into the base pointer
   arrays by an as-yet-unfound runtime writer). Instrumented-assert builds
   (r177/r177e) proved: crash = configure_process(band=10, row=10, evt=11),
   pointer = mid-DATA-table garbage. NOT the set-swap (r177b proved), NOT
   NVRAM records (all audited clean, /data + raw partition + post-boot).
2. **Guarded slot loads** (r177f/r178 series): builder's 8 table-pointer loads
   now validate + substitute → :135 eliminated completely.
3. **13 base DATA tables restored stock-exact** on the server (B40 RX 2→11 rows
   etc.) + forced NVRAM regen (DynamicQueryNvramUpdate→0).

## Crash ladder (each rung = one real fix)
| build | crash | cause found |
|---|---|---|
| r176d | :135 (0,10,1) | poisoned table pointer (odd, mid-DATA) |
| r177f | :85 (0,6,0) seq=0 | SAFE substitute table too small (BandNone=1 row) |
| r178c | :92 (0,6,18800) | SAFE=B1 tables don't cover B39 EARFCN range |
| r178d/e | data abort | Set0-source helpers let ≥threshold garbage pass |
| r178/r178b | :85 (0,6,0) | custom r175 EVENT tables vs stock DATA tables mismatch (subband indices) |

## Current blocker
EVENT tables (r175 custom, derived from pre-htc-events MOLY original) don't
subband-match the stock DATA tables now restored. Need stock EVENT tables.
Stock header (lte_custom_mipi_stock_tables.h) contains ONLY DATA tables.
Stock EVENT tables must be extracted from the stock image (60ec997c, pulled
to stock.img) — payload layout differs from custom (no 15-slot pointer runs
found at expected offsets; MD1 .bin section packing must be decoded first).

## Next steps (concrete)
1. **r178f (designed, ready to build)**: reporting-only helpers — on poison,
   the helper calls the :135 checker with paras (0, slot-idx, garbage-ptr)
   BEFORE any substitution. Every boot then tells us: which array slot, which
   value, in which order the poison lands. That pinpoints the writer's
   behavior pattern (single slot? sweep? value evolution across boots?).
   Script sketch saved in session notes; reuses make_r178e2.py machinery with
   `mov r2,{out}; movs r0,#0; pop{pc}` instead of substitution.
2. Decode stock .bin section layout → dump stock EVENT tables → r179 with
   fully stock-consistent base tables (+ helper patches, + forced regen).
3. If bars: 10-min stability, CFUN=1 cycle.
4. Long-term root fix: find the runtime poison writer (candidates left:
   L1D_MIPI_Table_Update path, UL1D store paths writing into LTE CEST).

## Poiso writer hunt (parked, need runtime SRAM visibility)
- Not found statically. All writers audited: boot read-back (records clean),
  set-swap (disabled, still crashes), GGE/UMTS updaters (other arrays).
- Next instrument: patch the helpers to log (band, slot, garbage-ptr) via
  para0/1/2 of a synthetic assert — pinpoints WHICH band's slot gets poisoned
  first, and the value, at every boot.

## Artifacts (md5)
- r177 f1cc88b2 / r177b cf248f27 / r177e f367236a / r177f e130416e
- r178 1dc01b8e / r178b 4737b596 / r178c 6d054595 / r178d 9d08eb05 / r178e 53d63f4e
- stock.img 60ec997c (device .pre_r176d)
- server: lte_custom_mipi.c.r178_pre.bak (r175-era), .r179_pre.bak (= r178 state)
- device fw chain: .pre_r177/.pre_r177b-...-e/.pre_r178*/ .pre_r178d/e, stock = .pre_r176d
