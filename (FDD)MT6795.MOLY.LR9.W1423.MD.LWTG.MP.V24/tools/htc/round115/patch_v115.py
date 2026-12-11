import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# r114 bug: dumped 'peer' (peer id int) as pointer -> data abort.
# Fix: dump 'data' (arg 3, the actual response buffer).
old = "const volatile kal_uint8 *p = (const volatile kal_uint8 *)peer;"
new = "const volatile kal_uint8 *p = (const volatile kal_uint8 *)data;   /* R115: arg3 = response buffer */"
assert old in s, "peer deref not found"
s = s.replace(old, new)
open(P, "w").write(s)
print("r115: dumper now reads 'data' arg")
