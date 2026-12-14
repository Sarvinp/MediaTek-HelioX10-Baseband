#!/usr/bin/env python
"""EVX01 harness v5 — the REAL interface contracts, from the archived ELF.

New binary-level evidence (this pass):
- free_int_local_para(buf, mod, line) @0x37D6E1: REFCOUNTED buffers (the first
  byte = the count; decrement; the pool release at 0; a free of count-0 =
  kal_fatal_error_handler_int(0x433) = the double-free guard). The ownership
  contract = caller-owned until sent or freed.
- l4c_smu_read_sim_req @0x392838 constructs its OWN message para (the file
  index -> [para+4], the path copied at [para+11]) and sends it asynchronously
  (fire-and-forget). The helper's own m buffer (line 178) is NEVER sent =
  the dead allocation, now binary-confirmed. NO cancellation API exists for
  the read: the only releases are a completion or a modem restart.
- The completion identity = the FILE INDEX carried in the read_cnf (the
  capture already reads it as 'fi' at msg+8): a callback whose file index
  does not match the current request is a stale/unrelated completion.

v5 changes vs v4:
- The reset PRESERVES the measurement counters (only protocol state clears).
- The completion carries the file-index identity (the natural contract);
  a token-less completion is attributed ONLY if it matches the current
  request's file index.
- The no-cancel reality is modeled: a lost read leaves the request pending
  until a reset (the honest device contract; the modeled 'confirmed
  cancellation' is marked as an UNVERIFIED facility).
"""
FILE_INDEX = 15   # the helper's read (usim_ef_info entry 15, 6F07)

class M:
    def __init__(self, variant, metrics=None, keep=False):
        self.variant = variant
        self.r236_fired = 0; self.my_imsi_valid = 0; self.fill_ticks = 0
        self.busy = 0; self.req_outstanding = 0; self.gen = 0
        self.req_file = None
        self.card_ready = True; self.usim_init_done = 0
        self.mapping = {0: 0, 1: 1}
        self.usim_inits = 0
        self.metrics = {} if metrics is None else metrics
        if not keep:  # the protocol state only; the metrics persist (v5)
            self.metrics.setdefault('ops', 0)
            self.metrics.setdefault('reqs', 0)
            self.metrics.setdefault('acq', 0)
            self.metrics.setdefault('rel', 0)
    def madd(self, k, n):
        self.metrics[k] = self.metrics.get(k, 0) + n

    def construct_int_local_para(self):
        self.madd('acq', 1)
        return object()          # refcount=1 (the ELF contract)
    def free_int_local_para(self, m, mod=0, line=0):
        self.madd('rel', 1)      # decrement; 0 -> the pool release
    def sim_get_ps_info(self):
        self.madd('ops', 1)
        self.resolver('L1sim_Cmd_All')
    def l4c_smu_read_sim_req(self, src=0, idx=FILE_INDEX, *a):
        self.madd('reqs', 1)
        self.req_outstanding = 1
        self.req_file = idx      # the identity the cnf will carry
        self.gen += 1
    def usim_initialization(self):
        if not self.usim_init_done:
            self.usim_init_done = 1; self.usim_inits += 1

    def resolver(self, src, app=0):
        self.helper()            # the C order: helper FIRST
        return self.mapping.get(app, -1)

    def helper(self):
        if self.my_imsi_valid: return
        self.fill_ticks += 1
        if not self.card_ready: return          # per-entry (F2)
        if not self.r236_fired: self.r236_fired = 1
        elif self.variant == 'permaearly': return
        if self.variant == 'corrected':
            if self.busy or self.req_outstanding: return
        m = self.construct_int_local_para()     # 178 (the DEAD alloc)
        if m is None: return
        if self.variant == 'corrected': self.busy = 1
        self.sim_get_ps_info()
        self.usim_initialization()
        self.l4c_smu_read_sim_req(0, FILE_INDEX)
        if self.variant == 'corrected': self.busy = 0
        if self.variant in ('corrected', 'freefix'):
            self.free_int_local_para(m, 0, 0)   # the refcount-balanced release
    def deliver_read_cnf(self, good=True, file_index=None):
        """The REAL contract: the cnf carries the file index. A completion
        whose file index does not match the current request = stale/unrelated
        -> rejected (the new request stays pending)."""
        if self.req_outstanding and (file_index is None or
                                     file_index == self.req_file):
            self.req_outstanding = 0
            if good: self.my_imsi_valid = 1
    def timeout_confirmed(self):
        # MODELED ONLY: the real interface has NO cancellation API. A lost
        # read stays pending until a reset. Kept for scenario comparison.
        self.req_outstanding = 0
        self.gen += 1
    def reset(self):
        v, met, g = self.variant, self.metrics, self.gen + 1
        self.__init__(v, met, keep=True)        # the metrics SURVIVE (v5)
        self.gen = g
    def card_removal(self):
        self.card_ready = False

