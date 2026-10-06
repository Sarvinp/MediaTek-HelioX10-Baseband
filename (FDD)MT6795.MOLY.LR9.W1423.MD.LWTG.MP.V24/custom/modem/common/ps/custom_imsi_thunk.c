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
    /* R114: dump first 12 bytes of the response para (one boot per
       12 bytes via kal_assert_fail_dump ex1/ex2/ex3). Sequence
       counter picks which 12-byte window to report. */
    {
        static volatile kal_uint8 r114_seq = 0;
        kal_uint32 ex1 = 0, ex2 = 0, ex3 = 0;
        const volatile kal_uint8 *p = (const volatile kal_uint8 *)data;
        /* R121: RAM-range guard — some cnf deliveries pass IO-range
           ptrs (e.g. 0x4000115); deref aborts. Skip those silently. */
        if ((kal_uint32)data < 0x100c || (kal_uint32)data >= 0x800000) return;
        /* R117: header window = 12 bytes BEFORE data (local_para
           header incl. result field). */
        p = p - 12;
        kal_uint32 base = (kal_uint32)r114_seq * 12;
        kal_uint8 k;
        for (k = 0; k < 12; k++) {
            kal_uint32 byte = (base + k < 64) ? p[base + k] : 0xEE;
            if (k < 4) ex1 |= byte << (24 - k * 8);
            else if (k < 8) ex2 |= byte << (24 - (k - 4) * 8);
            else ex3 |= byte << (24 - (k - 8) * 8);
        }
        r114_seq++;
        if (r114_seq > 5) r114_seq = 5;   /* stop advancing; keep
            dumping last window until reset */
        {
            
            kal_assert_fail_dump("R114_DUMP", "custom_imsi_thunk.c", 0x1144, ex1, ex2, ex3, 0);
        }
    }
    kal_int32 i, k, scan;
    static volatile kal_uint8 fired = 0;
    if (data == 0 || len < 9)
    {
        if (!fired) { fired = 1; kal_assert_fail_line("R114_OUT", "custom_imsi_thunk.c", 0x1100); }  /* no data */
        return;
    }
    scan = (len < 40) ? (len - 8) : 32;
    for (i = 0; i <= scan; i++)
        if (imsi_like(data + i))
        {
            for (k = 0; k < 9; k++) my_imsi[k] = data[i + k];
            my_imsi_valid = 1;
            if (!fired) { fired = 1; kal_assert_fail_line("R114_OUT", "custom_imsi_thunk.c", 0x1143); }  /* MATCHED */
            return;
        }
    if (!fired) { fired = 1; kal_assert_fail_line("R114_OUT", "custom_imsi_thunk.c", 0x1142); }  /* data, no match */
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
extern void *construct_int_local_para(kal_uint16, kal_uint32, const kal_char *, kal_uint32);
extern void phb_send_ilm(kal_uint8, kal_uint16, void *, kal_uint8);
extern void l4c_send_msg_to_sim(kal_uint16 msg_id, void *msg, kal_uint8 flag);
void htc_phb_resume(void);
__attribute__((naked)) void htc_phb_resume(void) { __asm volatile("bx lr"); }
void htc_cnf_entry_stub(void);
extern void kal_assert_fail_line(char* expr, char* file, kal_uint32 line);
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
    if (my_imsi_valid) return;
    if (++fill_ticks < 60) return;    /* once ~6min: single-shot */
    {
        kal_uint8 *m;
        if (fill_ticks > 61) return;  /* fire exactly once */
        m = (kal_uint8 *)construct_int_local_para(20, 1,
             0xF700009c, 0xf32abc98);
        if (!m) return;
        m[4] = 0x07; m[5] = 0x6f;          /* file_id 0x6F07 LE */
        m[6] = 0; m[7] = 0;                /* index 0 */
        m[8] = 9;  m[9] = 0;               /* size 9 */
        m[10] = 0;
        m[11] = 0x3f; m[12] = 0x00;        /* path 3F00 7F20 */
        m[13] = 0x7f; m[14] = 0x20;
        m[15] = 0;   m[16] = 0;
        /* R111: use the driver's OWN index for 6F07 (usim_ef_info
           entry 14) over the SAFE tested request path */
        /* R124: STEP 1 - establish file-info context by calling the
           DEAD legacy fn sim_get_ps_info (0 BL/0 ptr refs in build).
           STEP 2 - then the index-15 read has context. */
        {
            extern void sim_get_ps_info(kal_uint32 a, kal_uint32 b);
            sim_get_ps_info(0, 0);
        }
        {
            /* R128: resurrect dead usim_initialization FIRST */
            {
                static volatile kal_uint8 usim_init_done = 0;
                if (!usim_init_done) {
                    extern void usim_initialization(kal_uint32, kal_uint32);
                    usim_init_done = 1;
                    usim_initialization(0, 0);
                }
            }
            static kal_uint16 r122_path[4] = {0x7f20, 0x6f07, 0, 0};
            static kal_uint8  r122_para[16];
            l4c_smu_read_sim_req(0, 15, r122_para, 16, r122_path, 0);
        }
        (void)m;
    }
}


