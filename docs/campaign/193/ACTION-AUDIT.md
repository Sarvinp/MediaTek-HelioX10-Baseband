# Action Audit: Test 2 / 2b / 2c
**Date:** 2026-10-26
**Folder:** modem-ver-193
**Purpose:** Record every action taken during Tests 2/2b/2c, classify
which were non-read-only, assess persistence, and plan restoration.

---

## 1. Exact commands executed (chronological)

### Test 2 (test2_probe.py, 07:52:15–07:52:26)

| # | Timestamp | Command | Device/Target |
|---|-----------|---------|---------------|
| T2-01 | 07:52:15 | `cat /proc/uptime` | procfs (read-only) |
| T2-02 | 07:52:16 | `su -c 'md5 /system/etc/firmware/modem_1_lwg_n.img'` | filesystem (read-only) |
| T2-03 | 07:52:17 | `su -c 'ls -la /dev/ttyC* /dev/ccci*'` | /dev (read-only) |
| T2-04 | 07:52:17 | `su -c 'ls -la /proc/*/fd 2>/dev/null | grep -E "ttyC\|ccci"'` | procfs (read-only) |
| T2-05 | 07:52:17 | `test -e /dev/ttyC0 && echo EXISTS` (×10 devices) | /dev (read-only) |
| **T2-06** | **07:52:17** | **`exec 3<>/dev/ttyC0` (OPEN READ-WRITE)** | **/dev/ttyC0** |
| **T2-07** | **07:52:18** | **`echo -e "AT\r" >&3` (WRITE to ttyC0)** | **/dev/ttyC0** |
| **T2-08** | **07:52:20** | **`echo -e "AT+CFUN?\r" >&3` (WRITE)** | **/dev/ttyC0** |
| **T2-09** | **07:52:22** | **`echo -e "AT+EIND?\r" >&3` (WRITE)** | **/dev/ttyC0** |
| T2-10 | 07:52:24 | `cat <&3 > /data/local/tmp/at_probe_out.txt` | ttyC0→file (READ) |
| T2-11 | 07:52:25 | `exec 3>&-` (CLOSE FD) | /dev/ttyC0 |
| **T2-12** | **07:52:17** | **`exec 3<>/dev/ttyC2` attempt (failed/hung)** | **/dev/ttyC2** |
| T2-13 | 07:52:26 | `su -c 'ls /system/bin/mdloggerd /system/bin/md_dbg'` | filesystem (read-only) |
| T2-14 | 07:52:26 | `getprop persist.log.tag.mdlogger` | properties (read-only) |
| T2-15 | 07:52:26 | `su -c 'getprop | grep -iE "mdlog\|modem\|ccci\|md_dbg"'` | properties (read-only) |
| T2-16 | 07:52:26 | `su -c 'ls /proc/driver/ccci/ 2>/dev/null'` | procfs (read-only, not found) |
| **T2-17** | **07:52:17** | **`adb push test2_probe.sh /data/local/tmp/`** | **/data/local/tmp/ (file created)** |
| **T2-18** | **07:52:17** | **`chmod 755 /data/local/tmp/test2_probe.sh`** | **/data/local/tmp/ (file perm changed)** |
| **T2-19** | **07:52:24** | **`rm -f /data/local/tmp/at_probe_out.txt` (create)** | **/data/local/tmp/ (file created)** |

### Test 2b (test2b_probe.py, 07:53:07–07:53:33)

