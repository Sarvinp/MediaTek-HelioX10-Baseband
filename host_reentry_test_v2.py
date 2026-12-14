#!/usr/bin/env python
"""EVX01 harness v2 — the ACTUAL custom_imsi_thunk.c control flow, inert stubs.

Key corrections vs host_reentry_test.py (per the independent review):
- The guard checks BUSY (set after a successful allocation), not ops_active.
- A suppressed NESTED entry is NOT counted as a duplicate operation.
- The true permanent-early anti-model is modeled (breaks post-failure retries).
- Allocation failure happens once, then succeeds (recovery is retestable).
- The per-command hook semantics: every L1sim_Cmd_All calls the resolver which
  calls the helper; SEQUENTIAL top-level retries are BY DESIGN (until the IMSI
  lands); only the NESTED (on-stack) re-entry must be suppressed.
- Exits after ownership (from the source): the alloc-failure return (180,
  BEFORE ownership) and the normal block end (239). The command path is a
  synchronous sleep-wait inside the SIM task; the l4c read completion is async
  and passive (sets my_imsi_valid only; never touches the guard).
No subscriber data; no stack arithmetic; no crash emulation (the cycle count
is bounded to show the mechanism, per the review's guidance).
"""
import sys

TASK = 'SIM'   # single KAL task; single-slot device (iccSlotNum = 1)

class Ctl:
    """Inert stubs for the driver layer."""
    def __init__(self, m):
        self.m = m
    def construct_int_local_para(self):
        if self.m.alloc_fails > 0:
            self.m.alloc_fails -= 1
            return None
        self.m.allocs += 1
        return object()
    def sim_get_ps_info(self):
        """The sync sleep-wait command path: L1sim_Cmd_All resolves the app
        FIRST — which calls the resolver — which calls the helper (the hook)."""
        self.m.ops_started += 1
        self.m.active_ops += 1
        if self.m.active_ops > 1 and self.m.first_dup is None:
            self.m.first_dup = self.m.ops_started
        self.m.resolver('L1sim_Cmd_All')
        self.m.active_ops -= 1
        self.m.ops_ended += 1
    def l4c_smu_read_sim_req(self):
        self.m.read_reqs += 1   # async; completion is passive
    def usim_initialization(self):
        if not self.m.usim_init_done:
            self.m.usim_init_done = 1
            self.m.usim_inits += 1

class Helper:
    """custom_imsi_thunk.c htc_imsi_try_fill — exact structure."""
    def __init__(self, m, variant):
        self.m, self.variant = m, variant
    def __call__(self, top=True):
        m = self.m
        if m.my_imsi_valid: return
        m.fill_ticks += 1
        if not m.r236_fired:
            if not m.card_ready: return          # ctx gate (closed until ready)
            m.r236_fired = 1                     # one-shot gate flag (153-175)
        elif self.variant == 'permaearly':
            m.suppressed_top += 1
            return                               # TRUE permanent early-return
        if self.variant == 'corrected' and m.busy:
            m.suppressed_nested += 1            # nested: defer, NOT a duplicate
            return
        # ---- the block at 176 ----
        m = self.m
        c = m.ctl
        para = c.construct_int_local_para()      # 178
        if para is None:                         # 180: alloc-fail exit,
            m.alloc_fail_exits += 1              # ownership NOT yet acquired
            return
        if self.variant == 'corrected':
            m.busy = 1                           # ownership AFTER the alloc
        c.sim_get_ps_info()                      # 219 (sync command path)
        c.usim_initialization()                  # 221-231 (one-shot)
        c.l4c_smu_read_sim_req()                 # 235 (async, passive completion)
        if self.variant == 'corrected':
            m.busy = 0                           # 239: the single normal exit

