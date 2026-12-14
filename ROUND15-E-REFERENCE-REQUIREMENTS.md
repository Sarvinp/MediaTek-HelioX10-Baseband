# ROUND15-E — Calibration Reference Requirements (2026-12-14)

## The comparison targets

- `EL31_000` (RX Event, LID 0x119, 300 B + the 2-B trailer) — the current md5
  `16155c32879c4a9d`.
- `EL52_001` (RX Data, LID 0x151, 2,400 B + the 2-B trailer, md5 `26a65219c27ea934…`) —
  the Band-1 copy = the first 432 B (9 × 48-B records); the records 2–3 populated,
  4–5 zero on disk.

## What qualifies as a valid reference pair

1. **Device:** the same model (HTC One M9e, himaruhl) in a known-working SIM state.
2. **RF/hardware variant:** the same RF variant as this unit (**1506V24P59**,
   confirmed by the DHL banner in the dumps). A different variant re-tunes bands,
   channels, and MIPI sequencing — its records would differ for legitimate reasons
   and could produce **misleading conclusions** (the differences misread as defects,
   or the coincidental matches misread as health).
3. **Calibration schema:** the same NVRAM record layout (the 48-B record grid, the
   2-B trailers, the same LID numbering) — verifiable by the structure, not the values.
4. **Firmware compatibility:** the donor running an MOLY load of the same family
   (LR9.W1423-class) so the record semantics match.
5. **Known-working condition:** the donor device demonstrably SIM READY on a live
   network at pull time.
6. **Provenance:** the pull command recorded (`su -c cat
   /data/nvram/md/NVRAM/CALIBRAT/EL31_000|EL52_001`), the device serial, the date,
   and the file hashes.
7. **Authorization:** the donor owner's consent; the campaign law compliance.
8. **Privacy:** no subscriber identifiers transported; the calibration records
   contain none, but the transport log must stay sanitized.

## Why a different-RF-variant reference misleads

The records encode band-specific frequency/channel tables and MIPI sequencing for
THIS variant's RF front-end. A foreign variant differs legitimately in every record;
any observed difference would be attributable to the variant, not to the defect —
making the comparison uninterpretable.

## Observed inconsistency vs the factory-validity judgment

The current finding ("the event demands 2..5; the file supplies only 2..3") is an
**observed configuration inconsistency**. Whether it is a **factory-calibration
defect** requires the healthy reference: if the healthy pair also carries zero
records 4–5 with an active range 2..5, the shape is the template norm and the
inconsistency dissolves; if the healthy pair populates them, the defect is
confirmed. **No validity judgment is made in this report.** No calibration data was
modified, transplanted, or generated.
