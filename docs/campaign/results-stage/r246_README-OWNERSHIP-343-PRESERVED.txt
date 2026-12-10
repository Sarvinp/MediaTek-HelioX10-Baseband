OWNERSHIP NOTICE — modem-ver-246/ (Hermes, 2026-11-10 15:1x)
=============================================================
OwnBuild: phase-343-wrevent529-rca (Hermes verdict FAIL-BOOT banked).

2026-11-10 15:1x: OWNERSHIP of modem-ver-246/ TRANSFERRED per the 12:5x
collision precedent (newest USER instruction supersedes): the USER FULL-AUTO
direct dispatch (phase-340-t4b-dfsr-capture, opencode PID 9624, task script
tools/opencode_phase340_task.sh, launched 15:00:48) delivers ITS r246
(T4-B DFSR/PC capture build on the r245 lineage) INTO THIS FOLDER.

The FLASHED phase-343 r246 (img bed042af79e160fd0a6ca7d2e72b5134) record is
PRESERVED at alt-r246-phase343-flashed/ (img+elf+payload+DB+md5 table+
FLASH_CLEARANCE+REPORT+flash logs+verdict pulls, hashes re-verified EXACT).
That build was flashed by Hermes 15:04, verdict = FAIL-BOOT (NEW class:
MD exception type(6) Fatal-error-task, code1=521 code2=5109977, offender SIM;
ZERO :529 AND ZERO :387 frames = patch mechanically worked, semantics wrong),
STOP rule executed, device rolled back to anchors r206b cbddd922 + stock HTW
DB 5353d505 at 15:09 (expected type(4)/3661119 signature verified at t=71).
Full record: agent-bridge/STATUS.md 15:0x-15:1x hermes lines + INBOX 15:1x.

FLASH LAW: Hermes flashes by EXACT md5 from each build's own 00_md5s.txt —
never by filename. The NEW T4-B r246.* files may overwrite the old names
safely; the flashed phase-343 record lives in alt-r246-phase343-flashed/.
