/*****************************************************************************
*  custom_imsi_thunk.c  —  R79/80 (ARG-MATRIX build)
*  Brute-force l4c_smu_read_sim_req argument combos; the r78 oracle
*  (assert if lrsp called) tells us which combo GENERATES a response.
*  Combos (rotated one per boot via a counter persisted in the image —
*  simpler: combo index encoded in this build = K; flash cycle covers):
*    0: (0, 23, 0, 9, path4, 0)      [tried r72-78]
*    1: (0, 23, 0, 9, NULL, 0)
*    2: (0, 23, 0, 9, path4, 1)
*    3: (1, 23, 0, 9, path4, 0)
*    4: (0, 23, 0, 9, path2, 0)      path = 3F00 only
*    5: (0, 22, 0, 9, path4, 0)      file idx 22 = 6F05 LP? control
*  This build tries combo 0 FIRST then auto-advances each 64th call:
*  cycles through all 6 combos per boot. lrsp assert = combo found!
*****************************************************************************/
#include "kal_general_types.h"
#include "kal_public_api.h"

extern kal_int32  l4c_smu_read_sim_req(kal_uint8 src_id, kal_uint16 file_idx,
                                       kal_uint16 para, kal_uint16 length,
                                       kal_uint8 *path, kal_uint8 access_id);
extern void       l4csmu_get_imsi(kal_uint8 *dst8);

static kal_uint8 path_full[4] = {0x3F, 0x00, 0x7F, 0xFF};
static kal_uint8 path_root[2] = {0x3F, 0x00};

static kal_uint8  fill_attempts = 0;
static kal_uint16 status_calls = 0;
static kal_uint8  combo = 0;

static volatile kal_uint8 my_imsi[9] = {0,0,0,0,0,0,0,0,0};
static volatile kal_uint8 my_imsi_valid = 0;
static kal_uint8  diag_done = 0;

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

void htc_read_sim_lrsp_impl(kal_uint32 peer, kal_uint16 len,
                            const kal_uint8 *data, kal_uint8 flag)
{
    kal_int32 i, k, scan;
    if (data == 0 || len < 9)
    {
        if (!diag_done) { diag_done = 1; ASSERT(0); }   /* A/B */
        return;
    }
    scan = (len < 40) ? (len - 8) : 32;
    for (i = 0; i <= scan; i++)
    {
        if (imsi_like(data + i))
        {
            for (k = 0; k < 9; k++)
                my_imsi[k] = data[i + k];
            my_imsi_valid = 1;
            return;
        }
    }
    if (!diag_done) { diag_done = 1; ASSERT(0); }       /* C */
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

static void fire_combo(void)
{
    switch (combo)
    {
        case 0: l4c_smu_read_sim_req(0, 23, 0, 9, path_full, 0); break;
        case 1: l4c_smu_read_sim_req(0, 23, 0, 9, 0, 0);        break;
        case 2: l4c_smu_read_sim_req(0, 23, 0, 9, path_full, 1); break;
        case 3: l4c_smu_read_sim_req(1, 23, 0, 9, path_full, 0); break;
        case 4: l4c_smu_read_sim_req(0, 23, 0, 9, path_root, 0); break;
        default: l4c_smu_read_sim_req(0, 22, 0, 9, path_full, 0); break;
    }
}

void htc_imsi_try_fill(void)
{
    kal_uint8 cache[8];
    {
        extern void htc_read_sim_lrsp_impl(kal_uint32, kal_uint16, const kal_uint8 *, kal_uint8);
        static volatile void *keep = (void *)htc_read_sim_lrsp_impl;
        (void)keep;
    }
    if (my_imsi_valid)
        return;
    if ((++status_calls & 0x3F) != 0)   /* every 64th call */
        return;
    l4csmu_get_imsi(cache);
    if (cache_valid(cache))
        return;
    if (fill_attempts >= 48)
        return;
    fire_combo();
    fill_attempts++;
    combo = (combo + 1) % 6;            /* rotate each fire */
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
