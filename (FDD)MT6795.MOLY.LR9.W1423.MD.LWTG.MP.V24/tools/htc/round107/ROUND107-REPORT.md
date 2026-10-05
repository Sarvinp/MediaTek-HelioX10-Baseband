# Round 107 — Static PHB EF Registry Found in ROM (modem-ver-107)

## Discovery
- phb_sim_info_tbl (section 10, RAM-init) derives from a STATIC EF
  registry in ROM @~0x732fc0: pairs of (type, file_id):
    (2,6F11)(2,6F12)(2,6F13)...(2,6F19)(2,6F3A=ADN)(3,6F3B=ANR)...
- This table feeds PHB descriptor init — patching ONE file_id here
  (e.g. 6F13→6F07, an obscure language-pref EF) makes the PHB task
  itself register and read 6F07 through its OWN machinery.

## ver-107 patch (minimal, data-only, 2 bytes)
- File offset 0x732fca: '13 6f' → '07 6f'
- Combined with r97's sender (a 0xD1C PHB read request for that
  type) — or even simpler: PHB init itself reads all registered EFs
  when building the phonebook (PBR walk) — the read may happen
  automatically at boot.
- Readout: AT+CPBR via rild (legit interface) once entry stored.

## Risks (assessed, accepted for NEXT build only after disasm check)
- Record-vs-transparent shape mismatch may make PHB reject/ignore
  the file — safe failure (no crash expected: PHB handles unknown
  files gracefully during PBR walk).
- Must verify 0x732fc0 table is COPIED to RAM at init (then ROM
  patch works) vs directly consumed.

## State
- Phone: r97 + v4, READY, stable. No flash this round (discovery).
