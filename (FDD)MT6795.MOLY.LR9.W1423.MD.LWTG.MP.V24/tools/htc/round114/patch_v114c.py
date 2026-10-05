import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# Header declares kal_assert_fail_dump TWICE via #if/#else; our
# extern re-declares with a different form -> conflict. Simplest:
# remove OUR extern and include the header instead (it's already on
# the include path per kal_public_api usage elsewhere in tree).
s = s.replace(
    "extern void kal_assert_fail_dump(char* expr, char* file, kal_uint32 line, kal_uint32 ex1, kal_uint32 ex2, kal_uint32 ex3, void *dump_param);",
    "")
if "#include \"kal_public_api.h\"" not in s:
    s = s.replace('#include "kal_public_api.h"', '#include "kal_public_api.h"\n#include "kal_public_api.h"  /* already; keep single */')
# Actually check what includes exist:
print([l for l in s.split(chr(10)) if "include" in l and "kal" in l][:4])
open(P, "w").write(s)
print("removed conflicting extern; includes listed above")
