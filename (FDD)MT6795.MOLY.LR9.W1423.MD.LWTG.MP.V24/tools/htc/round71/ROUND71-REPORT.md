# Round 71 — UNGATE-ONLY A/B: SMU Cache Confirmed EMPTY; App-Enum Boot Race Documented (modem-ver-71)

## Tests this round (3 boots)
| boot | img | SIM | IMSI query | finding |
|------|-----|-----|-----------|---------|
| 1 | r70 (thunk+ungate) | READY | FIRED -> GENERIC_FAILURE | thunk ran, sim_read_imsi failed (as r69) |
| 2 | r71 (ungate only) | READY | FIRED -> GENERIC_FAILURE | original path w/ ungate: cache read+convert still error |
| 3 | r71 | READY | NOT fired | records didn't load this boot (enum race) |

## Conclusions (evidence-backed)
1. **SMU IMSI cache is EMPTY** — ungate lets l4csmu_get_imsi run, but
   the 8 bytes at *(0xf278085c)+0x1b6 were never filled (filler = the
   SMU USIM security init that never completes). Both thunk and ungate
   paths return error because there's nothing to read.
2. **The IMSI query DOES fire on good boots** ('Exception querying
   IMSI' in SIMRecords) — the chain is: framework asks -> rild CIMI ->
   MD handler -> (empty cache | failing reader) -> error.
3. **USIM app enum is a boot race**: boot2 = 2 apps, SIM app READY,
   ISIM CCHO fails (NO_SUCH_ELEMENT, tolerable); boot3 = records never
   load. Nondeterministic MD-side session setup.
4. Card content readable & proven: EF 6F46 = 'IR-MCI' (carrier name on
   card!), ICCID->432/11, dozens of EFs via SIM_IO daily.

## The two remaining technical routes to real IMSI
A. **Fill the SMU cache**: async l4c_smu_exe_restricted_access_req READ
   of 6F07 on boot; completion handler copies 8 bytes into the cache.
   Plumbing = message IDs from l4c_sim_cmd.h + a registration point —
   needs study of the rrsp/cnf flow (symbols exist:
   l4c_smu_exe_restricted_access_rrsp @0x3a7661).
B. **Fix sim_read_imsi's session**: RE why sim_select fails for USIM
   (probably needs the session handle the EPIN flow created). Then the
   r69 thunk works as designed.
   Both need one more RE arc.

## Also established
- r71 = r70 minus thunk (BL restored, disasm-verified). Phone on r71.
- The ungate is HARMLESS (cache read of zeros + failed convert = same
  error as before, no crash).
- ISIM AID CCHO failure does NOT block the SIM app (boot2 proved).

## Next (ver-72)
Route A (cache fill): decode l4c_smu_exe_restricted_access_req's request
struct from the crsm caller (rmmi_crsm_hdlr @0x3b32c2 builds it on
stack), replicate one READ BINARY 6F07 in a boot-time source hook,
store to cache. This makes CIMI succeed with the REAL IMSI from the
working engine — no dependency on the broken SMU init.
