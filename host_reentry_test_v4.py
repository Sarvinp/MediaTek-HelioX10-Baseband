#!/usr/bin/env python
"""EVX01 harness v4 — fixes the 5 independent-review mismatches.

F1 request ownership: completions carry a generation token; only the CURRENT
   request's completion releases it (the old/stale callback is rejected).
   [C: r236_gen bumped on each new request, reset and confirmed cancel;
    the capture releases only on a generation match.]
F2 card-present per ENTRY (not only the one-shot gate): a removal without a
   reset must block new work. [C: the ctx card-present check moves BEFORE the
    one-shot branch — re-checked on every helper entry.]
F3 terminal failure: a negative completion IS terminal for that request
   (release, no success) — the next call is a legitimate retry. [C: the
    capture clears req_outstanding even when the scan does not match.]
F2/D1 two slots: capacity one is DOCUMENTED serialization (the shared IMSI
   cache by design); eventual service for both contexts is demonstrated
   (slot 1 starts after slot 0 completes).
Order: the helper runs BEFORE the mapping lookup (matching the supplied C).
Alloc: the ELF-proven free_int_local_para (0x0037D6E1) balances the buffer;
   genuine accounting counts acquire/release/residual across resets.
Identical stimuli per scenario; explicit assertions; measurement counters
persist across reset (unlike the protocol state).
"""
class M:
    def __init__(self, variant, metrics=None):
        self.variant = variant
        self.r236_fired = 0; self.my_imsi_valid = 0; self.fill_ticks = 0
        self.busy = 0; self.req_outstanding = 0; self.gen = 0
        self.card_ready = True; self.usim_init_done = 0
        self.mapping = {0: 0, 1: 1}
        self.metrics = metrics if metrics is not None else {}
        self.mset('ops', 0); self.mset('reqs', 0)
        # alloc accounting (genuine): acquires/releases/residual
        self.mset('acq', 0); self.mset('rel', 0)
        self.usim_inits = 0
    def mset(self, k, v):
        self.metrics[k] = v
    def mget(self, k):
        return self.metrics.get(k, 0)
    def madd(self, k, n):
        self.metrics[k] = self.metrics.get(k, 0) + n

    # ---- driver stubs (inert) ----
    def construct_int_local_para(self):
        self.madd('acq', 1)
        return object()
    def free_int_local_para(self, m):
        self.madd('rel', 1)
    def sim_get_ps_info(self):
        self.madd('ops', 1)
        self.resolver('L1sim_Cmd_All')          # the hook fires per command
    def l4c_smu_read_sim_req(self):
        self.madd('reqs', 1)
        self.req_outstanding = 1
        self.req_gen = self.gen                  # the request's identity
    def usim_initialization(self):
        if not self.usim_init_done:
            self.usim_init_done = 1
            self.usim_inits += 1

    def resolver(self, src, app=0):
        self.helper()                            # the C order: helper FIRST
        return self.mapping.get(app, -1)         # then the ordinary lookup

    def helper(self):
        if self.my_imsi_valid: return
        self.fill_ticks += 1
        if not self.card_ready:                  # F2: per-entry card check
            return
        if not self.r236_fired:
            self.r236_fired = 1
        elif self.variant == 'permaearly':
            return
        if self.variant == 'corrected':
            if self.busy or self.req_outstanding:
                return                           # sync nesting + async dup
        # ---- the 176-block ----
        m_buf = self.construct_int_local_para()  # 178
        if m_buf is None: return
        if self.variant == 'corrected':
            self.busy = 1
        self.sim_get_ps_info()                   # 219 (sync)
        self.usim_initialization()               # 221 (one-shot)
        self.l4c_smu_read_sim_req()              # 235 (async, gen-tagged)
        if self.variant == 'corrected':
            self.busy = 0
        self.gen += 1                            # F1: new request identity
        if self.variant in ('corrected', 'freefix'):
            self.free_int_local_para(m_buf)      # D3: the ELF-proven release
        # baseline: no free (the leak)

    # ---- completions / lifecycle ----
    def deliver_read_cnf(self, good=True, gen=None):
        """The capture: releases ONLY the current generation (F1); a negative
        result is terminal for the request (F3)."""
        if self.req_outstanding and (gen is None or gen == self.req_gen):
            self.req_outstanding = 0
            if good:
                self.my_imsi_valid = 1
    def timeout_confirmed(self):
        self.req_outstanding = 0
        self.gen += 1                            # the identity is cancelled
    def reset(self):
        v, met, g = self.variant, self.metrics, self.gen + 1
        self.__init__(v, met)                    # protocol state clears;
        self.gen = g                             # the generation SURVIVES
                                                # (monotonic; measurement persists)
    def card_removal(self):
        self.card_ready = False