| # | Timestamp | Command | Device/Target | Classification |
|---|-----------|---------|---------------|----------------|
| T2b-01 | 07:53:07 | Various `getprop` reads | properties | Read-only |
| **T2b-02** | **07:53:08** | **`setprop debug.mdlogger.Running 1`** | **debug.mdlogger.Running** | **PROPERTY CHANGED** |
| **T2b-03** | **07:53:10** | **`setprop persist.log.tag 0x1f`** | **persist.log.tag** | **PROPERTY CHANGED (persistent)** |
| **T2b-04** | **07:53:10** | **`setprop persist.log.tag.ccci_exp 1`** | **persist.log.tag.ccci_exp** | **PROPERTY CHANGED (persistent)** |
| **T2b-05** | **07:53:10** | **`setprop persist.log.tag.ccci_fsm 1`** | **persist.log.tag.ccci_fsm** | **PROPERTY CHANGED (persistent)** |
| T2b-06 | 07:53:12 | `ls /sys/kernel/debug/ccci* /sys/kernel/ccci*` | sysfs (read-only) |
| **T2b-07** | **07:53:13** | **`cat /dev/ccci_monitor 2>/dev/null &`** | **/dev/ccci_monitor (READ attempt)** |
| T2b-08 | 07:53:13 | `ps | grep ccci` | process list (read-only) |
| **T2b-09** | **07:53:14** | **`exec 3<>/dev/ttyC0` (OPEN READ-WRITE again)** | **/dev/ttyC0** |
| **T2b-10** | **07:53:16** | **`echo -e "AT\r" >&3` ×2** | **/dev/ttyC0 (WRITE)** |
| **T2b-11** | **07:53:19** | **`echo -e "ATE0\r" >&3`** | **/dev/ttyC0 (WRITE)** |
| **T2b-12** | **07:53:21** | **`echo -e "AT+CGMR\r" >&3`** | **/dev/ttyC0 (WRITE)** |
| **T2b-13** | **07:53:23** | **`echo -e "AT+CFUN?\r" >&3`** | **/dev/ttyC0 (WRITE)** |
| T2b-14 | 07:53:28 | `exec 3>&-` | /dev/ttyC0 (close) |
| **T2b-15** | **07:53:28** | **`rm -f /data/local/tmp/probe2_out.txt` (create)** | **/data/local/tmp/** |
| **T2b-16** | **07:53:14** | **`adb push test2b_probe.sh /data/local/tmp/`** | **/data/local/tmp/ (file created)** |
| T2b-17 | 07:53:33 | `ls /sdcard/mtklog/ /sdcard2/mtklog/` | filesystem (read-only) |

### Test 2c (test2c_debug.py, 07:53:45–07:53:50)

| # | Timestamp | Command | Target | Classification |
|---|-----------|---------|--------|----------------|
| T2c-01 | 07:53:45 | `ls /sys/kernel/debug/` | sysfs | Read-only (returned empty — debugfs not mounted) |
| T2c-02 | 07:53:46 | `find /sys/kernel/debug -name "*ccci*"` | sysfs | Read-only |
| **T2c-03** | **07:53:48** | **`mount -t debugfs none /sys/kernel/debug`** | **Filesystem MOUNTED** | **SYSTEM CHANGED** |
| T2c-04 | 07:53:48 | `ls /sys/kernel/debug/` | sysfs | Read-only (after mount) |
| T2c-05 | 07:53:49 | Various `cat` on debug paths | sysfs | Read-only |

---

## 2. Devices opened read-write

| Device | Times opened RW | Commands written | Closed? |
|--------|----------------|-------------------|---------|
| /dev/ttyC0 | 2 (T2-06, T2b-09) | AT, AT+CFUN?, AT+EIND?, AT×2, ATE0, AT+CGMR, AT+CFUN? | Yes (T2-11, T2b-14) |
| /dev/ttyC2 | 1 attempt (T2-12) | None (open appeared to hang or fail) | Unknown |
| /dev/ccci_monitor | 1 read attempt (T2b-07) | None (read-only `cat`, no write) | N/A (background &) |

---

## 3. Properties changed

| Property | Before (not recorded) | Set to | Persistent? | Current state |
|----------|----------------------|--------|-------------|---------------|
| debug.mdlogger.Running | Not recorded (likely "0" based on audit Step 5 output) | 1 | No (reset on reboot) | Needs check |
| persist.log.tag | Not recorded | 0x1f | Yes (survives reboot) | Needs check |
| persist.log.tag.ccci_exp | Not recorded | 1 | Yes | Needs check |
| persist.log.tag.ccci_fsm | Not recorded | 1 | Yes | Needs check |

**Pre-change values were NOT recorded.** The audit step (T2-14) queried
`persist.log.tag.mdlogger` (returned "0" per the captured output), but the
other three properties were not queried before modification.

---

## 4. debugfs mount status

- Before Test 2c: debugfs was NOT mounted at /sys/kernel/debug/
  (evidence: test2c first `ls` returned empty)
