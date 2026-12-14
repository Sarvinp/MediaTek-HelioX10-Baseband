# ROUND16-D — Research Readiness and Missing Evidence (2026-12-14)

The inventory for a **future authorized** laboratory investigation. Nothing below
was executed; no firmware modification was prepared.

| # | Missing item | The question it addresses | Why the existing evidence is insufficient | Necessary or useful | Obtainable from documentation | Lab required | Privacy/safety |
|---|---|---|---|---|---|---|---|
| 1 | The healthy same-variant EL31_000/EL52_001 pair (himaruhl, RF variant 1506V24P59, known-SIM-READY donor) | Is the stored calibration pair defective or the template norm? | only one pair exists in the corpus; no comparison basis | **necessary** for the verdict, useful for the assert framing | no — requires a donor pull | no (a bench pull suffices) | the donor owner's consent; no subscriber data involved; **the donor access is not risk-free — the pull must be read-only, the device must be verifiably in its normal state, and the operation should be time-boxed and reversible-in-effect (no writes)** |
| 2 | The RX-metadata instrumentation validated at runtime (the v3 instrument + the uncovered-returns fix) | Was the divergent response corrupted, and which error flags fired? | the instrument never ran on a measured build; the v3 runtime = unmeasured | **necessary** for the receive-vs-driver distinction | no — a build + flash | no, but a controlled flash (the user approval) | the metadata-only law: no payload bytes against a live card |
| 3 | A dummy/synthetic USIM in an isolated lab | The raw EF_IMSI payload logging without subscriber exposure | the campaign law forbids the payload capture against a live card | necessary for the byte-level answer | no | **yes** — an isolated environment (no live network) | the synthetic credentials only; the logs sanitized |
| 4 | A SIM clock/TOUT hardware timing capture (scope/analyzer on SIM_CLK/IO) | Is the TOUT divergence a cause or a symptom? | the trace shows the message absence only; no timing measurement exists | useful (decisive for the timing family) | no | **yes** | none beyond the ESD care |
| 5 | A v3-runtime dump/trace | What did the v3 build actually do (boot phases, SIM, DIAG)? | no v3 artifact exists; the boot outcome is a historical report | useful (validates the instrument + separates the build behaviors) | no | no (a capture window + the flash) | the standard capture hygiene |
| 6 | The v3b-era link map (or a reproducing relink with the map) | What else moved between the v3 and v3b links? | the +0x180 shift is shared by all fresh builds and exculpated; the residual differences are unlisted | **necessary** to close the regression question | partially — the archived ELF map exists; the fresh maps were not retained | no (offline if the map is produced) | none |
| 7 | The KSATSIM watermark contamination test | Does the dump machinery corrupt the assert evidence? | an unconfirmed hypothesis from the inner-frame analysis | useful | no | no (offline + a controlled dump) | the standard |

## Sequencing recommendation

1 → 6 → 2 (with 3 in the same authorized session if a lab is arranged) → 5 → 4.
Item 1 is the only one requiring a third-party device; all others are in-project.

## Qualifications on risk

- The donor pull (item 1) is read-only but still requires handling another device:
  consent, a state check, and a bounded operation window. It is **not** "zero-risk
  without qualification".
- Any flash (items 2/5) carries the standard campaign risk profile and requires the
  user's explicit approval per the campaign law; the rollback images are staged and
  verified, which bounds but does not eliminate the risk.
