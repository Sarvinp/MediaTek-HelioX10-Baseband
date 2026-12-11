# ============================================================
# ردیابی کامل خطای :105 (2,1,0)
# ============================================================

## آدرس سمبل‌های کلیدی

| سمبل | آدرس | اندازه |
|---|---|---|
| mipi_subfreq_pre_scan | 0x001eb961 | 130 |
| ephy_rf_setRFMipiDataTable | 0x001ec881 | 696 |
| EPHY_ErrorCheck_SubFreq_Zero | 0x001ece1d | 32 |
| EPHY_ErrorCheck_SubFreq_Max | 0x001ece3d | 32 |
| EPHY_ErrorCheck_Data_Seq_Type | 0x001ecdbd | 32 |
| mipi_combine_data | 0x001eb9e5 | 116 |
| mipi_sch_trx_subband_evt_data_configure_process | 0x001ebb5d | 676 |
| LTE_MIPI_BYPASS_FEATURE_ENABLE | 0xf31e1ac6 | 2 |
| LTE_MIPI_ENABLE | 0xf277f140 | 2 |
| LTE_MIPI_TX_DATA_TABLE | 0xf27ad8e0 | 60 |
| LTE_MIPI_RX_DATA_TABLE | 0xf27924bc | 60 |
| LTE_MIPI_BYPASS_TX_DATA_TABLE | 0xf2799114 | 24 |
| lteBandIndArray | 0xf277f41a | 30 |

---

## ۱. ردیابی پارامترهای SubFreq_Zero

### کد wrapper (آدرس 0x1ece1c):

```assembly
Disassembly of section ROM:
001ece1c <EPHY_ErrorCheck_SubFreq_Zero>:
  1ece1c:	b507      	push	{r0, r1, r2, lr}
  1ece1e:	3101      	adds	r1, #1
  1ece20:	2200      	movs	r2, #0
  1ece22:	4603      	mov	r3, r0
  1ece24:	9100      	str	r1, [sp, #0]
  1ece26:	9201      	str	r2, [sp, #4]
  1ece28:	2269      	movs	r2, #105	; 0x69
  1ece2a:	4802      	ldr	r0, [pc, #8]	; (1ece34 <EPHY_ErrorCheck_SubFreq_Zero+0x18>)
  1ece2c:	4902      	ldr	r1, [pc, #8]	; (1ece38 <EPHY_ErrorCheck_SubFreq_Zero+0x1c>)
  1ece2e:	f20d eb54 	blx	3fa4d8 <__kal_assert_fail_ext_veneer>
  1ece32:	bd0e      	pop	{r1, r2, r3, pc}
  1ece34:	006fd42a 	.word	0x006fd42a
  1ece38:	006fd3d9 	.word	0x006fd3d9
001ece3c <EPHY_ErrorCheck_SubFreq_Max>:
  1ece3c:	b507      	push	{r0, r1, r2, lr}
  1ece3e:	3101      	adds	r1, #1
  1ece40:	4603      	mov	r3, r0
  1ece42:	e88d 0006 	stmia.w	sp, {r1, r2}
```

### نگاشت پارامترها:

wrapper SubFreq_Zero(arg0, arg1, arg2):

- para0 = arg0 (اولین پارامتر، ذخیره در r3)
- para1 = arg1 + 1 (دومین پارامتر، ذخیره در stack[0])
- para2 = 0 (ثابت، ذخیره در stack[4])

### فراخواننده: pre_scan (mipi_subfreq_pre_scan)

pre_scan SubFreq_Zero را صدا می‌زند با:

- r0 = r8 (pre_scan arg3 = نوع اسکن)
- r1 = r5 (pre_scan arg2 = band slot)

پس:
- para0 = r8 = نوع اسکن (0=RX، 1=TX، 2=BYPASS)
- para1 = band slot + 1
- para2 = همیشه 0 (فرکانس صفر)

### تفسیر (2, 1, 0):

| پارامتر | مقدار | معنی |
|---|---|---|
| para0 | 2 | نوع اسکن = 2 = BYPASS scan |
| para1 | 1 | band slot index 0 + 1 = اولین slot |
| para2 | 0 | فرکانس صفر |

---

## ۲. گیت BYPASS

### کد گیت (از ELF):

