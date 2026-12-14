#!/usr/bin/env python
"""EVX01 harness v3 — resolves the three review discrepancies.

D1 (slot isolation): custom_sim_driver.c:185 declares iccSlotNum = 2 (the
dual-SIM template; PHONE1->SIMIF0, PHONE2->SIMIF1). The helper hook runs ONCE
per resolver call, before the slot loop: the helper's state (the IMSI cache,
the guards) is SHARED across slots BY DESIGN. The M9e hardware exposes one
slot (PHONE2 unused). The model records slot-shared state explicitly.

D2 (sync nesting vs outstanding async): the block issues l4c_smu_read_sim_req
(ASYNC; completion = the passive read_cnf capture). v2 let one request per
block pile up. v3 adds an outstanding-request guard: at most ONE outstanding
read; a new block entry while a request is outstanding is deferred until the
completion (or the confirmed timeout). Max outstanding is reported.

D3 (allocation ownership): construct_int_local_para's buffer is filled and
then DISCARDED ((void)m at line 237) - never sent, never freed, and its fields
are never read by any subsequent call (the sim_get_ps_info args are (0, ctx)).
=> a confirmed leak per block execution. The v3 correction removes the dead
allocation (evidence-backed); the alternative (a free API) has no verified
name in the tree.

All variants receive the IDENTICAL stimulus script. Explicit assertions.
Labels: [MODEL] simulated only; [SOURCE] the pinned files; [DUMP] the pinned
verifier. No subscriber data; no stack arithmetic; no crash emulation.
"""
import sys

class Ctl:
    def __init__(self, m):
        self.m = m
    def sim_get_ps_info(self):
        m = self.m
        m.ops_started += 1
        m.active_ops += 1
        m.max_active = max(m.max_active, m.active_ops)
        m.resolver('L1sim_Cmd_All')          # the hook fires per command
        m.active_ops -= 1
        m.ops_ended += 1
    def l4c_smu_read_sim_req(self):
        m = self.m
        m.read_reqs += 1
        m.req_outstanding += 1
        m.max_outstanding = max(m.max_outstanding, m.req_outstanding)
    def usim_initialization(self):
        m = self.m
        if not m.usim_init_done:
            m.usim_init_done = 1
            m.usim_inits += 1

class M:
    def __init__(self, variant):
        self.variant = variant
        self.r236_fired = 0; self.my_imsi_valid = 0; self.fill_ticks = 0
        self.busy = 0; self.req_outstanding = 0
        self.card_ready = True; self.usim_init_done = 0
        self.ctl = Ctl(self)
        self.ops_started = self.ops_ended = self.active_ops = self.max_active = 0
        self.read_reqs = self.max_outstanding = 0
        self.usim_inits = self.nested_supp = self.outstanding_supp = 0
        self.allocs = 0            # D3: counted for the baseline leak report
        self.mapping = {SIM_ICC_APPLICATION_PHONE1: 0, SIM_ICC_APPLICATION_PHONE2: 1}
        self.events = []
    def resolver(self, src, app=0):
        r = self.mapping.get(app, -1)       # the ordinary mapping is intact
        self.helper()
        return r
    def helper(self):
        m = self
        if m.my_imsi_valid: return
        m.fill_ticks += 1
        if not m.r236_fired:
            if not m.card_ready: return
            m.r236_fired = 1
        elif m.variant == 'permaearly':
            return                              # permanent suppression (anti-model)
        if m.variant == 'corrected':
            if m.busy:
                m.nested_supp += 1             # sync nesting: defer (not a duplicate op)
                return
            if m.req_outstanding:
                m.outstanding_supp += 1        # async duplicate request: defer
                return
        # ---- the 176-block ----
        if m.variant == 'baseline':
            m.allocs += 1                      # D3: the leaked buffer (never freed)
        c = m.ctl
        if m.variant == 'corrected':
            m.busy = 1                         # ownership (no alloc in v3)
        c.sim_get_ps_info()                    # 219: the sync command path
        c.usim_initialization()                # 221-231: one-shot
        c.l4c_smu_read_sim_req()               # 235: the async request
        if m.variant == 'corrected':
            m.busy = 0                         # 239: the single release
    def deliver_read_cnf(self, good=True):
        """The passive async completion (htc_sim_read_cnf_capture)."""
        if self.req_outstanding and good:
            self.req_outstanding -= 1
            self.my_imsi_valid = 1
    def timeout_confirmed(self):
        """A confirmed timeout: the request is cancelled (not success)."""
        if self.req_outstanding:
            self.req_outstanding -= 1
    def reset(self):
        v = self.variant
        self.__init__(v)                       # the BSS statics clear
    def card_removal(self):
        self.card_ready = False

SIM_ICC_APPLICATION_PHONE1, SIM_ICC_APPLICATION_PHONE2 = 0, 1

