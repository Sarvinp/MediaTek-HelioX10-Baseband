# Round 163 conclusion addendum (modem-ver-163)

## NVD_DATA verified INTACT
r125 backup (134 files) vs current phone: 131 identical, 3
changed are runtime counters (ER1A/MT03/MT04). The NVD store
is NOT the problem — our earlier CALIBRAT work was the right
directory.

## The EL08_000 mystery
Phone's EL08_000 (16258B, master RF cal candidate) has a
DIFFERENT header shape ('01000000010000000300000005000000'
= versioned record: 1,1,3,5...) than the MIPI family
('03000200...'). No match anywhere in the backup image →
this specific blob's factory original isn't in the modem
image either.

## FINAL STATE after restoring 74 factory-cal records
wrevent_mipi.c:529 persists. The restored records have
correct headers + genuine HTC payload, but the DSP FMC walk
still fails. Interpretation: the records the DSP needs were
populated by HTC's FACTORY test equipment with values tied
to THIS physical RF unit (antenna, PA trim, temperature
compensation) — and those specific records (likely the ones
that remain near-zero even in the backup, e.g. EL09, EL0J,
EL43-46, UL13-1A) were lost from the nvram partition before
any backup we possess.

The backup the user provided is the radio FIRMWARE package
(modem image + mddb), which embeds only the INSTALLER's
default cal payload — not the per-unit factory sweep results.

## Nothing further is recoverable by software on this device.
Status: phone stable on b13 + debug=1 with the best available
cal restored. All reports committed (r163: this addendum).
