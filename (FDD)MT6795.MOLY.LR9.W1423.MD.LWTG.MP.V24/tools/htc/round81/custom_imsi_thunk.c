/*****************************************************************************
*  custom_imsi_thunk.c  —  R81 (EMM IMSI direct read — new data source)
*  Discovery: CEmmUSIMSrv instance is STATIC at 0xf319ca3c (from
*  emm_class_renew's ctor call table); get_imsi copies 9 bytes from
*  instance+14. EMM runs engaged on this build (app auth + data reg
*  polls), so the EMM layer holds the IMSI even though SMU's cache is
*  empty. Thunk now reads instance+14 DIRECTLY — no calls, no 'this'.
*  Keep prior sources as fallbacks. Arg-matrix removed (proven dead).
*****************************************************************************/
#include "kal_general_types.h"
#include "kal_public_api.h"

extern void       l4csmu_get_imsi(kal_uint8 *dst8);

#define EMM_USIM_INSTANCE 0xf319ca3c
#define EMM_IMSI_OFFSET   14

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

/* keep lrsp impl as a bonus source (harmless; never called so far) */
void htc_read_sim_lrsp_impl(kal_uint32 peer, kal_uint16 len,
                            const kal_uint8 *data, kal_uint8 flag)
{
    kal_int32 i, k, scan;
    if (data == 0 || len < 9) return;
    scan = (len < 40) ? (len - 8) : 32;
    for (i = 0; i <= scan; i++)
        if (imsi_like(data + i))
        {
            for (k = 0; k < 9; k++) my_imsi[k] = data[i + k];
            my_imsi_valid = 1;
            return;
        }
}

static kal_int32 cache_valid(kal_uint8 *c)
{
    kal_int32 i; kal_uint8 az = 1, af = 1;
    for (i = 0; i < 8; i++) { if (c[i]) az = 0; if (c[i] != 0xFF) af = 0; }
    if (az || af) return 0;
    if (((c[0] & 0xF0) >> 4) > 1) return 0;
    if ((c[0] & 0xF) == 0 || (c[0] & 0xF) > 9) return 0;
    return 1;
}

kal_int32 htc_cimi_read_imsi_thunk(kal_uint32 modem_id, kal_uint8 *out_buf)
{
    kal_uint8  cache[8];
    const kal_uint8 *src = 0;
    kal_int32  i, di;
    kal_uint8  nib;

    /* SOURCE 1 (new): EMM USIM instance +14 */
    {
        const volatile kal_uint8 *e = (const volatile kal_uint8 *)(EMM_USIM_INSTANCE + EMM_IMSI_OFFSET);
        /* imsi_like on volatile copy */
        kal_uint8 tmp[9];
        for (i = 0; i < 9; i++) tmp[i] = e[i];
        if (imsi_like(tmp))
            src = (const kal_uint8 *)tmp;
    }
    /* SOURCE 2: lrsp capture */
    if (src == 0 && my_imsi_valid)
        src = (const kal_uint8 *)my_imsi;
    /* SOURCE 3: SMU cache */
    if (src == 0)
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

/* try_fill retained for keep-alive of lrsp impl; no more requests */
static kal_uint16 status_calls = 0;
void htc_imsi_try_fill(void)
{
    {
        extern void htc_read_sim_lrsp_impl(kal_uint32, kal_uint16, const kal_uint8 *, kal_uint8);
        static volatile void *keep = (void *)htc_read_sim_lrsp_impl;
        (void)keep;
    }
    (void)++status_calls;
}