- Test 2c mounted it: `mount -t debugfs none /sys/kernel/debug`
- The mount was performed with root privileges
- This mount persists until unmounted or rebooted
- Whether it survived to the current session: needs check

---

## 5. Files created under /data/local/tmp/

| File | Created by | Still present? |
|------|-----------|----------------|
| test2_probe.sh | T2-17 (adb push) | Needs check |
| test2b_probe.sh | T2b-16 (adb push) | Needs check |
| at_probe_out.txt | T2-19 (shell redirection) | Needs check |
| probe2_out.txt | T2b-15 (shell redirection) | Needs check |

---

## 6. Observed service/modem state changes during/after probes

No muxd restart, RILD change, CCCI disruption, or modem reset was
observed as a direct consequence of the probes. The muxd cycle
(timeout→watchdog→restart) was already occurring before Test 2 and
continued during it — the probes did not visibly alter this cycle.

However, the AT commands written to ttyC0 may have had modem-side
effects that are not visible in Android logs. No before/after modem
state comparison was performed to rule this out.

---

## 7. Restoration assessment

### Properties
- `debug.mdlogger.Running`: Non-persistent, resets on reboot. If the
  phone reboots, it returns to its default. Can also be reset manually.
  **Previous value not recorded** (evidence suggests "0" from the
  getprop in the audit output showing `[debug.mdlogger.Running]: [0]`).
  **Restoration: Can set back to "0" with reasonable confidence.**

- `persist.log.tag`: Persistent, value unknown before change.
  **Previous value NOT recorded. Cannot restore without guessing.**
  Options: (a) set to empty string `setprop persist.log.tag ""` as a
  common MTK default, (b) leave as-is and document, (c) factory reset
  would clear all persist.* props.
  **Recommendation: set to empty string and document the guess.**

- `persist.log.tag.ccci_exp`: Same situation as persist.log.tag.
  **Previous value NOT recorded.**

- `persist.log.tag.ccci_fsm`: Same situation.
  **Previous value NOT recorded.**

### debugfs
- Mounted by test, persists until reboot/unmount.
- **Restoration: unmount with `umount /sys/kernel/debug`** (safe,
  does not affect running services).

### Files
- All 4 files in /data/local/tmp/ can be safely deleted.
- **Restoration: remove all 4 files.**

---

## 8. Reclassification of findings

### ttyC0 zero-byte response — INCONCLUSIVE
The probe wrote AT commands to ttyC0 without first establishing:
- What protocol ttyC0 expects (may not be AT)
- Whether ttyC0 is connected to the modem's AT parser
- Whether another process held ttyC0 during the probe
- Whether the modem requires mux protocol framing on ttyC0

"No response" is not evidence the AT interpreter is dead on ttyC0.

### ccci_monitor no text output — INCONCLUSIVE
The device may be ioctl-only (common for MTK monitoring interfaces).
A `cat` producing no text does not mean the interface is inactive.

### emdlogger1 running — NOT EVIDENCE of usable trace
The service being in "running" state does not prove it captures
usable modem trace output. No log files were found in /sdcard/mtklog/.

### EIND:128 / RILD claims — BOUNDED BY CAPTURE WINDOWS
All prior statements about EIND:128 absence and RILD failure are
valid ONLY within the logcat ring buffer windows actually captured.
No extrapolation beyond those windows is justified.

### NWSEL / trampoline / modem-side causality — NO CLAIMS MADE
No runtime modem-side evidence exists. Static analysis findings
remain classified as static findings only.

---

## 9. Actions needed (pending approval)

1. [ ] Read current property values (read-only)
2. [ ] Set debug.mdlogger.Running back to "0" (reasonable confidence)
3. [ ] Set persist.log.tag to "" (guess, documented as such)
4. [ ] Set persist.log.tag.ccci_exp to "" (guess, documented as such)
5. [ ] Set persist.log.tag.ccci_fsm to "" (guess, documented as such)
6. [ ] Unmount /sys/kernel/debug (if still mounted)
7. [ ] Delete /data/local/tmp/test2_probe.sh
8. [ ] Delete /data/local/tmp/test2b_probe.sh
9. [ ] Delete /data/local/tmp/at_probe_out.txt
10. [ ] Delete /data/local/tmp/probe2_out.txt

**Awaiting approval before executing restoration.**
