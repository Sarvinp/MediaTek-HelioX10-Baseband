/*****************************************************************************
*  custom_imsi_thunk.c  —  R74b (ASSERT-ONCE DIAGNOSTIC)
*  Purpose: prove whether htc_imsi_try_fill() actually executes and
*  issues the read request. On the FIRST issued request we deliberately
*  ASSERT — /proc/ccci_ex_info will record custom_imsi_thunk.c + line,
*  visible from the AP. A static latch + MD restart clears RAM state,
*  so the assert fires once per MD boot (tolerable: one reset, then the
*  modem continues; if the hook is COLD, no assert ever appears and
*  fork (b) is proven instead).
*****************************************************************************/
#include "kal_general_types.h"
#include "kal_public_api.h"

extern kal_int32  l4c_smu_read_sim_req(kal_uint8 src_id, kal_uint16 file_idx,
                                       kal_uint16 para, kal_uint16 length,
                                       kal_uint8 *path, kal_uint8 access_id);
extern void       l4csmu_get_imsi(kal_uint8 *dst8);

static kal_uint8 imsi_path[4] = {0x3F, 0x00, 0x7F, 0xFF};
static kal_uint8  fill_attempts = 0;
static kal_uint16 status_calls = 0;

static kal_int32 cache_valid(kal_uint8 *cache)
{
    kal_int32 i;
    kal_uint8 allz = 1, allf = 1;
    for (i = 0; i < 8; i++)
    {
        if (cache[i] != 0x00) allz = 0;
        if (cache[i] != 0xFF) allf = 0;
    }
    if (allz || allf) return 0;
    if (((cache[0] & 0xF0) >> 4) > 1) return 0;
    if ((cache[0] & 0x0F) == 0 || (cache[0] & 0x0F) > 9) return 0;
    return 1;
}

void htc_imsi_try_fill(void)
{
    kal_uint8 cache[8];
    if ((++status_calls & 0x3FF) != 0)   /* every 1024th call: slow the loop */
        return;
    l4csmu_get_imsi(cache);
    if (cache_valid(cache))
        return;
    if (fill_attempts > 0)               /* assert once, then behave */
        return;
    fill_attempts++;
    /* DIAGNOSTIC ASSERT: hook ran + about to issue request */
    ASSERT(fill_attempts == 2);
    l4c_smu_read_sim_req(0, 23, 0, 9, imsi_path, 0);
}

kal_int32 htc_cimi_read_imsi_thunk(kal_uint32 modem_id, kal_uint8 *out_buf)
{
    kal_uint8  cache[8];
    kal_int32  i, di;
    kal_uint8  nib;

    l4csmu_get_imsi(cache);
    if (!cache_valid(cache))
        return -1;

    di = 0;
    nib = cache[0] & 0xF;
    if (nib >= 1 && nib <= 9)
        out_buf[1 + di++] = (kal_uint8)('0' + nib);
    for (i = 1; i < 8 && di < 17; i++)
    {
        nib = (cache[i] >> 4) & 0xF;
        if (nib > 9) break;
        out_buf[1 + di++] = (kal_uint8)('0' + nib);
        nib = cache[i] & 0xF;
        if (nib > 9) break;
        out_buf[1 + di++] = (kal_uint8)('0' + nib);
    }
    out_buf[1 + di] = 0;
    out_buf[0] = ' ';
    return 0;
}
