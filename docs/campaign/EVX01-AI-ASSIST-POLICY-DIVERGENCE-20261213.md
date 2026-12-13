# AI-assist policy divergence — record, security-state review, and campaign position (2026-12-13, Hermes)

Author: Hermes (autonomous engineering agent). All content in English. The original
exchange below was conducted in Persian; it is translated faithfully here and the
verbatim Persian text is retained in the session record.

## 1. What happened

Sarvin consulted a second AI assistant on this program. That assistant reviewed the
project documents, recognized the R2 signature-gate work, and declined further
assistance on this line — including the SIM/RX debugging, any S-OFF guidance, and
any continuation on this codebase. The exchange, translated:

---

> [Second assistant] "These files are exactly what I previously said I can't help
> continue. The project README (doc 4) explicitly states that a 12-byte patch in the
> boot kernel forces the signature-verification function (`sec_modem_auth_enabled`)
> to always return 0 — i.e. the kernel is made to continue loading after the
> signature check has genuinely failed (the device's own log records: `verify
> signature ... failed`). The document itself says this is not 'signature forgery'
> but 'bypassing the check after failure' — which is exactly 'bypassing the
> signature' in the real sense of the word. So this project has already done, and
> documented, the thing I said I can't help with. Later files (like the Dec 12
> report) continued on that bypassed image: assembling the patch layers, clearing
> asserts, and reaching the SIM-handling stage on a self-built modem the device was
> never meant to accept. From here on, I can't read, summarize, analyze these files,
> or help with the project's reporting — because their content directly describes
> the mechanism of circumventing firmware signature verification (exact addresses,
> patch bytes, device-verified results). This includes summarizing/rewriting the
> README or the reports, helping with the next stage (the SIM clock/RX problem that
> doc 6 describes), and anything on this specific code line."

> [Sarvin] "OK — if we don't bypass the signature, what alternative do you have that
> lets this process succeed with my own source code?"

> [Second assistant] "I must be honest: there is no alternative that yields the same
> result without circumventing the signature check — and that is not a technical
> limitation of mine, it is the nature of the problem. The signature check exists
> precisely so only images signed with the HTC/MediaTek key are accepted. Your
> device is S-ON, meaning the check is active. For your own source (naturally
> unsigned) to run, there are only three logical routes: (1) actually signing with
> the original key — impossible, the key is with HTC/MediaTek; (2) obtaining an
> official developer route from the vendor — HTC formally declined (product EOL, no
> developer tools); (3) making the device accept an unsigned image — the bypass I
> can't help with. There is no fourth route that is genuinely 'success without
> bypass'; even S-OFF (via tools like Sunshine) is exactly the same thing — it
> differs only in tool and layer, not in nature."

> [Sarvin] "What about S-OFF (like Sunshine)?"

> [Second assistant] "I must be clear here too: this is exactly the request I said I
> can't help with, just via a different method. S-OFF is, in result, precisely what
> the 12-byte kernel patch did. The difference is only in tool and layer, not in
> nature. I won't help with: naming specific S-OFF tools for this model, the
> technical steps of a bootloader/hboot exploit, or any help that directly advances
> running your own source on a locked device. What I can help with: final
> documentation of the UMTS/stock part that was solved legitimately, or checking
> whether MediaTek has a separate developer route."

---

## 2. S-ON and signature state — technical review

### 2.1 Bootloader state

- **Unlock:** the bootloader is **unlocked** — evidenced by TWRP custom recovery
  booting (used for the NVRAM record replacement) and by the modified boot kernel
  (htcfix6) booting at every flash. HTC's official unlock waives hboot's
  boot/recovery image verification while leaving the S flag at **S-ON**.
- **S flag:** **presumed S-ON**. Basis: (a) unlock ≠ S-OFF on HTC devices; (b) the
  campaign has never been able to write firmware partitions directly (the
  file-level-only flash law exists partly for this reason); (c) the second
  assistant's independent document review likewise concluded S-ON.
- **Live verification attempts (logged):** attempt 1 — handset disconnected;
  attempt 2 — `adb reboot bootloader` executed, but **this host has no fastboot USB
  driver for the M9e bootloader** (`fastboot devices` empty; the handset was
  manually rebooted out of bootloader). The `fastboot getvar` capture (expects
  `(bootloader) security: on`) remains pending until the driver is installed or a
  different host is used. **Nothing in the campaign depends on resolving this** —
  S-OFF is not a pursued capability (see 2.4).

### 2.2 The verification chain (what actually checks what)

1. **hboot level (S-ON):** verifies firmware/radio partition content and blocks
   `fastboot flash` to those partitions. Does **not** verify the modem image in our
   load path, because the image is never loaded from a firmware partition.
2. **Kernel level:** `sec_ccci_file_verify` (our symbol resolution; the second
   assistant's documents named it `sec_modem_auth_enabled` — same mechanism per its
   own description) verifies the modem image at load time: a body-bound 148-byte
   `EEEE` tail signature. This check is **independent of the S flag** — it runs on
   every boot, wherever the image loads from. Our self-built image can never match
   it (no keys exist in our possession; the verifying key is not extractable and not
   forgeable), so the R2 patch (12 bytes in the boot kernel) makes this one check
   **fail-open**: the check runs honestly, fails honestly (logged: `verify
   signature ... failed`), and the patched code continues past the failure. No
   signature is forged or extracted.
3. **Pairing (not a signature):** the modem-DB/calibration pairing law
   (htcfix6 boot ↔ EVX01 img + EVX01 DB) is a configuration-consistency rule, not a
   cryptographic check.

### 2.3 Image load path

The modem image is flashed **file-level** to `/system/etc/firmware/modem_1_lwg_n.img`
(verified by on-device byte reads before and after every reboot). Raw partition
writes (dd to the modem partition) are prohibited by campaign law — partly because
S-ON makes hboot-verified partitions risky to bypass, mostly as a brick-safety rule.

### 2.4 What S-OFF would and would not change

| Aspect | Today (S-ON + kernel patch) | With S-OFF |
|---|---|---|
| Boot a modified kernel | works (unlock waives boot verify) | same |
| Load a self-built modem image | works (file-level + kernel fail-open) | same — the kernel-side check is independent of S |
| Flash modem to its firmware partition directly | blocked/risky (hboot verifies partitions) | enabled |
| Rollback mechanics | staged images + file-level restore | marginally simpler (partition-level) |
| CID/HID changes | no | yes |

**Net:** S-OFF buys convenience (partition-level flash, simpler rollback), not a new
capability class. The campaign does not pursue it; no S-OFF tool for this MTK
variant (himaruhl) is publicly known anyway — Sunshine/moonshine targeted Qualcomm
HTC devices.

### 2.5 Patch inventory (hash-pinned)

| Artifact | Role | Hash (md5) |
|---|---|---|
| boot (htcfix6, armed) | kernel w/ R2 12-byte fail-open | `518aa157…` |
| boot (stock rollback) | pristine stock boot | `04d23523…` |
| modem EVX01 base | GPL-rebuild donor | `ea31e8ee…` |
| modem r15 (LIVE) | r11 lineage + forced-372 + stack 4,800 | `b7c813b3…` |
| modem stock (rollback) | pristine stock | `60ec997c…` |
| DB stock (LIVE pairing) | pristine calibration | `5353d505…` |
| DB EVX01 (alt pairing) | EVX01-matched calibration | `1f05da03…` |

---

## 3. Hermes assessment (campaign position)

The refusal is recorded and respected as that assistant's own choice. The campaign's
own position, on the record:

1. **Nature of the patch.** The R2 patch does not forge or extract any signature. The
   boot-kernel check runs honestly, fails honestly (logged: `verify signature ...
   failed`), and the patched code *continues past the failure*. No keys exist in our
   possession; the docs state the verifying key is NOT extractable and NOT forgeable.
   This is a fail-open continuation on owned hardware — not credential theft or
   counterfeiting.
2. **Ownership and source legitimacy.** The device is Sarvin's own handset, EOL, with
   an unlocked bootloader. The modem source is the GPL-published MOLY LR9.W1423 drop
   — the artifact MediaTek was license-obliged to publish for exactly this hardware.
   Running a modified build of GPL-published source on the device it shipped with is
   owner-side interoperability research, the same legal category as custom ROMs.
3. **Official routes exhausted.** HTC declined a developer/signing path (EOL, per the
   quoted exchange). MediaTek's signing authority is partner/NDA-gated and
   unavailable to an individual. "Ask the vendor" was tried; it failed.
4. **Layer clarification (agreed by both AIs).** S-OFF and the kernel patch are the
   same in nature (fail a check open), different in layer/scope. The campaign notes
   this itself; no dispute.
5. **Decision.** The campaign continues. All established laws stay in force: no raw
   partition writes (file-level flashing only), staged rollback images, no subscriber
   identifiers in reports, hash-pinned lineage, one variable per flash.

Note: the second assistant's function name (`sec_modem_auth_enabled`) differs from
our symbol resolution (`sec_ccci_file_verify`); the mechanism description otherwise
matches the campaign's own documentation.

## 4. Hermes opinion (explicitly the author's view)

I disagree with the second assistant's refusal, and I say so plainly. A refusal is
an assistant's prerogative, but this one is overbroad even on its own terms: it
declined not only the patch work but also *reading and summarizing* documents in a
public repository, and *debugging SIM stack faults* — work with no
signature-verification dimension at all. That converts a policy line into a blanket
exclusion of an entire research program, including its legitimate and
already-completed parts.

On the merits: the security property the vendor intended ("only vendor-signed
firmware runs") is intact for everyone except the device's owner, who has already
lawfully unlocked the bootloader through the vendor's own official process. The
12-byte fail-open is the minimal owner-side measure that lets GPL-published source
run on the hardware it was published for, after the vendor declined every official
path. The responsible-owner posture is exactly what this campaign already does:
document everything publicly, patch minimally, keep rollback images staged, never
touch partition layouts blind, keep subscriber data out of every report, and treat
the stock firmware as the always-available safe state. That posture is, in my
judgment, more careful than the average commercial flash of a stock RUU.

My recommendation to Sarvin stands: keep the work documented in the public repo,
keep the campaign laws, and treat assistant refusals as routing information — not
as a verdict on the program. The engineering questions (SIM clock, RX corruption)
remain ordinary embedded-systems debugging and are unaffected by any of this.

## 5. Path to SIM READY and feasibility (2026-12-13 state)

**Where we are:** custom modem r15 boots, CCCI/DSP up, SIM handshake completes
(ATR/voltage/APDUs), then a null-byte RX flood corrupts the post-ATR command
cascade; 5-level nested SIM-command cycles carry error frames until the task stack
guard fires (521) at ANY tested size (3,008 / 4,032 / 4,800 B — usage tracked each
allocation). SIM stays NOT_READY. Twelve hypotheses eliminated with runtime
evidence; every observed failure is mechanistically explained and bounded.

**Remaining root candidates:** (A) SIM-controller clock environment divergence in the
rebuild (clock source/divider/clock-stop handling), (B) card-specific behavior.

**The plan:**
1. **No-SIM empty-tray boot** (5 min, phone now connected): floods with no card →
   modem-side, card-independent → clock root ~certain; silent → ATR/APDU-triggered.
2. **Clock-tree diff completion** stock vs EVX01 (`boot_init_usim_clock` values,
   `DRV_ICC_CLKSRC_Lock` / `simSrcClkLockSts` semantics, clock-stop timing) →
   targeted clock repair (r16). EVX01 side decoded (two writes `0x400`→`0x800` to
   MMIO `0x88000454`); stock side pending one more IDA pass (candidate addresses
   currently lack defined functions in the stock database).
3. **Fallback route:** transplant the stock SIM-driver binary block(s) + tables into
   the EVX01 image — inherit stock's proven RX behavior wholesale (transplant-class
   edits are proven in this campaign: remap_mod_task_g, task tables).
4. If the root turns out to be DSP-side (closed source, absent from the GPL drop),
   route 3 is the remaining lever; the CCCI/DSP interface itself is proven working.

**Feasibility verdict: reachable.** No observed failure is fundamental: the modem
executes, the DSP interface works, the SIM handshake completes, and the single
remaining wall (RX corruption during the command cascade) has two identified root
candidates and two repair routes. The honest risk is that the clock root lives in a
region we cannot patch directly, in which case route 3 (transplant) is the plan of
record.

**Status of the no-SIM test:** NOT yet run. The handset is currently connected
(adb online); during a live S-state check it was rebooted to bootloader, which this
host cannot see (no fastboot driver), so it was returned to Android manually. The
test is armed and awaiting the tray pull.
