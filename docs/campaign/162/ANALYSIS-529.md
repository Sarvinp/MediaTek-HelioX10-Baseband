# Analysis note — why 529 persists (modem-ver-162)

## Table state in the current tree
- BandNone RX/TX EVENT tables := Band1 rows (r161 fix, real
  content: ASM/PA/ANT events with data-idx ranges 0..12).
- BandNone RX/TX DATA tables: MOLY-generic (rows 0-1 ASM
  21124 CWs, rows 2+ NULL). IDENTICAL to Band1's data table —
  so data-idx ranges resolve fine.
- TPC BandNone: HAS content (MOLY-generic PA table, port0,
  USID PA0, addrs 19224...) — not NULL.
- Set-0 ptrs in wcustomdata.c: wired to the real tables.

## Implication
The DSP walk cannot be failing on NULL tables anymore — all
BandNone tables now have structurally valid content. Yet 529
still fires. Two remaining hypotheses:
1. The DSP (MT6169's RFD firmware) walks the tables and
   checks the RF chip's actual MIPI device IDs/USIDs against
   the table content: MOLY-generic rows carry USID ASM0/PA0/
   ANT0 + register addresses (21124/19224...) that don't
   match the real MT6169 device map on the HTC board → sanity
   assert 529. The HTC stock rows (r51e) were extracted for
   the CUSTOM build's MT6169 map but the full port aborted;
   Band1's current rows ARE MOLY-generic, not HTC.
2. The walk happens on the BandNone SET and expects the
   board's actual band config (GPIO strap) — mismatches.

## Correct fix path (r51e redo, careful)
Transplant the STOCK (HTC) RX/TX EVENT+DATA rows for
Band1/Band2/Band5/Band8 + BandNone (=HTC board reality) from
the full stock image into ul1d_custom_mipi.c — the same
transplant r51e attempted (data-aborted then, but that was
attributed to the NVRAM bug fixed in r53+; the UMTS port was
reverted wholesale and never retried after the nvram fix).
Extract from stock_modem_1_lwg_n.img via the compiled table
layout (UL1_MIPI_EVENT_TABLE_T = u16,u16x2,u16,u32 → 12B/row
padded 4 → rows of 16B? verify alignment) — locate the
compiled tables by their Band1 event signature (ASM@260us,
PA@312, ANT@520) in the stock image, then decode.
