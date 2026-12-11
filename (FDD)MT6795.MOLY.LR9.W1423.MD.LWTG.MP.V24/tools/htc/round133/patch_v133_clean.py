import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# R133 CLEAN: strip ALL assert/dump instrumentation from the file.
# The pipeline is proven working; instrument noise may itself be
# part of the instability (assert = MD reset = state loss). A clean
# build lets the index-15 read + imsi scan + CIMI chain run
# undisturbed. Keep: RAM guard, imsi scan, my_imsi, CIMI answer.

import re
# 1. remove the whole R114 dump block (from its comment to the
#    closing brace of that inner block) — find via markers:
start = s.find("    /* R114: dump first 12 bytes")
end_marker = "    kal_int32 i, k, scan;"
ei = s.find(end_marker)
assert start > 0 and ei > start, "blocks not found"
s = s[:start] + s[ei:]

# 2. remove the R114_OUT and MATCHED asserts (keep the logic)
s = s.replace('if (!fired) { fired = 1; kal_assert_fail_line("R114_OUT", "custom_imsi_thunk.c", 0x1100); }  /* no data */',
              '/* no data */')
s = s.replace('if (!fired) { fired = 1; kal_assert_fail_line("R114_OUT", "custom_imsi_thunk.c", 0x1143); }  /* MATCHED */',
              '/* MATCHED */')

# 3. remove M3/R113 asserts if present
s = s.replace('''    /* R113 M3: lrsp impl invoked (one-shot) */
    {
        static volatile kal_uint8 r113_m3_fired = 0;
        if (!r113_m3_fired) {
            r113_m3_fired = 1;
            kal_assert_fail_line("R113M3_LRSP_IMPL_RAN", "custom_imsi_thunk.c", 0x1133);
        }
    }''', '')

# 4. remove unused extern
s = s.replace('extern void kal_assert_fail_dump(char* expr, char* file, kal_uint32 line, kal_uint32 ex1, kal_uint32 ex2, kal_uint32 ex3, void *dump_param);\n', '')
s = s.replace('extern void kal_assert_fail_line(char* expr, char* file, kal_uint32 line);\n', '')

open(P, "w").write(s)
print("R133: instrumentation stripped")
