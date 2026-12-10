# Round 203 — EIND decouple + reachability proof + sender xref

## Phone state: r202b (ab0a742c) — stable, 40+ min zero-fatals, rollback anchor

## Build chain
| build | base | md5 | change | result |
|---|---|---|---|---|
| r203a | r202b | 373dcb49 | EIND splice → sim_ready trampoline (NULL-guarded) | zero fatals, NO EIND |
| r203b | r203a | 889e9a05 | reachability traps on r202b base (L4 dropped) | both silent — structural (no L4 msgs) |
| r203c | r202m | ac6471fc | SAME traps on r202m base (L4 alive + dispatching) | **both silent — REAL result** |
| r203d | r203c | 71800035 | + l4ctcm_start_cnf_hdlr ENTRY trap (0x4C62) | **also silent — function never called** |

## Key finding: handler table wired, message 0x662 never sent — senders present, their callers stripped

The l4ctcm_start_cnf_hdlr handler table is at **0x72525C** (166 entries, all
non-zero function pointers, byte-identical between stock ELF and our build).
Entry [124] = 0x3E7BC1 = l4ctcm_start_cnf_hdlr. The table and the handler
function are **present and correctly wired** in our build.

The handler never fires because **msg 0x662 is never sent** (see completed
sender xref below): the sender functions exist in our build, but the UMTS L1
chain that should call them is part of the stripped HTC substrate.

### Table reconciliation
- 0x72565C (r195's "l4c_cnf_ft") = string data ("com4_l4_phb_msg.sc"), NOT a function table
- 0x72525C = the true handler function-pointer table (166/166 code-range entries)
- Table base referenced from code at literal VA 0x38CC54 (unnamed function)

### Sender xref — COMPLETED (static analysis, verified with capstone on r198_base.elf)

**Dispatcher math cracked.** The L4 dispatcher island lives at 0x38CA0E–0x38CA34
(mid-loop jump island — the reason the earlier backward prologue scan near the
literal pool at 0x38CC54 looked "inconclusive"):

```
0x38CA0E: sub.w r2, r3, #0x680 ; subs r2, #0xE ; uxth ; cmp #0x83
          -> table @0x725538 (SECOND table — msgs 0x68E-0x711)
0x38CA1E: sub.w r2, r3, #0x5E0 ; subs r2, #6    -> index = msg_id - 0x5E6
          uxth r1, r2 ; cmp r1, #0xA5 (166 entries, bounds check)
0x38CA2A: ldr r3, [pc, #0x228]  -> literal 0x38CC54 = 0x72525C (table base)
0x38CA30: ldr.w r3, [r3, r2, lsl #2] ; blx r3   (indirect handler dispatch)
```

- **base_msg_id = 0x5E6** (no longer a candidate — a derived fact)
- **entry[124] = msg_id 0x662** — the exact message that would call the
  never-firing handler 0x3E7BC0
- Both tables are real: 0x72525C (msgs 0x5E6–0x68B) and 0x725538 (0x68E–0x711)

**Senders found — and they are NOT stripped.** Verified `movw #0x662` sites with
ILM alloc/send signature:

| site | function | signature |
|---|---|---|
| 0x67C868 (thumb entry; 72 B) | **fn_C — clean self-contained sender** | allocates msg 0x662 via 0x37DF30(6,1,src,0x662), fills 2 payload bytes from its r0/r1 args (strb [r0,#4]/[r0,#5]), sends via 0x37E52A with r0=0x1C3, r1=0x1C2, r2=0x1D0, r3=0x6863 — 20 instructions, done |
| 0x3F4144 (120 B), 0x3F41BC (364 B) | fn_A/fn_B — conditional senders | build 0x662 on fallback paths (tail b.w 0x3D4B1C / via 0x3D4910) |

All three are **byte-identical in r203d** (496/496 and 128/128 spot checks).
Caveat: that compares our-lineage ELF vs our image; a stock-dump comparison is
still open but not blocking.

**The real shape of the wall:** fn_A/B/C have **zero callers** in our build —
no BL, no B.W, no data-table pointer anywhere. The stripped HTC code is not the
sender — **it is the sender's CALLER** (the UMTS L1 chain that decides "TCM
started, notify L4C"). That is why "sender lives in the stripped substrate" kept
being half-right: the senders exist, their trigger doesn't.

**The opportunity this opens:** fn_C is self-contained — takes two payload bytes
in r0/r1, does everything else itself. No stripped callers and no stock
transplant needed to test the chain end-to-end (**Option A just shrank
dramatically**): call fn_C directly, once per boot, from a context that provably
fires — the L4 dispatcher entry, proven live by r202l.

Next build (r203e, pending): r202m base + first-dispatch-only latch in the
dispatcher cave -> save {r0-r3,lr} -> movs r0,#0 ; movs r1,#0 -> BL 0x67C868 ->
restore -> stock flow. Acceptance: no new fatal; +EIND:64 then +EIND:128 in
radio log within 90 s; muxd advances past open_serial_device cycling.

### Reachability proof (r203c/r203d on r202m base, L4 alive + dispatching)
| trap | address | code | result |
|---|---|---|---|
| l4ctcm_start_cnf_hdlr ENTRY (0x3E7BC0) | 0x4C62 | **NOT FIRED** |
| l4ctcm splice trigger (0x3E7C2C) | 0x4C61 | **NOT FIRED** |
| sim_ready trampoline entry (0x1EA224) | 0x4C60 | **NOT FIRED** |

## Phase 0/1 closeout (from modem-ver-202)
- L4 is alive and dispatching (r202l proved: dest 0x775 reporter fired at entry)
- 0x775 (≥0x400, outside 528-module map) is the first L4 message every boot
- 0x775 skip alone delays but does not prevent the crash (89s→299s)
- Stale-TCB remains HYPOTHESIS (r202m vs r202n differ by print-timing, not soaked equally)
- L4 kept OUT of whitelist permanently (r202b base = stable)
- DHL prints not recoverable (modem-internal buffer, no AP-readable output)

## Strategic assessment (updated after sender xref completion)
The handler table, handler function, dispatch wiring, AND the sender functions
are all present in our build. What is stripped is the senders' CALLERS — the
UMTS L1 decision chain ("TCM started, notify L4C").

Consequence: a full stock transplant (old Option A) is NOT required to test the
chain end-to-end. The minimal experiment is r203e — one direct call to fn_C
(@0x67C868) per boot from the proven-live L4 dispatcher context. If that fires
EIND:64/128, Phase 2 (CMUX range restore) unblocks and the A/B/C gate dissolves
into a normal bring-up sequence. If it fires but the chain still stalls, THEN
the substrate claim gets re-evaluated with facts.

Options (retained for reference):
A. Transplant sender-callers from stock — now a fallback, not the first move
B. Minimal AT responder in a live task — unchanged
C. Accept CCCI-only — unchanged
