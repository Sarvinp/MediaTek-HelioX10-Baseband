import sys
P = "/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24/custom/modem/common/ps/custom_imsi_thunk.c"
s = open(P).read()

# Defensive para pointer check in BOTH captures (smu + phb)
old_smu = """void htc_sim_read_cnf_capture(void *msg)
{
    const kal_uint8 *p;
    {
        const volatile kal_uint16 *fi = (const kal_uint16 *)((const kal_uint8 *)msg + 8);
        if (obs_n < 10) obs_idx[obs_n++] = *fi;
    }
    if (my_imsi_valid) return;"""
new_smu = """void htc_sim_read_cnf_capture(void *msg)
{
    const kal_uint8 *p;
    /* R105: defensive — only touch plausible RAM pointers */
    if ((kal_uint32)msg <= 0x1000 || (kal_uint32)msg >= 0x800000) return;
    {
        const volatile kal_uint16 *fi = (const kal_uint16 *)((const kal_uint8 *)msg + 8);
        if (obs_n < 10) obs_idx[obs_n++] = *fi;
    }
    if (my_imsi_valid) return;"""
assert old_smu in s, "smu capture body not found"
s = s.replace(old_smu, new_smu)

old_phb = """void htc_phb_cnf_capture(void *para)
{
    const kal_uint8 *p;
    {
        const volatile kal_uint16 *fi = (const kal_uint16 *)((const kal_uint8 *)para + 8);
        if (obs_n < 10) obs_idx[obs_n++] = *fi;
    }
    if (my_imsi_valid) return;"""
new_phb = """void htc_phb_cnf_capture(void *para)
{
    const kal_uint8 *p;
    if ((kal_uint32)para <= 0x1000 || (kal_uint32)para >= 0x800000) return;
    {
        const volatile kal_uint16 *fi = (const kal_uint16 *)((const kal_uint8 *)para + 8);
        if (obs_n < 10) obs_idx[obs_n++] = *fi;
    }
    if (my_imsi_valid) return;"""
if old_phb in s:
    s = s.replace(old_phb, new_phb)
    print("phb capture also guarded")
open(P, "w").write(s)
print("R105 defensive checks added")
