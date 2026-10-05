import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# Add RAM-range guard on the dumper window (r121 fix)
old = """        const volatile kal_uint8 *p = (const volatile kal_uint8 *)data;
        /* R117: header window = 12 bytes BEFORE data (local_para
           header incl. result field). */
        if ((kal_uint32)data < 0x100c || (kal_uint32)data >= 0x800000) return;
        p = p - 12;"""
new = """        const volatile kal_uint8 *p = (const volatile kal_uint8 *)data;
        /* R121: RAM-range guard — some cnf deliveries pass IO-range
           ptrs (e.g. 0x4000115); deref aborts. Skip those silently. */
        if ((kal_uint32)data < 0x100c || (kal_uint32)data >= 0x800000) return;
        /* R117: header window = 12 bytes BEFORE data (local_para
           header incl. result field). */
        p = p - 12;"""
assert old in s, "dumper block not found"
s = s.replace(old, new)
open(P, "w").write(s)
print("R121: dumper RAM guard installed")
