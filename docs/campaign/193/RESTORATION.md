# Restoration Report
**Date:** 2026-10-26
**Folder:** modem-ver-193

## Restored

| Item | Before test | Set by test | Restored to | Method |
|------|-------------|-------------|-------------|--------|
| debug.mdlogger.Running | 0 (recorded in audit) | 1 | **0** | setprop |
| persist.log.tag | Unknown (not recorded) | 0x1f | **""** (empty) | setprop — documented as guess |
| persist.log.tag.ccci_exp | Unknown (not recorded) | 1 | **""** (empty) | setprop — documented as guess |
| persist.log.tag.ccci_fsm | Unknown (not recorded) | 1 | **""** (empty) | setprop — documented as guess |
| /data/local/tmp/test2_probe.sh | Did not exist | Created | **Deleted** | rm |
| /data/local/tmp/test2b_probe.sh | Did not exist | Created | **Deleted** | rm |
| /data/local/tmp/at_probe_out.txt | Did not exist | Created | **Deleted** | rm |
| /data/local/tmp/probe2_out.txt | Did not exist | Created | **Deleted** | rm |

## Not fully restored

| Item | Status | Reason |
|------|--------|--------|
| debugfs mount at /sys/kernel/debug | Still mounted | `umount` returned "Device or resource busy" — another process is using it. This is a non-persistent mount that clears on reboot. Does not affect modem behavior. |

## Note on persist.* property restoration

The persist.log.tag, persist.log.tag.ccci_exp, and persist.log.tag.ccci_fsm
properties were reset to empty string ("") as a reasonable MTK default.
The original values were NOT recorded before the test changed them.
If the original values were non-empty, they cannot be recovered without
a factory reset. The empty-string values are functionally equivalent to
"no debug logging" which is the typical default state.

## Verification (post-restoration)

```
debug.mdlogger.Running: 0
persist.log.tag: ''
persist.log.tag.ccci_exp: ''
persist.log.tag.ccci_fsm: ''
debugfs: still mounted (busy, clears on reboot)
temp files: NONE (cleaned)
```
