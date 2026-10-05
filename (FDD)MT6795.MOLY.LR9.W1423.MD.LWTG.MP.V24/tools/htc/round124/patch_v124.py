import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# R124: establish the file-info context FIRST by calling the dead
# legacy function sim_get_ps_info (proven dead: 0 BL, 0 ptr refs).
# Its args at entry: r0->sp[28] (some msg/peer), r1->r4 (param).
# MTK legacy pattern: (peer_id, param)? From R62 analysis the 2G
# init called it during sim init. Safest guess for args from disasm:
# r0 stored to sp+28 (kept), r1 to r4 (kept) — both used later.
# We'll call with (0, 0) and observe via M-markers whether the
# context gets established (M1 capture now fires = win).
old = """        /* R122: real args — zeroed para/path left context NULL in
           the response, crashing the cnf handler (r105/117/121). */
        {
            static kal_uint16 r122_path[4] = {0x7f20, 0x6f07, 0, 0};
            static kal_uint8  r122_para[16];
            l4c_smu_read_sim_req(0, 15, r122_para, 16, r122_path, 0);
        }"""
new = """        /* R124: STEP 1 - establish file-info context by calling the
           DEAD legacy fn sim_get_ps_info (0 BL/0 ptr refs in build).
           STEP 2 - then the index-15 read has context. */
        {
            extern void sim_get_ps_info(kal_uint32 a, kal_uint32 b);
            sim_get_ps_info(0, 0);
        }
        {
            static kal_uint16 r122_path[4] = {0x7f20, 0x6f07, 0, 0};
            static kal_uint8  r122_para[16];
            l4c_smu_read_sim_req(0, 15, r122_para, 16, r122_path, 0);
        }"""
assert old in s, "r122 block not found"
s = s.replace(old, new)
open(P, "w").write(s)
print("R124: sim_get_ps_info resurrection + index-15 read")