```assembly
Disassembly of section ROM:
001ec8d0 <ephy_rf_setRFMipiDataTable+0x50>:
  1ec8d0:	2d0e      	cmp	r5, #14
  1ec8d2:	d1e9      	bne.n	1ec8a8 <ephy_rf_setRFMipiDataTable+0x28>
  1ec8d4:	4b86      	ldr	r3, [pc, #536]	; (1ecaf0 <ephy_rf_setRFMipiDataTable+0x270>)
  1ec8d6:	881b      	ldrh	r3, [r3, #0]
  1ec8d8:	2b01      	cmp	r3, #1
  1ec8da:	d10f      	bne.n	1ec8fc <ephy_rf_setRFMipiDataTable+0x7c>
  1ec8dc:	4e85      	ldr	r6, [pc, #532]	; (1ecaf4 <ephy_rf_setRFMipiDataTable+0x274>)
  1ec8de:	2500      	movs	r5, #0
  1ec8e0:	4f85      	ldr	r7, [pc, #532]	; (1ecaf8 <ephy_rf_setRFMipiDataTable+0x278>)
  1ec8e2:	f04f 0818 	mov.w	r8, #24
  1ec8e6:	fb08 7105 	mla	r1, r8, r5, r7
  1ec8ea:	b2aa      	uxth	r2, r5
  1ec8ec:	2302      	movs	r3, #2
  1ec8ee:	f856 0f04 	ldr.w	r0, [r6, #4]!
  1ec8f2:	3501      	adds	r5, #1
  1ec8f4:	f7ff f834 	bl	1eb960 <mipi_subfreq_pre_scan>
  1ec8f8:	2d05      	cmp	r5, #5
  1ec8fa:	d1f4      	bne.n	1ec8e6 <ephy_rf_setRFMipiDataTable+0x66>
  1ec8fc:	4620      	mov	r0, r4
  1ec8fe:	f7ff fd59 	bl	1ec3b4 <mipi_dram_addr_composite>
```

### تحلیل گیت:

1. literal pool در 0x1ecaf0 = 0xf31e1ac6 = آدرس LTE_MIPI_BYPASS_FEATURE_ENABLE
2. مقدار u16 از آن آدرس خوانده می‌شود
3. مقایسه با 1: اگر == 1 وارد bypass loop، اگر != 1 رد شو

---

## ۳. حلقه BYPASS pre_scan

```assembly
Disassembly of section ROM:
001ec8dc <ephy_rf_setRFMipiDataTable+0x5c>:
  1ec8dc:	4e85      	ldr	r6, [pc, #532]	; (1ecaf4 <ephy_rf_setRFMipiDataTable+0x274>)
  1ec8de:	2500      	movs	r5, #0
  1ec8e0:	4f85      	ldr	r7, [pc, #532]	; (1ecaf8 <ephy_rf_setRFMipiDataTable+0x278>)
  1ec8e2:	f04f 0818 	mov.w	r8, #24
  1ec8e6:	fb08 7105 	mla	r1, r8, r5, r7
  1ec8ea:	b2aa      	uxth	r2, r5
  1ec8ec:	2302      	movs	r3, #2
  1ec8ee:	f856 0f04 	ldr.w	r0, [r6, #4]!
  1ec8f2:	3501      	adds	r5, #1
  1ec8f4:	f7ff f834 	bl	1eb960 <mipi_subfreq_pre_scan>
  1ec8f8:	2d05      	cmp	r5, #5
  1ec8fa:	d1f4      	bne.n	1ec8e6 <ephy_rf_setRFMipiDataTable+0x66>
  1ec8fc:	4620      	mov	r0, r4
  1ec8fe:	f7ff fd59 	bl	1ec3b4 <mipi_dram_addr_composite>
```

حلقه ۵ تکرار دارد (r5=0..4)، هر تکرار یک BYPASS data table را پردازش می‌کند.
با pre-increment، تکرار k به BYPASS_TX_DATA_TABLE[k+1] دسترسی دارد.

---

## ۴. مقدار کامپایل‌شده متغیر bypass

آدرس: 0xf31e1ac6

بخش: .bss (type=NOBITS)
این متغیر در .bss است = کامپایل‌شده 0 (صفر init)
PROOF: متغیر در .bss قرار دارد، نه در .data.
این اثبات می‌کند که کامپایلر مقدار 0 را دیده است.
(اگر 1 بود، در .data قرار می‌گرفت با بایت‌های 01 00)

