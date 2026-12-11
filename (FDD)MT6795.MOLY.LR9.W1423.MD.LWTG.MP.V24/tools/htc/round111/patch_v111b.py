import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

old = """        m[15] = 0;   m[16] = 0;
        (void)m;   /* R110: sender reverted to no-op (isolated registry test) */"""
new = """        m[15] = 0;   m[16] = 0;
        /* R111: use the driver's OWN index for 6F07 (usim_ef_info
           entry 14) over the SAFE tested request path */
        l4c_smu_read_sim_req(0, 14, 0, 0, 0, 0);
        (void)m;"""
assert old in s, "block not found"
s = s.replace(old, new)
open(P, "w").write(s)
print("ver111: index-14 read via safe path")
