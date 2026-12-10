# Round 166 — AT-level RF-on test: the chain closed end-to-end (modem-ver-165)

## Working AT channel established (first on this project)
- Found the sanctioned path: atcid → /dev/socket/adb_atci_socket.
  Built a static ARM client on the build server (gcc-arm-linux-gnueabi),
  ran it as root on the phone.
- Gate found: "Not access to modem in User Mode" — unlocked with
  AT+ATCI=1 (atcid's own engineering switch).
- Second find: persist.service.pct.mode was 1 (AT&T carrier PCT lock)
  → set 0.

## The decisive experiment: AT+CFUN=1 (radio power ON)
Result (with r97 + full r161 cal restore, all prior states equal):
1. CFUN=1 accepted → RF power-on begins
2. IMMEDIATELY: RFD_MIPIevent.c@FMC:134 assert (ELM_status=0xae) —
   the DSP's MIPI-table walk fails on the missing per-unit cal
3. EE reset → CFUN falls back to 4 (radio off) → framework/rild
   re-sets CFUN=1 → walk fails again
4. CREG stays 1,2 (searching), CSQ 99,99 — receiver NEVER completes
   init, cannot measure any channel
5. No registration possible — AT level now proves it

## The complete causal chain (every link now has direct evidence)
- Pre-project loss of per-unit factory cal (r163: nvram backups
  identical; r164: protect1/2 = journals only, no payloads)
- Stock MD crash-loops at boot on this cal state (r165)
- r97 nops silence the BOOT-time asserts → phone reaches READY
  (this is why September looked "stable" — the radio was never ON)
- RF-ON is the first operation that touches the missing data →
  FMC:134 → EE → RF init aborted → zero measurements → RSSI 99
- Therefore: no registration, no bars, on ANY software, until the
  per-unit MIPI/RF cal records exist on the device

## Why September's "READY + stable" was misleading
CFUN was 4 (radio off) — RF was never exercised. The r97 build was
never actually RF-tested in September; the assert chain only fires
at radio power-on, which today's ATCI work performed for the first
time under controlled observation.

## Conclusion (final, three independent proofs)
Software recovery is exhausted. The device requires:
1. Donor M9e nvram (working unit, SP Flash Tool readback of mmcblk0p2
   or /data/nvram pull) — transplant procedure ready, or
2. META/ATE factory recal rig
Every software path has been tried and documented with evidence.

## Infrastructure built this round (reusable)
- atci_client/atci_client2/atci_cfun1/atci_poll: static ARM AT
  clients (server cross-build → adb push → root run)
- AT+ATCI=1 unlock, pct.mode discovery
- cmux9.py: working GSM0710 client (MD accepts SABM DLC0/DLC1)
- Full radio/MD log capture tooling