---

## ۵. تمام ارجاع‌ها به متغیر bypass

تعداد ارجاع در literal pool: 13

| # | آدرس فایل | تابع شامل |
|---|---|---|
| 1 | 0x1f1fc4 | ? |
| 2 | 0x1f3808 | ? |
| 3 | 0x1f3df4 | ? |
| 4 | 0x1f422c | ? |
| 5 | 0x1f45d8 | ? |
| 6 | 0x1f4860 | ? |
| 7 | 0x1f4af0 | ? |
| 8 | 0x1f4c28 | ? |
| 9 | 0x1f5128 | ? |
| 10 | 0x48b844 | ? |
| 11 | 0x8669dc | ? |
| 12 | 0xc08708 | ? |
| 13 | 0xca8a18 | ? |

---

## ۶. محتوای BYPASS_TX_DATA_TABLE[1]

  BYPASS_TX_DATA_TABLE[0] = 0xf39a8744 = LTE_BandNone_MIPI_BYPASS_TX_DATA
  BYPASS_TX_DATA_TABLE[1] = 0xf2792ee8 = LTE_Band38_MIPI_BYPASS_TX_DATA
  BYPASS_TX_DATA_TABLE[2] = 0xf279cdf4 = LTE_Band40_MIPI_BYPASS_TX_DATA
  BYPASS_TX_DATA_TABLE[3] = 0xf27943a4 = LTE_Band41_MIPI_BYPASS_TX_DATA
  BYPASS_TX_DATA_TABLE[4] = 0xf39a8744 = LTE_BandNone_MIPI_BYPASS_TX_DATA
  BYPASS_TX_DATA_TABLE[5] = 0xf39a8744 = LTE_BandNone_MIPI_BYPASS_TX_DATA

---

## ۷. واقعیت‌ها و فرضیه‌ها

### واقعیت‌های اثبات‌شده

1. خط 105 = SubFreq_Zero (فرکانس صفر) در ephy_rf_error_check.c
2. para0 = 2 = نوع اسکن = BYPASS scan (از movs r3,#2 در 0x1ec8ec)
3. para1 = 1 = band slot 0 + 1 (اولین slot در bypass loop)
4. para2 = 0 = فرکانس صفر (SubFreq_Zero همیشه 0 گزارش می‌دهد)
5. LTE_MIPI_BYPASS_FEATURE_ENABLE در .bss = کامپایل‌شده 0
6. بypass pre_scan روی BYPASS_TX_DATA_TABLE[1..5] اجرا می‌شود
7. تمام جدول‌های DATA اصلی (TX/RX) بررسی شدند: بدون freq=0
8. literal pool در 0x1ecaf0 = 0xf31e1ac6 = &BYPASS_FEATURE_ENABLE تایید شد
9. متغیر bypass توسط حداقل ۱۰ تابع مختلف در ROM مرجع می‌شود

### فرضیه‌ها (تأیید نشده)

1. NVRAM مقدار 1 را در متغیر bypass می‌نویسد (از رکورد قبلی)
2. EPHY_RF_READ_NVRAM_DATA_ALL مقدار را از NVRAM می‌خواند و به متغیر می‌دهد
3. رکورد NVRAM از build‌های قبلی (با bypass=1) باقی مانده است
4. یک تابع دیگر مقدار را به 1 تغییر می‌دهد

### شواهد مفقود

- مقدار runtime متغیر bypass (نیاز به memory read یا CCCI debug)
- محتوای رکورد NVRAM برای bypass feature
- شماره LID دقیق برای bypass feature در NVRAM
- اینکه آیا پاک کردن رکورد NVRAM مشکل را حل می‌کند
- محتوای واقعی جدول‌های bypass در حافظه runtime

---

## ۸. گام‌های بعدی پیشنهادی

1. خواندن مقدار runtime متغیر bypass (از طریق CCCI debug یا ATCI)
2. پیدا کردن و خواندن رکورد NVRAM برای bypass feature
3. اگر مقدار 1 باشد: پاک کردن رکورد NVRAM و راه‌اندازی مجدد
4. اگر مقدار 0 باشد: مشکل از جای دیگری است و نیاز به تحلیل بیشتر دارد
