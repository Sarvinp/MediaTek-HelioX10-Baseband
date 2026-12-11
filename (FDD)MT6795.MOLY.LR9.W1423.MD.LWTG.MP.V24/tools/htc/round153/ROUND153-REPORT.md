# Round 153 — ITelephony map extracted; iccExchangeSimIO=76;
# brute-force replies constant — needs exact marshal (modem-ver-153)

## Achieved
1. Pulled boot.oat (62MB) to PC; wrote a minimal DEX parser
   (string/type/field/method ids + class_data + encoded_array).
2. Extracted ITelephony$Stub's full TRANSACTION map (114
   entries) → txn_map.txt:
     72 iccOpenLogicalChannel, 73 iccCloseLogicalChannel,
     74 iccTransmitApduLogicalChannel, 75 iccTransmitApduBasicChannel,
     76 iccExchangeSimIO, 106 iccOpenLogicalChannelWithSW,
     107 iccExchangeSimIOUsingSlot, 108 iccExchangeSimIOExUsingSlot,
     110/111/112 UsingSlot variants, 105 getIccAtr ...
3. Method signatures: iccExchangeSimIO -> byte[] (B,B,B,I,B,I).
4. Dumped ITelephony$Stub.onTransact's full 7700B instruction
   stream and located the outer sparse-switch payload (keys
   1..112 ascending, 114 entries) — txn 76 branch = 0x844
   (a nested sparse-switch on an argument; its payload decode
   needs precise DEX disassembly — my mini-decoder kept
   misaligning; parked).

## Brute-force status
`service call phone 76 i32×6` permutations: replies constant
per permutation-family (0xc190 / 0x6f / 0xf958 / 0x826a / 0000)
— never a data-bearing success. Args misalign with the stub's
read sequence (byte/int padding), so real SIM IO isn't being
issued. The 5 successful iccIO's seen in logcat come from the
phone process itself (SimRecords), not from outside.

## Honest assessment + next session plan
The binder path needs ONE missing piece: the exact
unmarshal order inside Stub's case-76. Two ways:
a. Finish the case-76 sub-switch payload decode (find its
   payload offset correctly — likely right after the outer
   switch's table, misaligned by my reader), read the
   invoke-static Parcel.readByte/readInt sequence in order →
   build the exact 'service call' i32 sequence.
b. Use MTK's OWN tester: CdsExample/ATCI apps absent, but
   `am instrument` on a real APK we sideload (signed test app
   calling TelephonyManager iccIO with READ_PHONE_STATE grant)
   — needs an APK build (possible on PC, no device risk).
Both are offline tasks; no MD risk. Phone untouched (r97 READY).

## Artifacts
boot.oat (PC), txn_map.txt, method_sigs.txt,
onTransact-insns.bin, sparse-map.json, disasm scripts.
