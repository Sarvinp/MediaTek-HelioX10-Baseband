import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()
NL = chr(92) + "n"

# 1. extern for l4c_send_msg_to_sim
s = s.replace(
    "extern void phb_send_ilm(kal_uint8, kal_uint16, void *, kal_uint8);",
    "extern void phb_send_ilm(kal_uint8, kal_uint16, void *, kal_uint8);\n"
    "extern void l4c_send_msg_to_sim(kal_uint16 msg_id, void *msg, kal_uint8 flag);")

# 2. replace the phb_send_ilm call in try_fill with l4c_send_msg_to_sim
s = s.replace(
    "        phb_send_ilm(0x66, 0x4bf, m, 0);",
    "        l4c_send_msg_to_sim(0x4bf, m, 0);   /* R103: L4C-routed -> smu cnf handler (our hook) */")

open(P, "w").write(s)
print("ver103 patched: sender rerouted to L4C")