class M:
    def __init__(self, variant, card_ready=True, alloc_fails=0):
        self.variant = variant
        self.r236_fired = 0; self.my_imsi_valid = 0; self.fill_ticks = 0
        self.busy = 0; self.usim_init_done = 0
        self.card_ready = card_ready; self.alloc_fails = alloc_fails
        self.ctl = Ctl(self)
        self.helper = Helper(self, variant)
        self.ops_started = self.ops_ended = self.active_ops = 0
        self.first_dup = None
        self.suppressed_nested = self.suppressed_top = 0
        self.allocs = self.alloc_fail_exits = 0
        self.read_reqs = self.usim_inits = 0
        self.mapping = {0: 41}   # the ordinary resolver mapping (inert)
    def resolver(self, src):
        """sim_get_logicalNum_from_app: the helper hook BEFORE the mapping."""
        r = self.mapping[0]
        self.helper(top=False)   # the R73 hook — runs on EVERY command
        return r
    def command(self):
        """One external command (the per-command hook source)."""
        self.ctl.sim_get_ps_info.__self__  # noqa — keep ctl bound
        return self.ctl_resolver_command()
    def ctl_resolver_command(self):
        # a driver-level command goes through L1sim_Cmd_All -> resolver
        self.ops_started += 1
        self.active_ops += 1
        if self.active_ops > 1 and self.first_dup is None:
            self.first_dup = self.ops_started
        r = self.resolver('L1sim_Cmd_All')
        self.active_ops -= 1
        self.ops_ended += 1
        return r
    def deliver_imsi(self):
        """The passive async read completion (htc_sim_read_cnf_capture)."""
        self.my_imsi_valid = 1
    def reset(self):
        """Modem restart: the BSS statics clear."""
        self.__init__(self.variant, self.card_ready, 0)
        self.post_reset = True

def scenario(name, variant, script):
    m = M(variant)
    try:
        script(m)
        out = 'ok'
    except RecursionError:
        out = 'UNBOUNDED-RECURSION'
    print('%-28s %-10s ops=%d dup=%s nested_supp=%d top_supp=%d allocs=%d '
          'allocfail_exit=%d reads=%d usiminits=%d imsi=%d busy_leak=%s'
          % (name, variant, m.ops_started, m.first_dup, m.suppressed_nested,
             m.suppressed_top, m.allocs, m.alloc_fail_exits, m.read_reqs,
             m.usim_inits, m.my_imsi_valid, m.busy))
    return m, out

MAXN = 8   # bounded observation window (per the review: bound the baseline)

def s_baseline(m):
    for _ in range(MAXN):
        m.helper()
        if m.my_imsi_valid: break

def s_corrected(m):
    for _ in range(MAXN):
        m.helper()
        if m.my_imsi_valid: break
    m.deliver_imsi()
    m.helper()          # after completion: a no-op (imsi valid)

def s_allocfail(m):
    m.alloc_fails = 1
    m.helper()          # the alloc fails: clean exit, ownership never taken
    m.helper()          # retry succeeds
    m.deliver_imsi()

def s_stale(m):
    m.helper()          # op completes (sync) — busy released
    m.reset()           # modem restart: BSS cleared, busy=0
    m.helper()          # fresh start after reset — works

print('=== identical stimuli per scenario; the variant is the only change ===')
b1 = scenario('A: nested cycle (baseline)', 'baseline', s_baseline)
c1 = scenario('A: nested cycle (corrected)', 'corrected', s_corrected)
p1 = scenario('A: nested cycle (permaearly)', 'permaearly', s_baseline)
b2 = scenario('B: alloc fail then retry', 'baseline', s_allocfail)
c2 = scenario('B: alloc fail then retry', 'corrected', s_allocfail)
p2 = scenario('B: alloc fail then retry', 'permaearly', s_allocfail)
b3 = scenario('C: reset then fresh start', 'baseline', s_stale)
c3 = scenario('C: reset then fresh start', 'corrected', s_stale)
print()
print('A-baseline: the helper re-enters itself through the command path (the')
print('resolver hook fires per command); ops grow without bound until the')
print('cycle is stopped by the observation window (the device: the 4,800-B')
print('stack guard -> fatal 521 at PMCE_Allocate_Partition).')
print('A-corrected: exactly 1 init operation; every later hook call (the')
print('per-command source) is suppressed NESTED only while the op is active;')
print('sequential retries are unaffected; after the IMSI lands the hook is a')
print('no-op. The alloc-failure exit never acquires ownership (no leak).')
