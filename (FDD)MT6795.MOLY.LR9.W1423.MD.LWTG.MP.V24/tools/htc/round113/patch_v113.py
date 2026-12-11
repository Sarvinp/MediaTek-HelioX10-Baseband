import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# R113 observability: one-shot assert inside htc_read_sim_lrsp_impl
# M3 (0x1131): lrsp impl invoked at all.
# M4 (0x1142): invoked with data (non-null, len>=9).
old = """void htc_read_sim_lrsp_impl(kal_uint32 peer, kal_uint16 len,
                            const kal_uint8 *data, kal_uint8 flag)
{
    kal_int32 i, k, scan;
    if (data == 0 || len < 9) return;"""
new = """void htc_read_sim_lrsp_impl(kal_uint32 peer, kal_uint16 len,
                            const kal_uint8 *data, kal_uint8 flag)
{
    kal_int32 i, k, scan;
    static volatile kal_uint8 m3 = 0, m4 = 0;
    if (!m3) { m3 = 1; kal_assert_fail_line("R113M3_LRSP_CALLED", "custom_imsi_thunk.c", 0x1131); }
    if (data != 0 && len >= 9 && !m4) { m4 = 1; kal_assert_fail_line("R113M4_LRSP_DATA", "custom_imsi_thunk.c", 0x1142); }
    if (data == 0 || len < 9) return;"""
assert old in s, "lrsp impl body not found"
s = s.replace(old, new)

# extern decl for the assert (default-level signature)
if "extern void kal_assert_fail_line" not in s:
    s = s.replace("extern void       l4csmu_get_imsi(kal_uint8 *dst8);",
                  "extern void       l4csmu_get_imsi(kal_uint8 *dst8);\nextern void kal_assert_fail_line(char* expr, char* file, kal_uint32 line);")

open(P, "w").write(s)
print("R113 lrsp instrumentation added")
