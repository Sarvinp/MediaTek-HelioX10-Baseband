/*****************************************************************************
*  custom_imsi_thunk.c  —  R72 version
*  Strategy: on each AT+CIMI, first try the SMU cache (ungated path runs
*  before us in r71 config... in r72 we re-hook the thunk). If empty,
*  ISSUE an async l4c_smu_read_sim_req for EF_IMSI (file_idx 23) so the
*  SMU machinery reads the card through the WORKING restricted-access
*  engine; its completion (l4c_smU read cnf) should populate the SMU
*  context/cache. The framework retries CIMI every few seconds when it
*  errors — the retry then reads a filled cache.
*
*  Args (call-compatible with l4c_smu_get_imsi_req site):
*    r0 = modem id, r1 = out buffer (ASCII digits, >=20 bytes)
*  Returns 0 on success with digits written.
*****************************************************************************/
#include "kal_general_types.h"

extern kal_int32  l4c_smu_read_sim_req(kal_uint8 src_id, kal_uint16 file_idx,
                                       kal_uint16 para, kal_uint16 length,
                                       kal_uint8 *path, kal_uint8 access_id);
extern void       l4csmu_get_imsi(kal_uint8 *dst8);

/* path for USIM EF under ADF: 3F00 + 7FFF (ADF_USIM) — read_sim uses
   file_idx internally for the final select; path prefix for parents. */
static kal_uint8 imsi_path[4] = {0x3F, 0x00, 0x7F, 0xFF};

/* one-shot latch: issue the read request only once per boot */
static kal_uint8 fill_issued = 0;

kal_int32 htc_cimi_read_imsi_thunk(kal_uint32 modem_id, kal_uint8 *out_buf)
{
    kal_uint8  cache[8];
    kal_int32  i, n_digits;
    kal_uint8  nib;

    l4csmu_get_imsi(cache);   /* memcpy from SMU cache */

    /* valid IMSI raw: first byte low nibble 1..9, not all-zero/F */
    n_digits = 0;
    if ((cache[0] & 0xF0) != 0xF0 || (cache[0] & 0x0F) > 0)
    {
        /* looks populated: decode 8 bytes -> up to 16 digits */
        kal_uint8 digits[17];
        kal_int32 di = 0;
        nib = cache[0] & 0xF;
        if (nib >= 1 && nib <= 9)
            digits[di++] = (kal_uint8)('0' + nib);
        for (i = 1; i < 8 && di < 16; i++)
        {
            nib = (cache[i] >> 4) & 0xF;
            if (nib > 9) break;
            digits[di++] = (kal_uint8)('0' + nib);
            nib = cache[i] & 0xF;
            if (nib > 9) break;
            digits[di++] = (kal_uint8)('0' + nib);
        }
        digits[di] = 0;
        n_digits = di;
        if (n_digits >= 15)
        {
            for (i = 0; i <= n_digits; i++)
                out_buf[1 + i] = digits[i];
            out_buf[0] = ' ';
            return 0;
        }
    }

    /* cache empty/invalid: fire the fill request once */
    if (fill_issued == 0)
    {
        fill_issued = 1;
        l4c_smu_read_sim_req((kal_uint8)modem_id, 23 /*EF_IMSI idx*/,
                             0 /*para*/, 9 /*len*/, imsi_path, 0);
    }
    return -1;   /* framework will retry CIMI; next time cache may be full */
}
