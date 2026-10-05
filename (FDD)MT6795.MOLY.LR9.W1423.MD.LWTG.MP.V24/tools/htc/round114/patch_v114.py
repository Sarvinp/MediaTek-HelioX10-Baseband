import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# Replace the M3 one-shot assert with a payload dumper:
# first lrsp call after OUR read (flag via request counter) dumps
# the first 12 bytes of the para (3 u32 per kal_assert_fail_dump).
# kal_assert_fail_dump(line, ex1, ex2, ex3, dump_param) per header.
old = """    /* R113 M3: lrsp impl invoked (one-shot) */
    {
        static volatile kal_uint8 r113_m3_fired = 0;
        if (!r113_m3_fired) {
            r113_m3_fired = 1;
            kal_assert_fail_line("R113M3_LRSP_IMPL_RAN", "custom_imsi_thunk.c", 0x1133);
        }
    }"""
new = """    /* R114: dump first 12 bytes of the response para (one boot per
       12 bytes via kal_assert_fail_dump ex1/ex2/ex3). Sequence
       counter picks which 12-byte window to report. */
    {
        static volatile kal_uint8 r114_seq = 0;
        kal_uint32 ex1 = 0, ex2 = 0, ex3 = 0;
        const volatile kal_uint8 *p = (const volatile kal_uint8 *)peer_buf;
        kal_uint32 base = (kal_uint32)r114_seq * 12;
        kal_uint8 k;
        for (k = 0; k < 12; k++) {
            kal_uint32 byte = (base + k < 64) ? p[base + k] : 0xEE;
            if (k < 4) ex1 |= byte << (24 - k * 8);
            else if (k < 8) ex2 |= byte << (24 - (k - 4) * 8);
            else ex3 |= byte << (24 - (k - 8) * 8);
        }
        r114_seq++;
        if (r114_seq > 5) r114_seq = 5;   /* stop advancing; keep
            dumping last window until reset */
        {
            extern void kal_assert_fail_dump(kal_uint32 line, kal_uint32 ex1, kal_uint32 ex2, kal_uint32 ex3, void *dump_param);
            kal_assert_fail_dump(0x1144, ex1, ex2, ex3, 0);
        }
    }"""
assert old in s, "M3 block not found"
s = s.replace(old, new)
open(P, "w").write(s)
print("R114 payload dumper installed")
