import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# R122: real args instead of zeros.
old = "        l4c_smu_read_sim_req(0, 15, 0, 0, 0, 0);   /* R120: 15=6F07 (14=6F05 off-by-one) */"
new = """        /* R122: real args — zeroed para/path left context NULL in
           the response, crashing the cnf handler (r105/117/121). */
        {
            static kal_uint16 r122_path[4] = {0x7f20, 0x6f07, 0, 0};
            static kal_uint8  r122_para[16];
            l4c_smu_read_sim_req(0, 15, r122_para, 16, r122_path, 0);
        }"""
assert old in s, "index-15 call not found"
s = s.replace(old, new)
open(P, "w").write(s)
print("R122: real args installed")
