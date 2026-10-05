import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# The #else branch (default build) signature: (expr, file, line).
# Our extern conflicts because we declared the L1/L2 variant.
s = s.replace(
    "extern void kal_assert_fail_line(kal_uint32 line);",
    "extern void kal_assert_fail_line(char* expr, char* file, kal_uint32 line);")
s = s.replace(
    "        kal_assert_fail_line(0x1111);   /* M1: capture ran */",
    '        kal_assert_fail_line("R112M1_CAPTURE_RAN", "custom_imsi_thunk.c", 0x1111);   /* M1 */')
s = s.replace(
    "            kal_assert_fail_line(0x1122);   /* M2: IMSI matched */",
    '            kal_assert_fail_line("R112M2_IMSI_MATCHED", "custom_imsi_thunk.c", 0x1122);   /* M2 */')

open(P, "w").write(s)
print("signatures fixed for default assert level")