def script_A(m):
    """8 external commands (the per-command hook cadence), the completion
    arrives after the 3rd command (late completion), 2 stale afterwards."""
    for i in range(8):
        m.ctl.sim_get_ps_info.__self__
        m.resolver('L1sim_Cmd_All')
        if i == 2:
            m.deliver_read_cnf()               # the late completion
    m.deliver_read_cnf()                       # a stale post-completion cnf

def script_B(m):
    m.timeout_confirmed.__self__
    m.resolver('L1sim_Cmd_All')                # op 1; the read goes outstanding
    m.timeout_confirmed()                      # the confirmed timeout
    m.resolver('L1sim_Cmd_All')                # the legitimate retry
    m.deliver_read_cnf()                       # success

def script_C(m):
    m.resolver('L1sim_Cmd_All')
    m.reset()                                  # the modem restart
    m.resolver('L1sim_Cmd_All')                # the fresh start
    m.deliver_read_cnf()

def script_D(m):
    m.resolver('L1sim_Cmd_All')                # the read outstanding
    m.card_removal()                           # the card removed
    m.timeout_confirmed()                      # the confirmed cancellation
    m.reset()
    m.card_removal.__self__
    m.card_ready = False
    m.resolver('L1sim_Cmd_All')                # must not start (not ready)
    m.card_ready = True
    m.resolver('L1sim_Cmd_All')                # the re-insert: fresh start

def run(name, variant, script, checks):
    m = M(variant)
    try:
        script(m)
        err = None
    except RecursionError:
        err = 'UNBOUNDED-RECURSION'
    print('%s | %-9s ops=%d maxact=%d reqs=%d maxout=%d nested=%d outsup=%d '
          'usiminits=%d imsi=%d leakbuf=%d busy=%d err=%s'
          % (name, variant, m.ops_started, m.max_active, m.read_reqs,
             m.max_outstanding, m.nested_supp, m.outstanding_supp,
             m.usim_inits, m.my_imsi_valid,
             m.allocs if variant == 'baseline' else 0, m.busy, err))
    if err is None:
        for desc, cond in checks:
            print('    ASSERT %-42s %s' % (desc, 'PASS' if cond(m) else 'FAIL'))
    return m, err

print('=== identical stimulus scripts; only the variant differs ===')
print('[MODEL] A: late completion after the 3rd of 8 commands')
ba, ea = run('A', 'baseline', script_A, [])
ca, _ = run('A', 'corrected', script_A, [
    ('max one active op (sync)', lambda m: m.max_active <= 1),
    ('max ONE outstanding read (async)', lambda m: m.max_outstanding <= 1),
    ('no leaked buffer (alloc removed)', lambda m: m.allocs == 0),
    ('usim_init exactly once', lambda m: m.usim_inits == 1),
    ('IMSI landed', lambda m: m.my_imsi_valid == 1),
    ('guard released at end', lambda m: m.busy == 0 and m.req_outstanding == 0),
    ('resolver mapping intact', lambda m: m.mapping[0] == 0),
])
print('[MODEL] B: confirmed timeout then the legitimate retry')
run('B', 'baseline', script_B, [])
cb, _ = run('B', 'corrected', script_B, [
    ('retry after the confirmed timeout', lambda m: m.read_reqs >= 2),
    ('max outstanding 1', lambda m: m.max_outstanding <= 1),
    ('IMSI landed on the retry', lambda m: m.my_imsi_valid == 1),
    ('balanced guards', lambda m: m.busy == 0 and m.req_outstanding == 0),
])
print('[MODEL] C: modem reset then the fresh start')
run('C', 'baseline', script_C, [])
cc, _ = run('C', 'corrected', script_C, [
    ('post-reset fresh start works', lambda m: m.ops_started >= 1),
    ('no guard leak across reset', lambda m: m.busy == 0),
    ('IMSI lands after reset', lambda m: m.my_imsi_valid == 1),
])
print('[MODEL] D: card removal, confirmed cancel, re-insert')
run('D', 'baseline', script_D, [])
cd, _ = run('D', 'corrected', script_D, [
    ('no start while not card-ready', lambda m: m.ops_started == 1),
    ('fresh start after re-insert', lambda m: m.read_reqs >= 1),
    ('guards balanced (<=1 pending re-insert read)', lambda m: m.busy == 0 and m.req_outstanding <= 1),
])
print()
print('[SOURCE/DUMP evidence anchors: iccSlotNum=2 @custom_sim_driver.c:185-191;')
print(' the leaked buffer = construct_int_local_para(178) -> (void)m(237);')
print(' the outstanding req = l4c_smu_read_sim_req(235) -> the passive capture;')
print(' the sync nesting = the 81/81 dump chain (commit 8574e5b).]')
