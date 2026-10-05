import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

anchor = "void htc_read_sim_lrsp_impl(kal_uint32 peer, kal_uint16 len,"
idx = s.find(anchor)
assert idx >= 0, "lrsp impl signature not found"
brace = s.find("{", idx)
assert brace > 0, "opening brace not found"
ins = """
    /* R113 M3: lrsp impl invoked (one-shot) */
    {
        static volatile kal_uint8 r113_m3_fired = 0;
        if (!r113_m3_fired) {
            r113_m3_fired = 1;
            kal_assert_fail_line("R113M3_LRSP_IMPL_RAN", "custom_imsi_thunk.c", 0x1133);
        }
    }"""
s = s[:brace+1] + ins + s[brace+1:]
open(P, "w").write(s)
print("M3 assert added")
