import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# Instrument capture with R74-style one-shot asserts (2 markers):
# M1 = capture invoked; M2 = scan matched.
marker = '''
/* ---- R112 observability: one-shot asserts (dmesg markers) ----
   M1: capture invoked. M2: scan matched.
   kal_assert signature per kal_public_api.h usage in tree. */
static volatile kal_uint8 r112_m1_fired = 0;
static volatile kal_uint8 r112_m2_fired = 0;
void htc_sim_read_cnf_capture(void *msg);
'''
anchor = "/* ---- capture: called with r0 = read cnf msg (ilm) ---- */"
assert anchor in s, "capture anchor not found"
s = s.replace(anchor, marker + "\n" + anchor)

# Insert M1 assert at capture entry (after guard), M2 where match found
old_guard = """    /* R105: defensive — only touch plausible RAM pointers */
    if ((kal_uint32)msg <= 0x1000 || (kal_uint32)msg >= 0x800000) return;"""
new_guard = """    /* R105: defensive — only touch plausible RAM pointers */
    if ((kal_uint32)msg <= 0x1000 || (kal_uint32)msg >= 0x800000) return;
    if (!r112_m1_fired) {
        r112_m1_fired = 1;
        kal_assert(0, (kal_char *)__FILE__, (kal_char *)"R112M1_CAPTURE_RAN", __LINE__);
    }"""
assert old_guard in s, "guard block not found"
s = s.replace(old_guard, new_guard)

old_match = """        my_imsi[0] = p[0];
        { int q; for (q=0;q<n;q++) my_imsi[1+q]=p[1+q]; }
        my_imsi_valid = 1;
    }
}

/* ---- entry trampoline"""
new_match = """        my_imsi[0] = p[0];
        { int q; for (q=0;q<n;q++) my_imsi[1+q]=p[1+q]; }
        my_imsi_valid = 1;
        if (!r112_m2_fired) {
            r112_m2_fired = 1;
            kal_assert(0, (kal_char *)__FILE__, (kal_char *)"R112M2_IMSI_MATCHED", __LINE__);
        }
    }
}

/* ---- entry trampoline"""
assert old_match in s, "match block not found"
s = s.replace(old_match, new_match)

# ensure kal_assert declared
if "extern void kal_assert" not in s:
    s = s.replace("extern void l4c_smu_read_sim_req",
                  "extern void kal_assert(kal_int32 expr, const kal_char *file, const kal_char *expr_str, kal_int32 line);\nextern void l4c_smu_read_sim_req")

open(P, "w").write(s)
print("R112 instrumentation added")
