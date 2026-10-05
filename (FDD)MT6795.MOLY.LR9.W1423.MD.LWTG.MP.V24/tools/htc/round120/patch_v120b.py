import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

old = "        l4c_smu_read_sim_req(0, 14, 0, 0, 0, 0);"
new = "        l4c_smu_read_sim_req(0, 15, 0, 0, 0, 0);   /* R120: 15=6F07 (14=6F05 off-by-one) */"
assert old in s, "call not found"
s = s.replace(old, new)
open(P, "w").write(s)
print("index fixed to 15")
