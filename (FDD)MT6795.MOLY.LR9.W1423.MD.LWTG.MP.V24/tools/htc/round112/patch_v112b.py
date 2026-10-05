import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# Replace the kal_assert calls with kal_assert_fail_line (linkable,
# proven interface): M1 -> line 0x1111, M2 -> line 0x1122
s = s.replace(
    'extern void kal_assert(kal_int32 expr, const kal_char *file, const kal_char *expr_str, kal_int32 line);\nextern void l4c_smu_read_sim_req',
    'extern void kal_assert_fail_line(kal_uint32 line);\nextern void l4c_smu_read_sim_req')
s = s.replace(
    '        kal_assert(0, (kal_char *)__FILE__, (kal_char *)"R112M1_CAPTURE_RAN", __LINE__);',
    '        kal_assert_fail_line(0x1111);   /* M1: capture ran */')
s = s.replace(
    '            kal_assert(0, (kal_char *)__FILE__, (kal_char *)"R112M2_IMSI_MATCHED", __LINE__);',
    '            kal_assert_fail_line(0x1122);   /* M2: IMSI matched */')

open(P, "w").write(s)
print("switched to kal_assert_fail_line")
