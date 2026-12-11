import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# Fix parameter name: the impl's first arg is 'peer' not 'peer_buf'
s = s.replace("const volatile kal_uint8 *p = (const volatile kal_uint8 *)peer_buf;",
              "const volatile kal_uint8 *p = (const volatile kal_uint8 *)peer;")

# Fix dump signature for default (non-level) build: (expr,file,line,ex1..3,dump)
s = s.replace(
    "extern void kal_assert_fail_dump(kal_uint32 line, kal_uint32 ex1, kal_uint32 ex2, kal_uint32 ex3, void *dump_param);",
    "extern void kal_assert_fail_dump(char* expr, char* file, kal_uint32 line, kal_uint32 ex1, kal_uint32 ex2, kal_uint32 ex3, void *dump_param);")
s = s.replace(
    "kal_assert_fail_dump(0x1144, ex1, ex2, ex3, 0);",
    'kal_assert_fail_dump("R114_DUMP", "custom_imsi_thunk.c", 0x1144, ex1, ex2, ex3, 0);')

open(P, "w").write(s)
print("R114 fixed: arg name + dump signature")
