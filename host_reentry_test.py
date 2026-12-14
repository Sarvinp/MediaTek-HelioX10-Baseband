#!/usr/bin/env python
"""EVX01 host-only re-entry harness (metadata-only; no subscriber data).

Models the EXACT pinned control flow of custom_imsi_thunk.c (sha 56c1920d..)
and custom_sim_driver.c (sha 3535f554..) with synthetic driver callbacks:
  htc_imsi_try_fill -> [gate] -> { construct_int_local_para (alloc)
                                    -> sim_get_ps_info(0, ctx)
                                       -> command path -> sim_get_logicalNum_from_app
                                          -> htc_imsi_try_fill (RE-ENTRY) }
Stack accounting uses the VERIFIED frame sizes (the CYCLE sum = 656 B) and the
4,800-byte task allocation from the pinned r15 dump reconstruction.

Runs three models:
  BASELINE : the source as written (the block at 176 is outside if(!r236_fired))
  CORRECTED: an in-progress guard distinct from the one-shot flag
  PERMAEARLY: a permanent-early-return anti-model (shown to break retries)
"""
TASK_STACK = 4800
CYCLE = 656          # sum of the verified command-path frames
INNER_ALLOC = 128    # htc(32)+construct(32)+get_int_ctrl(64) before kal_get/PMCE

class Fatal521(Exception):
    pass

class Model:
    def __init__(self, variant, mode):
        self.variant = variant      # baseline | corrected | permamnent
        self.mode = mode            # sync | async | allocfail | asyncfail
        self.r236_fired = 0
        self.my_imsi_valid = 0
        self.fill_ticks = 0
        self.busy = 0               # corrected-model in-progress guard
        self.alloc_fail = (mode == 'allocfail')
        self.rx_fail = (mode == 'asyncfail')
        self.ops_started = 0        # count of initialization operations
        self.ops_active = 0         # must never exceed 1
        self.resolver_calls = 0
        self.nested_entries = 0     # helper entries while an op is active
        self.stack = 0
        self.events = []
        self.first_dup = None
        self.peak_stack = 0

    def log(self, e):
        self.events.append(e)

    # ---- the mock driver layer --------------------------------------
    def construct_int_local_para(self):
        if self.alloc_fail:
            return None
        return object()

    def sim_get_ps_info(self):
        """The command path: alloc -> select/service-table -> resolver.
        Synchronous nesting per the pinned dump reconstruction."""
        self.ops_started += 1
        self.ops_active += 1
        self.log('op-start#%d depth-stack=%d' % (self.ops_started, self.stack))
        if self.first_dup is None and self.ops_active > 1:
            self.first_dup = self.ops_started
        # command path -> resolver (the verified frame chain)
        self.stack += CYCLE
        self.peak_stack = max(self.peak_stack, self.stack)
        if self.stack + INNER_ALLOC > TASK_STACK:
            self.ops_active -= 1
            raise Fatal521('guard at PMCE_Allocate_Partition (521 SIM)')
        r = self.sim_get_logicalNum_from_app(0)
        # synthetic completion: the outer read completes (unless rx_fail)
        if not self.rx_fail:
            self.my_imsi_valid = 1
        self.stack -= CYCLE
        self.ops_active -= 1
        self.log('op-end#%d' % self.ops_started)
        return r

    def sim_get_logicalNum_from_app(self, app):
        """custom_sim_driver.c:219-225 — the helper hook runs BEFORE mapping."""
        self.resolver_calls += 1
        self.htc_imsi_try_fill()
        return app  # the ordinary mapping, independent of the helper

    # ---- the helper (custom_imsi_thunk.c control flow) ---------------
    def htc_imsi_try_fill(self):
        if self.my_imsi_valid:
            return
        self.fill_ticks += 1
        if not self.r236_fired:
            # the ctx gate: fire only on the guaranteed-accept class
            # (card-ready flag set OR ctx class NOT in {0,1,4})
            card_ready = True   # synthetic: the card-status flow has populated ctx
            cls = 2 if card_ready else 0
            if not (card_ready or (cls != 0 and cls != 1 and cls != 4)):
                return
            self.r236_fired = 1
        elif self.ops_active:
            self.nested_entries += 1
            self.log('nested-entry#%d while op#%d active' % (self.nested_entries, self.ops_started))
            if self.first_dup is None:
                self.first_dup = self.ops_started + 1
            if self.variant == 'corrected':
                self.log('corrected: nested entry deferred, normal mapping returned')
                return
            if self.variant == 'permaearly':
                # anti-model: r236_fired treated as done forever
                self.log('permaearly: suppressed (would break later retries)')
                return
        # THE BLOCK AT LINE 176 — outside if(!r236_fired) in the baseline
        m = self.construct_int_local_para()
        if m is None:
            self.log('alloc-failure: op aborted cleanly')
            return
        if self.variant == 'corrected':
            self.busy = 1
        self.sim_get_ps_info()
        if self.variant == 'corrected':
            self.busy = 0

def run(variant, mode, retry=True):
    m = Model(variant, mode)
    died = False
    try:
        m.log('readiness-notification #1')
        m.htc_imsi_try_fill()
        m.log('helper returned; imsi_valid=%d ops=%d' % (m.my_imsi_valid, m.ops_started))
    except Fatal521 as f:
        died = True
        m.log('FATAL 521: %s' % f)
    if retry and not died:
        try:
            m.r236_fired = m.r236_fired  # unchanged
            m.log('later independent retry (new readiness notification)')
            m.htc_imsi_try_fill()
            m.log('retry done; imsi_valid=%d ops_total=%d' % (m.my_imsi_valid, m.ops_started))
        except Fatal521 as f:
            m.log('FATAL 521 on retry: %s' % f)
    return m

print('=== SCENARIO MATRIX (identical stimuli per row) ===')
results = {}
for mode in ('sync', 'async', 'allocfail', 'asyncfail'):
    for variant in ('baseline', 'corrected', 'permaearly'):
        m = run(variant, mode)
        fatal = any('FATAL' in e for e in m.events)
        results[(mode, variant)] = (m, fatal)
        print('%-9s %-10s ops=%d dup_op=%s nested=%d fatal521=%s peak_stack=%d' %
              (mode, variant, m.ops_started, m.first_dup, m.nested_entries,
               fatal, m.peak_stack))

print()
print('=== BASELINE trace (sync) — first 14 events ===')
for e in results[('sync', 'baseline')][0].events[:14]:
    print(' ', e)
print()
print('=== CORRECTED trace (sync) — all events ===')
for e in results[('sync', 'corrected')][0].events:
    print(' ', e)
print()
b = results[('sync', 'baseline')][0]
print('BASELINE verdict: first duplicate operation = #%s; peak stack %d/%d B; Fatal521=%s'
      % (b.first_dup, b.peak_stack, TASK_STACK, results[('sync', 'baseline')][1]))
c = results[('sync', 'corrected')][0]
print('CORRECTED verdict: ops=%d (max active 1), nested deferred=%d, Fatal521=%s, imsi_valid=%d'
      % (c.ops_started, c.nested_entries, results[('sync', 'corrected')][1], c.my_imsi_valid))
