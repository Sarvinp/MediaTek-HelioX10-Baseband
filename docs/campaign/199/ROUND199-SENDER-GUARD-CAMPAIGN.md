# Round 199 — sender-guard campaign (d→g): whack-a-mole proven; rolled back to r198

## Builds flashed tonight (all from r198 base, phone restored to r198 at close)
| build | md5 | change | result |
|---|---|---|---|
| r199d | 115d4457 | guard @do_send_msg 0x37DD34 (cave 0x30A50) | loop narrowed: bursts only, then resumed via the TWIN caller |
| r199e | 8c61197d | + guard @do_send_msg_adt 0x37DE44 (cave 0x30AA0) | 4.2s loop DEAD; episodic 3-crash bursts every ~3-5 min |
| r199f | f59d0da7 | + guards @0x11CFA4 + 0x37E5E6 (all 4 BL callers covered) | bursts persist — top-byte 0xF2 check too loose |
| r199g | ddcdb20f | all 4 tightened to top16 ∈ [0xF276,0xF27B] (real TCM) | crash MOVED to tst_log_primitive+10 (0x11B22B) — the LOGGER now |

## The definitive finding
Every consumer of the corrupted module-table entry crashes in turn:
kal_enque_msg (guarded) → its twin (guarded) → ext-queue senders (guarded) → **tst_log_primitive**
(the logging path that do_send_msg invokes via 0x11B220). Consumer-guarding is ENDLESS — the bad
object is the **module-table entry of the never-spawned SIM task** (its [entry+0x14] TCB pointer
and surrounding fields are stale garbage), and everything that touches the entry faults.

## Next session's real fix (choose at next session)
1. **Init-time neutralization** — earliest boot code that walks the module table: for the dead
   SIM entry, write a benign "invalid" marker (TCB=0 + alive-flag=dead) so ALL consumers reject
   it uniformly. One patch, fixes the class.
2. **msg_send-common alive-check** — if there's a task-alive/status field in the module entry,
   check it in ONE shared pre-dispatch point (need disasm of the table walker to find it).
3. Stock comparison — how does stock's table entry for SIM look at the same boot phase?
   (Stock spawns the task; that's the actual difference. May be unfixable without the substrate.)

## Evidence trail
- r199e: bursts at 515-528 / 744-753 / 1067-1075 (~3 crashes each, then quiet) — muxd restart-driven
- r199f: same pattern (hooks present but 0xF2-mask too loose)
- r199g: 4 crashes @0x11B22B tst_log_primitive+10 in 11s — logger consumes the same bad entry
- All builds verified: original-byte asserts, cave disasm, r198 edit set intact, rollback ladder

## State at close
- Phone: **r198 (785c9e9f)** restored, rebooted — the known-stable base (crash loop at 6.1s exists
  there but phone boots; documented).
- Rollback ladder: r198 → r199b → stock, all on disk.
- Files: make_r199d/e/f/g*.py + images + this report in modem-ver-199/.
