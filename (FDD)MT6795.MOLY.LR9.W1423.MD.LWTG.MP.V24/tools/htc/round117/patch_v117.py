import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# R117: dump the STRUCTURAL header window instead of data[0..11].
# The impl receives (peer, len, data, flag). In MTK ilm flows, data
# points INTO the local_para payload; the local_para_struct header
# (len field at -4? layout: {local_para_ptr?, msg_id?, len}) sits
# BEFORE data. Dump the 12 bytes ENDING at data (i.e. data-12..data)
# to capture the header + result fields.
old = "const volatile kal_uint8 *p = (const volatile kal_uint8 *)data;   /* R115: arg3 = response buffer */"
new = """const volatile kal_uint8 *p = (const volatile kal_uint8 *)data;
        /* R117: header window = 12 bytes BEFORE data (local_para
           header incl. result field). If data-12 underflows, the
           defensive check below catches it. */
        p = p - 12;"""
assert old in s, "dumper line not found"
s = s.replace(old, new)

# The defensive bound check must now allow p (data-12) — adjust guard:
old_guard = """    /* R105: defensive — only touch plausible RAM pointers */
    if ((kal_uint32)msg <= 0x1000 || (kal_uint32)msg >= 0x800000) return;"""
# guard is on 'msg' in capture fn, not the impl dump; the dumper has
# no guard. Add one for data-12 window:
old_dump = """        const volatile kal_uint8 *p = (const volatile kal_uint8 *)data;
        /* R117: header window = 12 bytes BEFORE data (local_para
           header incl. result field). If data-12 underflows, the
           defensive check below catches it. */
        p = p - 12;"""
new_dump = """        const volatile kal_uint8 *p = (const volatile kal_uint8 *)data;
        /* R117: header window = 12 bytes BEFORE data (local_para
           header incl. result field). */
        if ((kal_uint32)data < 0x100c || (kal_uint32)data >= 0x800000) return;
        p = p - 12;"""
assert old_dump in s, "dump block not found"
s = s.replace(old_dump, new_dump)

open(P, "w").write(s)
print("R117: header-window dump installed")
