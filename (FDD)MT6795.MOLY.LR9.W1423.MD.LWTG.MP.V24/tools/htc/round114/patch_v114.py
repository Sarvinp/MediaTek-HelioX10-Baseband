import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# Replace the two early asserts with ONE end-of-function assert that
# encodes the outcome in the line number (assert fires AFTER scan):
old = """    kal_int32 i, k, scan;
    static volatile kal_uint8 m3 = 0, m4 = 0;
    if (!m3) { m3 = 1; kal_assert_fail_line("R113M3_LRSP_CALLED", "custom_imsi_thunk.c", 0x1131); }
    if (data != 0 && len >= 9 && !m4) { m4 = 1; kal_assert_fail_line("R113M4_LRSP_DATA", "custom_imsi_thunk.c", 0x1142); }
    if (data == 0 || len < 9) return;"""
new = """    kal_int32 i, k, scan;
    static volatile kal_uint8 fired = 0;
    if (data == 0 || len < 9)
    {
        if (!fired) { fired = 1; kal_assert_fail_line("R114_OUT", "custom_imsi_thunk.c", 0x1100); }  /* no data */
        return;
    }"""
assert old in s, "early-assert block not found"
s = s.replace(old, new)

# end-of-function outcome assert: after the scan loop, before final return
old_tail = """            for (k = 0; k < 9; k++) my_imsi[k] = data[i + k];
            my_imsi_valid = 1;
            return;
        }
}"""
new_tail = """            for (k = 0; k < 9; k++) my_imsi[k] = data[i + k];
            my_imsi_valid = 1;
            if (!fired) { fired = 1; kal_assert_fail_line("R114_OUT", "custom_imsi_thunk.c", 0x1143); }  /* MATCHED */
            return;
        }
    if (!fired) { fired = 1; kal_assert_fail_line("R114_OUT", "custom_imsi_thunk.c", 0x1142); }  /* data, no match */
}"""
assert old_tail in s, "tail block not found"
s = s.replace(old_tail, new_tail)

open(P, "w").write(s)
print("R114: single outcome-encoding assert at end of lrsp impl")
