# Round 130 — Route 2 (AD-side AID injection): Attempted, Blocked at 3 Layers (modem-ver-130)

## Goal
Read EF_DIR via the working SIM_IO path from Java (root), get the
real USIM AID, inject into the framework's UiccCard app record so
the 6A82 open-loop stops.

## Tooling built (reusable)
- JDK 17 portable: D:/htc-modem/modem-ver-130/jdk17/jdk-17.0.20.1+1/
- android-22 stub jar: androidjar/android-22.jar
- r8 dexer: r8.jar (16628796B, sha 59753e70…; flaky download, resume loop works)
- Working pipeline: javac(-source 8, android-22 bootclasspath) → D8 →
  app_process /system <Class> — compiles and RUNS on the phone.

## Blocked at 3 layers (each diagnosed)
1. UiccController.getInstance → "can't be called before make()"
2. make(ctx, CI[]) with dynamic-proxy CI → make ran! But UiccController
   ctor registers a receiver via ActivityManager → SecurityException
   "Unable to find app for caller" (our process isn't a real app).
3. 'service call iphonesubinfo' blind sweep → IMSI txns return null
   (framework itself has no IMSI — consistent with the broken session).

## Conclusion
AID injection needs a REAL APK (build env unavailable) or an
mtk-ril.so binary patch (new multi-round campaign). Neither fits
this session.

## Route status after today
- Route 1 (NVD+stock): stock image boots on custom NVD → EPHY assert
  loop (RF cal mismatch); needs NVD analysis or raw-partition NVD
  restore (5MB nvram_readonly_backup.img exists, Aug 2026, pre-custom).
- Route 2 (AID injection): blocked at binder identity/build env.

## Phone state: r97 READY, stable throughout. All work committed.