def run(v, script):
    met = {}
    m = M(v, met)
    try:
        script(m); out = 'ok'
    except RecursionError:
        out = 'RECURSION'
    return m, met, out

print('=== v5: the file-index identity + persistent metrics ===')
def s_old_new(m):
    m.resolver('mock', 0)
    m.deliver_read_cnf(good=False, file_index=FILE_INDEX)  # terminal-fail idx ok
    m.resolver('mock', 0)                                   # the retry
    m.deliver_read_cnf(good=True, file_index=FILE_INDEX)
def s_stale_idx(m):
    m.resolver('mock', 0)
    m.deliver_read_cnf(good=True, file_index=99)            # WRONG index = stale
def s_stale_after_reset(m):
    m.resolver('mock', 0)
    m.reset()
    m.resolver('mock', 0)
    m.deliver_read_cnf(good=True, file_index=99)            # stale idx rejected
    m.deliver_read_cnf(good=True, file_index=FILE_INDEX)
def s_lost_read(m):
    m.resolver('mock', 0)
    # NO completion ever arrives (a lost read) — the REAL no-cancel contract
    m.resolver('mock', 0)   # deferred (pending)
    m.reset()               # the only release
    m.resolver('mock', 0)   # fresh start after reset

for name, s in [('old+new(fidx)', s_old_new), ('stale-idx', s_stale_idx),
                ('stale+reset', s_stale_after_reset), ('lost-read', s_lost_read)]:
    for v in ('baseline', 'corrected'):
        m, met, out = run(v, s)
        print('%-16s %-9s %s ops=%d reqs=%d pend=%d acq=%d rel=%d imsi=%d' %
              (name, v, out, met.get('ops', 0), met.get('reqs', 0),
               m.req_outstanding, met.get('acq', 0), met.get('rel', 0),
               m.my_imsi_valid))

print()
m, met, _ = run('corrected', s_old_new)
assert met['reqs'] == 2 and m.my_imsi_valid == 1, 'terminal-fail then retry'
assert met['acq'] == met['rel'] == 2, 'refcount balance'
m, met, _ = run('corrected', s_stale_idx)
assert m.req_outstanding == 1, 'stale file index must NOT release'
m, met, _ = run('corrected', s_stale_after_reset)
assert m.req_outstanding == 0 and m.my_imsi_valid == 1, 'stale then current'
m, met, _ = run('corrected', s_lost_read)
assert met['reqs'] == 2, 'lost read: deferred until the reset, then ONE fresh'
assert m.req_outstanding == 1 and m.my_imsi_valid == 0, 'the fresh read pending'
assert met['acq'] == met['rel'] == 2, 'balance across the reset (metrics persist)'
print('ALL v5 ASSERTIONS PASS (file-index identity, stale rejection,')
print('persistent metrics, the no-cancel lost-read contract, refcount balance).')
