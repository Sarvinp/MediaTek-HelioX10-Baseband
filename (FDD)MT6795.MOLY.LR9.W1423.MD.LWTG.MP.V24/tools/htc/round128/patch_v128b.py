import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

old = """            static kal_uint16 r122_path[4] = {0x7f20, 0x6f07, 0, 0};
            static kal_uint8  r122_para[16];
            l4c_smu_read_sim_req(0, 15, r122_para, 16, r122_path, 0);"""
new = """            /* R128: resurrect dead usim_initialization FIRST */
            {
                static volatile kal_uint8 usim_init_done = 0;
                if (!usim_init_done) {
                    extern void usim_initialization(kal_uint32, kal_uint32);
                    usim_init_done = 1;
                    usim_initialization(0, 0);
                }
            }
            static kal_uint16 r122_path[4] = {0x7f20, 0x6f07, 0, 0};
            static kal_uint8  r122_para[16];
            l4c_smu_read_sim_req(0, 15, r122_para, 16, r122_path, 0);"""
assert old in s, "r122 block not found"
s = s.replace(old, new)
open(P, "w").write(s)
print("R128 installed on top of r122 args")
