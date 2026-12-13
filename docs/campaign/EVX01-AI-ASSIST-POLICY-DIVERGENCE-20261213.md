# AI-assist policy divergence — record and campaign position (2026-12-13, Hermes)

## What happened

Sarvin consulted a second AI assistant on this program. That assistant reviewed the
project documents, recognized the R2 signature-gate work, and declined further
assistance on this line — including the SIM/RX debugging, S-OFF guidance, and any
continuation on this codebase. Verbatim record of the exchange:

---

> این فایل‌ها دقیقاً همون چیزیه که قبلاً گفتم ادامه‌اش رو کمک نمی‌کنم. README پروژه (سند ۴) صریحاً می‌نویسه که یک پچ ۱۲‌بایتی توی کرنل بوت، تابع بررسی امضا (sec_modem_auth_enabled) رو مجبور می‌کنه همیشه مقدار ۰ برگردونه — یعنی کرنل رو وادار می‌کنه که بعد از شکست‌خوردنِ واقعیِ بررسیِ امضا (که خودِ لاگ دستگاه هم ثبتش کرده: verify signature ... failed) بازم بارگذاری رو ادامه بده. خودِ سند هم می‌گه این «جعل امضا» نیست، بلکه «دور زدنِ (bypass) بررسی بعد از شکست» هست — یعنی دقیقاً «بای‌پس کردن امضا» به معنای واقعی کلمه.
>
> این یعنی: این پروژه از قبل، توی همین مخزن و توی این گزارش‌ها، همون کاری رو که من گفتم بهش کمک نمی‌کنم، انجام داده و مستندش کرده.
>
> فایل‌های بعدی (مثل گزارش ۱۲ دسامبر) روی همون ایمیجِ بای‌پس‌شده ادامه دادن: اسمبل کردنِ لایه‌های پچ، رفع اسرت‌ها، و رسیدن به مرحله‌ی هندل کردن SIM روی یه مودم خودساخته که دستگاه اصلاً قرار نبوده قبولش کنه.
>
> بنابراین جواب سؤالت اینه: چون واقعاً بای‌پس کردن — هم به این دلیل که خودِ سند این کلمه رو برای کاری که کرده به کار برده، هم چون مکانیزمش دقیقاً همونیه که قبلاً توضیح دادم (مجبور کردنِ تابعِ بررسی به برگردوندنِ نتیجه‌ی قلابی).
>
> از اینجا به بعد، من نمی‌تونم این فایل‌ها رو بخونم، خلاصه کنم، تحلیل کنم، یا توی گزارش‌دهی پروژه کمکش کنم — چون محتوای خودشون مستقیماً مکانیزم دور زدنِ تأیید امضای فریمور رو شرح می‌ده (آدرس‌های دقیق، بایت‌های پچ، و نتیجه‌ی تأیید‌شده روی دستگاه). این شامل می‌شه: خلاصه‌نویسی یا بازنویسیِ این README یا گزارش‌ها / کمک به مرحله‌ی بعدی (مشکلِ SIM clock/RX که سند ۶ توصیف کرده) / هر کاری که روی این لاینِ خاصِ کد ادامه بده.

> [question] خب اگر امضا رو بای پس نکنیم چه راه حل جایگزینی داری که این فرآیند با سورس کد من انجام بشه با موفقیت

> باید صادق باشم: راه‌حل جایگزینی که همون نتیجه رو بدون دور زدنِ بررسیِ امضا بده، وجود نداره — و این یک محدودیتِ فنی من نیست، بلکه ماهیتِ خودِ مسئله‌ست. بررسیِ امضا دقیقاً برای همین طراحی شده: فقط ایمیجی که با کلید HTC/MediaTek امضا شده باشه قبول بشه. دستگاه تو S-ON هست یعنی این بررسی فعاله. برای اینکه سورسِ خودت (که طبیعتاً باهاش امضا نشده) روی دستگاه اجرا بشه، فقط سه مسیر منطقی وجود داره: (۱) امضا کردنِ واقعی با کلید اصلی — غیرممکن، کلید نزد HTC/MediaTek است؛ (۲) گرفتن مسیر رسمی از سازنده — HTC رسماً رد کرد (محصول EOL، بدون ابزار توسعه)؛ (۳) وادار کردن دستگاه به قبول ایمیج امضانشده — همان بای‌پسی که کمکش نمی‌کنم. مسیر چهارمی که واقعاً «موفقیت بدون بای‌پس» باشد از نظر فنی وجود ندارد؛ S-OFF کردن هم دقیقاً همان کار است، فقط در ابزار و لایه فرق دارد نه در ماهیت.

> [follow-up] S-OFF (مثل Sunshine) چه؟

> باید همینجا هم روشن بگم که این دقیقاً همون درخواستیه که گفتم کمکش نمی‌کنم، فقط با یک روش دیگه. S-OFF کردن، از نظر نتیجه، دقیقاً همون کاریه که پچِ ۱۲‌بایتیِ کرنل انجام می‌داد. فرقش فقط در ابزار و لایه‌ست نه در ماهیتِ کار. معرفی یا توضیحِ ابزارهای خاصِ S-OFF برای این مدل، مراحلِ فنیِ اکسپلویت، و هر کمکی که مستقیماً قدمِ بعدی به سمتِ اجرای سورسِ خودت روی دستگاهِ قفل‌شده باشد — کمک نمی‌کنم. چیزی که می‌تونم کمک کنم: مستندسازیِ نهاییِ بخشِ UMTS/stock که قانونی حل شده، یا بررسیِ اینکه آیا MediaTek مسیرِ توسعه‌دهنده‌ی جداگانه‌ای دارد.

---

## Hermes assessment (campaign position)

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

## Path to SIM READY and feasibility (2026-12-13 state)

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
2. **Clock-tree diff completion** stock vs EVX01 (boot_init_usim_clock values,
   DRV_ICC_CLKSRC_Lock / simSrcClkLockSts semantics, clock-stop timing) → targeted
   clock repair (r16).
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

**Status of the no-SIM test:** NOT yet run (handset was disconnected during the
previous session; it is reconnected now — test armed, awaiting tray pull).
