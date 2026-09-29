/*****************************************************************************
*  custom_imsi_thunk.c  —  R76 (LINE-ENCODED DIAGNOSTIC)
*  r75b status: CIMI fired, no crash, still error => lrsp ran but did
*  not find an imsi-like pattern (or msg null). This build encodes the
*  diagnostic INTO THE ASSERT LINE NUMBER (visible via /proc/ccci_ex_info
*  as custom_imsi_thunk.c, LINE):
*    L~88 : lrsp called with msg != NULL, pattern NOT found in 32B
*    L~93 : lrsp called, msg == NULL
*    L~113: CIMI thunk found valid my_imsi (SUCCESS PATH - if you see
*           this line something else is wrong)
*  Assert fires ONCE per state change (latched), MD resets, next boot
*  the OTHER condition may report. Read line from ccci_ex_info.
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

static volatile kal_uint8 my_imsi[9] = {0,0,0,0,0,0,0,0,0};
static volatile kal_uint8 my_imsi_valid = 0;

static kal_int32 imsi_like(const kal_uint8 *p)
{
    kal_int32 i, good = 0, bad = 0;
    if (((p[0] >> 4) & 1) > 1) return 0;
    if ((p[0] & 0xF) < 1 || (p[0] & 0xF) > 9) return 0;
    for (i = 1; i < 9; i++)
    {
        if (((p[i] >> 4) & 0xF) > 9) bad++; else good++;
        if ((p[i] & 0xF) > 9) bad++; else good++;
    }
    return (bad <= 1 && good >= 15);
}

void htc_read_sim_lrsp_impl(void *msg)
{
    const kal_uint8 *p = (const kal_uint8 *)msg;
    kal_int32 i, k;

    if (p == 0)
    {
        ASSERT(0);                    /* LINE A: msg == NULL */
        return;
    }

    for (i = 0; i < 32; i++)
    {
        if (imsi_like(p + i))
        {
            for (k = 0; k < 9; k++)
                my_imsi[k] = p[i + k];
            my_imsi_valid = 1;
            return;
        }
    }
    ASSERT(0);                        /* LINE B: no pattern in 32B */
}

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
    {
        extern void htc_read_sim_lrsp_impl(void *);
        static volatile void *keep = (void *)htc_read_sim_lrsp_impl;
        (void)keep;
    }
    if (my_imsi_valid)
        return;
    if ((++status_calls & 0x1F) != 0)
        return;
    l4csmu_get_imsi(cache);
    if (cache_valid(cache))
        return;
    if (fill_attempts > 50)
        return;
    fill_attempts++;
    l4c_smu_read_sim_req(0, 23, 0, 9, imsi_path, 0);
}

kal_int32 htc_cimi_read_imsi_thunk(kal_uint32 modem_id, kal_uint8 *out_buf)
{
    kal_uint8  cache[8];
    kal_int32  i, di;
    kal_uint8  nib;
    const kal_uint8 *src = 0;

    if (my_imsi_valid)
        src = (const kal_uint8 *)my_imsi;
    else
    {
        l4csmu_get_imsi(cache);
        if (cache_valid(cache))
            src = cache;
    }
    if (src == 0)
        return -1;

    di = 0;
    nib = src[0] & 0xF;
    if (nib >= 1 && nib <= 9)
        out_buf[1 + di++] = (kal_uint8)('0' + nib);
    for (i = 1; i < 9 && di < 17; i++)
    {
        nib = (src[i] >> 4) & 0xF;
        if (nib > 9) break;
        out_buf[1 + di++] = (kal_uint8)('0' + nib);
        nib = src[i] & 0xF;
        if (nib > 9) break;
        out_buf[1 + di++] = (kal_uint8)('0' + nib);
    }
    out_buf[1 + di] = 0;
    out_buf[0] = ' ';
    return 0;
}
