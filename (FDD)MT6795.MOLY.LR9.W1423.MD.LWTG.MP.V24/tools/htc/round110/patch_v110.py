import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# Revert the sender to a no-op: find the 0x4BF send block and neuter it.
old = "        l4c_send_msg_to_sim(0x4bf, m, 0);   /* R103: L4C-routed -> smu cnf handler (our hook) */"
new = "        (void)m;   /* R110: sender reverted to no-op (isolated registry test) */"
assert old in s, "sender call not found"
s = s.replace(old, new)

open(P, "w").write(s)
print("ver110: sender neutered")
