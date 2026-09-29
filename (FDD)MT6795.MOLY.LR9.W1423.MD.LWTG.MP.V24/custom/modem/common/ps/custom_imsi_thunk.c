/*****************************************************************************
*  custom_imsi_thunk.c
*  R69: CIMI fallback reader (MD-side IMSI fix).
*
*  rmmi_cimi_hdlr (MD ROM) calls l4c_smu_get_imsi_req(modem_id, buf) which
*  depends on the SMU security exchange that never completes on this build.
*  Binary patch (mk_r69.py) redirects that single BL to
*  htc_cimi_read_imsi_thunk. Call-compatible: r0=modem_id (ignored),
*  r1=output buffer (caller passes sp+84, ~20 bytes usable).
*
*  The handler formats '+CIMI: "%s"' from the string at buf+1
*  ([r6+28] = buf+1), so we write the ASCII digits at buf+1.
*  Returns 0 on success (caller passes r0 to rmmi_final_rsp_generator
*  as status; original path also used l4c-style return).
*****************************************************************************/
#include "kal_general_types.h"

extern kal_int32 sim_read_imsi(kal_uint8 *imsi_struct, kal_uint8 *flag1,
                               kal_uint8 *flag2, kal_uint8 *flag3);

kal_int32 htc_cimi_read_imsi_thunk(kal_uint32 modem_id, kal_uint8 *out_buf)
{
    kal_uint8  imsi_local[24];
    kal_uint8  f1 = 0, f2 = 0, f3 = 0;
    kal_int32  ret;
    kal_int32  i, n;
    kal_uint8  nib;
    kal_int32  di;

    for (i = 0; i < 24; i++)
        imsi_local[i] = 0;

    ret = sim_read_imsi(imsi_local, &f1, &f2, &f3);
    if (ret != 0x0A00)   /* 2560 = SIM_NO_ERROR per disasm return path */
        return -1;

    /* imsi struct: 5-byte header then 9 raw IMSI bytes (disasm-verified:
       sim_al_read_binary dest = struct+5, length 9) */
    /* raw[0]: high nibble = digit count parity (odd/even), low nibble =
       digit 1. Then digits follow as nibbles. */
    n = (imsi_local[5] >> 4) & 0x1;   /* 1 => odd number of digits */
    di = 0;
    nib = imsi_local[5] & 0xF;
    if (nib > 9) return -1;
    out_buf[1 + di++] = (kal_uint8)('0' + nib);
    for (i = 6; i < 14; i++)
    {
        nib = (imsi_local[i] >> 4) & 0xF;
        if (nib > 9) return -1;
        out_buf[1 + di++] = (kal_uint8)('0' + nib);
        nib = imsi_local[i] & 0xF;
        if (nib > 9) return -1;
        out_buf[1 + di++] = (kal_uint8)('0' + nib);
    }
    /* odd digit count => drop the final padding F nibble handled by count:
       total nibbles = 1 + 8*2 = 17; if even (n==0) real digits = 16,
       else 15 -> cut trailing one */
    if (n == 1)
        di -= 1;
    out_buf[1 + di] = 0;
    out_buf[0] = ' ';   /* placeholder at buf, digits at buf+1 (fmt reads +1) */
    return 0;
}
