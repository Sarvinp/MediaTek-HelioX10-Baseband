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
/* R95 observatory: record file_idx (cnf msg+8) of passing read-cnfs */
static volatile kal_uint16 obs_idx[10] = {0};
static volatile kal_uint8  obs_n = 0;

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

void htc_sim_read_cnf_capture(void *msg);   /* fwd: defined below */
extern void l4c_smu_read_sim_req(kal_uint32, kal_uint16, const kal_uint8 *, kal_uint16, const kal_uint16 *, kal_uint8);

/* ---- re-armed request (R73 shape) ---- */
static kal_uint32 fill_ticks = 0;
void htc_imsi_try_fill(void)
{
    {
        /* keep-alive anchors (gc-sections) */
        extern void htc_read_sim_lrsp_impl(kal_uint32, kal_uint16, const kal_uint8 *, kal_uint8);
        static volatile void *k1 = (void *)htc_read_sim_lrsp_impl;
        static volatile void *k2 = (void *)htc_sim_read_cnf_capture;
        (void)k1; (void)k2;
    }
    if (++fill_ticks < 6 || my_imsi_valid) return;   /* ~every min-6 */
    fill_ticks = 0;
    {
        static kal_uint16 probe_idx = 0;
        l4c_smu_read_sim_req(0 /*MOD_L4C*/, probe_idx,
                             0, 0, 0, 0);
        if (++probe_idx > 39) probe_idx = 0;   /* R95: sweep 0..39 */
    }
}

/* ---- capture: called with r0 = read cnf msg (ilm) ---- */
static const kal_uint8 *scan_for_imsi(const kal_uint8 *m, int len)
{
    /* IMSI EF layout: byte0 = parity/length (len<<4 | 0x9), then
       digit nibbles, high-first, digits 0-9 only, first digit in
       low nibble of byte1. Accept 8..9 data bytes. */
    int i, j;
    for (i = 4; i + 9 <= len; i++) {
        kal_uint8 b0 = m[i];
        if ((b0 >> 4) < 8 || (b0 >> 4) > 9) continue;   /* 8/9 bytes */
        if ((b0 & 0xF) != 0x9) continue;                /* parity 1001 */
        int n = (b0 >> 4), ok = 1, dig = 1;
        for (j = 1; j <= n; j++) {
            kal_uint8 lo = m[i+j] & 0xF, hi = (m[i+j] >> 4) & 0xF;
            if (lo > 9) { ok = 0; break; }
            if (dig < (n*2+1)) { if (hi > 9) { ok = 0; break; } dig += 2; }
        }
        if (ok) return m + i;
    }
    return 0;
}

void htc_sim_read_cnf_capture(void *msg)
{
    const kal_uint8 *p;
    {
        const volatile kal_uint16 *fi = (const kal_uint16 *)((const kal_uint8 *)msg + 8);
        if (obs_n < 10) obs_idx[obs_n++] = *fi;
    }
    if (my_imsi_valid) return;
    p = scan_for_imsi((const kal_uint8 *)msg, 96);
    if (p) {
        int n = (p[0] >> 4);
        my_imsi[0] = p[0];
        { int q; for (q=0;q<n;q++) my_imsi[1+q]=p[1+q]; }
        my_imsi_valid = 1;
    }
}

/* ---- entry trampoline for smu_sim_read_cnf_handler @0x3d0954 ----
   Replaced bytes: push {r4,r5,lr} (b530) ; sub sp,#20 (b085)
   Stub: save r0-r3 (msg may be r0; args cheap), call capture(r0),
   restore, replay the two replaced instructions, jump back +4. */
__attribute__((naked))
void htc_cnf_entry_stub(void)
{
    __asm volatile(
        "push {r0-r3, lr}        \n"
        "bl   htc_sim_read_cnf_capture \n"   /* r0 already msg */
        "pop  {r0-r3, lr}        \n"
        "push {r4, r5, lr}       \n"   /* replay b530 */
        "sub  sp, #20            \n"   /* replay b085 */
        "b    .+2+2              \n"   /* placeholder; patched at pack */
        "bkpt 0                  \n"
    );
}