/* ---- R112 observability: one-shot asserts (dmesg markers) ----
   M1: capture invoked. M2: scan matched.
   kal_assert signature per kal_public_api.h usage in tree. */
static volatile kal_uint8 r112_m1_fired = 0;
static volatile kal_uint8 r112_m2_fired = 0;
void htc_sim_read_cnf_capture(void *msg);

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
    /* R105: defensive — only touch plausible RAM pointers */
    if ((kal_uint32)msg <= 0x1000 || (kal_uint32)msg >= 0x800000) return;
    if (!r112_m1_fired) {
        r112_m1_fired = 1;
        kal_assert_fail_line("R112M1_CAPTURE_RAN", "custom_imsi_thunk.c", 0x1111);   /* M1 */
    }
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
        if (!r112_m2_fired) {
            r112_m2_fired = 1;
            kal_assert_fail_line("R112M2_IMSI_MATCHED", "custom_imsi_thunk.c", 0x1122);   /* M2 */
        }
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
        "push {r4, r5, lr}       \n"   /* replay b530 */
        "sub  sp, #20            \n"   /* replay b085 */
        "b    .+2+2              \n"   /* placeholder; patched at pack */
    );
}

/* ---- R98: PHB-side capture (phb_IO_sim_read_cnf gets para in r1) ---- */
void htc_phb_cnf_capture(void *para)
{
    const kal_uint8 *p;
    if ((kal_uint32)para <= 0x1000 || (kal_uint32)para >= 0x800000) return;
    {
        const volatile kal_uint16 *fi = (const kal_uint16 *)((const kal_uint8 *)para + 8);
        if (obs_n < 10) obs_idx[obs_n++] = *fi;
    }
    if (my_imsi_valid) return;
    p = scan_for_imsi((const kal_uint8 *)para, 96);
    if (p) {
        int n = (p[0] >> 4);
        my_imsi[0] = p[0];
        { int q; for (q=0;q<n;q++) my_imsi[1+q]=p[1+q]; }
        my_imsi_valid = 1;
    }
}

__attribute__((naked))
void htc_phb_entry_stub(void)
{
    __asm volatile(
        "push {r0, r1, r2, r3, lr}\n"
        "mov  r0, r1\n"  /* para is r1 */
        "bl   htc_phb_cnf_capture\n"
        "pop  {r0, r1, r2, r3, lr}\n"
        "stmdb sp!, {r4, r5, r6, r7, r8, r9, sl, fp, lr}\n"  /* replay e92d 4ff0 */
        "mov  r8, r0\n"  /* replay 4680 */
        "sub  sp, #36\n"  /* replay b089 */
        "b    htc_phb_resume\n"  /* patched at pack to 0x40f09c */
        "bkpt 0\n"
    );
}

/* ---- R100: pointer-hijack stub for phb_IO_sim_read_cnf ----
   Installed by rewriting the veneer pointer @0x40fae0.
   Original function left INTACT; we capture then tail-jump. */
__attribute__((naked))
void htc_phb_ptr_stub(void)
{
    __asm volatile(
        "push {r0, r1, r2, r3, lr}\n"
        "mov  r0, r1\n"
        "bl   htc_phb_cnf_capture\n"
        "pop  {r0, r1, r2, r3, lr}\n"
        "b.w  htc_phb_real\n"
        "bkpt 0\n"
    );
}
__attribute__((naked)) void htc_phb_real(void) { __asm volatile("bx lr\n"); }
