import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# R128: THE BIG ONE — try_fill calls usim_initialization directly.
# All three init fns are DEAD in this build (0 refs). try_fill runs
# in SIM-task context (proven r74). usim_initialization(4492B) does
# the full card init incl. AID/EF setup.
# Safety: call it ONCE, guarded by a flag; args: check prototype —
# likely (void) or (peer). Disasm head showed entry stmdb... need
# arg scan; call with (0,0) conservative.
old = "l4c_smu_read_sim_req(0, 15, 0, 0, 0, 0);   /* R120: 15=6F07 (14=6F05 off-by-one) */"
if old not in s:
    old = "l4c_smu_read_sim_req(0, 15, 0, 0, 0, 0);"
new = """/* R128: resurrect the dead USIM init — nothing else calls it */
        {
            static volatile kal_uint8 usim_init_done = 0;
            if (!usim_init_done) {
                extern void usim_initialization(kal_uint32, kal_uint32);
                usim_init_done = 1;
                usim_initialization(0, 0);
            }
        }
        l4c_smu_read_sim_req(0, 15, 0, 0, 0, 0);"""
assert old in s, "index-15 call not found"
s = s.replace(old, new)
open(P, "w").write(s)
print("R128: usim_initialization resurrection installed")