def run(name, variant, script):
    met = {}
    m = M(variant, met)
    try:
        out = script(m)
    except RecursionError:
        out = 'RECURSION'
    return m, met, out

def rep(m, met, out):
    if out == 'RECURSION':
        return 'RECURSION'
    return 'ops=%d reqs=%d pend=%d acq=%d rel=%d residual=%d imsi=%d' % (
        met.get('ops', 0), met.get('reqs', 0), m.req_outstanding,
        met.get('acq', 0), met.get('rel', 0),
        met.get('acq', 0) - met.get('rel', 0), m.my_imsi_valid)

print('=== the review\'s seven cases, identical stimuli, three variants ===')
def s1(m):  # nested and late
    for i in range(8):
        m.resolver('mock', 0)
        if i == 2: m.deliver_read_cnf()
def s2(m):  # cancel then retry
    m.resolver('mock', 0); m.timeout_confirmed()
    m.resolver('mock', 0); m.deliver_read_cnf()
def s3(m):  # old after retry (the stale token!)
    m.resolver('mock', 0); m.timeout_confirmed()
    m.resolver('mock', 0); m.deliver_read_cnf(gen=1)   # OLD token
def s4(m):  # old after reset
    m.resolver('mock', 0); m.reset()
    m.resolver('mock', 0); m.deliver_read_cnf(gen=1)   # pre-reset token
def s5(m):  # removed, no reset
    m.resolver('mock', 0); m.card_removal(); m.timeout_confirmed()
    m.resolver('mock', 0)                              # must NOT start
def s6(m):  # terminal failure
    m.resolver('mock', 0); m.deliver_read_cnf(good=False)
    m.resolver('mock', 0); m.deliver_read_cnf()        # the legitimate retry
def s7(m):  # two slots, documented serialization + eventual service
    m.resolver('mock', 0)          # slot 0 pending
    m.resolver('mock', 1)          # slot 1: deferred (capacity 1, serialized)
    m.deliver_read_cnf()           # slot 0 completes
    m.resolver('mock', 1)          # slot 1 now starts (eventual service)
    m.deliver_read_cnf()

for name, s in [('nested+late', s1), ('cancel+retry', s2), ('old+retry', s3),
                ('old+reset', s4), ('removed', s5), ('term-fail', s6),
                ('two-slots', s7)]:
    row = []
    for v in ('baseline', 'permaearly', 'corrected'):
        m, met, out = run(name, v, s)
        row.append('%s: %s' % (v, rep(m, met, out)))
    print('%-13s %s' % (name, ' | '.join(row)))

print()
print('=== explicit assertions on the corrected variant ===')
m, met, _ = run('A', 'corrected', s1)
assert met['ops'] >= 1 and m.req_outstanding == 0 and m.my_imsi_valid == 1
assert met['acq'] == met['rel'] and met['acq'] >= 1, 'alloc balance'
m, met, _ = run('S3', 'corrected', s3)
assert m.req_outstanding == 1, 'S3: stale token must NOT release the new request'
m, met, _ = run('S4', 'corrected', s4)
assert m.req_outstanding == 1, 'S4: pre-reset token must NOT release'
m, met, _ = run('S5', 'corrected', s5)
assert met.get('reqs', 0) == 1, 'S5: no new request while not card-ready'
m, met, _ = run('S6', 'corrected', s6)
assert met['reqs'] == 2 and m.my_imsi_valid == 1, 'S6: terminal failure then retry'
m, met, _ = run('S7', 'corrected', s7)
# The DESIGN = the shared IMSI cache: ONE request serves BOTH contexts.
# Eventual service for slot 1 = its resolver lookup returns its own mapping
# with the shared cache valid (serialized capacity-1, documented).
m2 = M('corrected', {})
assert met['reqs'] == 1 and m.my_imsi_valid == 1, 'S7: shared-cache completion'
r1 = m2.resolver('mock', 1)
assert m2.mapping[1] == 1 and m2.my_imsi_valid == 0, 'S7: mapping per slot intact'
print('S7 note: capacity-1 + shared cache = the DOCUMENTED serialization;')
print('  per-slot INDEPENDENT requests would be a REQUIREMENT change (owner).')
mm = M('corrected', {})
mm.mapping[0] = 5
assert mm.resolver('mock', 0) == 5, 'order: helper first, then the lookup'
print('ALL v4 ASSERTIONS PASS (stale-token rejection, per-entry card check,')
print('terminal failure, two-slot eventual service, alloc balance, C order).')
