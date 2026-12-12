# Rev B firmware (XIAO ESP32-S3)

The upstream Low-Cost-EEG firmware (`../../low-cost-eeg/Software/Firmware_Platformio_Project`), changed for the rev B board. The table of changes is in [../CHANGES.md](../CHANGES.md#firmware-2nd-pass) (F1–F6).

**Same as upstream:**
- BLE name `ESP32_EEG_DATA`, service and data characteristic UUIDs
- 28-byte packets (counter, 3 status bytes, 8 channels × 3 bytes), 8 packets per notify. On the 4-channel build (6th pass) channels 5–8 are sent as zeros
- 500 SPS, gain 24, BOOT button turns lead-off detection off

The upstream receiver works unchanged.

**Different:**
- **Chip and channel count** (6th pass, 12 Dec 2026, [docs/channel-decision.md](../../../docs/channel-decision.md)). Build flag `ADS_CHANNELS`, default **4**, for the ADS1299-4PAGR now on the BOM: ch 1 Fp1 (J18), ch 2 Fp2 (J17), ch 3 Fz (J16), ch 4 eye/VEOG (J15); Pz, M2 and ECG are not wired. `pio run -e xiao_esp32s3_8ch` (`ADS_CHANNELS=8`) is for the 8-channel ADS1299IPAGR (git tag `rev-b-8ch`; history map ch 1 Fp1, ch 2 Fp2, ch 3 Fz, ch 4 Pz, ch 5 M2, ch 6 eye, ch 7 free, ch 8 ECG). What the flag changes: ID check (low 5 bits 0x1C for 4 channels, 0x1E for 8), frame read (15 bytes or 27), CH1SET–CH4SET only (no ECG channel), BIAS_SENSN 0x0F, LOFF_SENSP 0x01, LOFF_SENSN 0x0F (8 channels: 0x7F, 0x81, 0xFF). A chip that does not match the build is not started, and the serial log says which build it needs.
- **Electrode wiring.** Electrodes go on the **−** pins of channels 1–4 (8-channel build: 1–7). The reference (M1) goes on REF, which is wired to SRB2. Leave the + pins empty. On the 4-channel chip nothing may be connected to J11–J14 (ch 8–5): the -4 cannot switch those inputs off. 8-channel build only: channel 8 is differential, ECG goes on + and −. For ECG on the 4-channel chip, use one of ch 1–4 in a separate bench session with SRB2 (CHnSET bit 3) cleared on that channel.
- **Sign.** The ADS1299 measures P − N, so the head channels read (reference − electrode). Invert them on the host.
- **USB.** While USB is plugged in the analog side has no power (interlock), and the firmware leaves the ADS1299 alone. Unplug USB to record. Serial output is there for debugging while USB is connected.
- **Bench build** (4th pass): `pio run -e xiao_esp32s3_bench` ignores USB_SENSE and starts the ADS1299 on USB, for a bench board with Q1 removed, inputs shorted or on a signal generator. It says `BENCH BUILD: interlock ignored, not for use on a person` at boot and in the status string. Never on a person ([../ASSEMBLY.md](../ASSEMBLY.md)).
- **RESET** (4th pass): D10 pulses the ADS1299 RESET pin low for 10 µs (open-drain, never driven high) before the RESET command.
- **Status characteristic.** UUID `5c3a1f2e-8d4b-4f6a-9e21-7b0c6d9a4e13`, read or notify, every 10 s. Example: `usb=0 ads=1 id=3E vbat=3912 i2c=57 68`. `ads=1` only if the ID register read as the chip the build is for (4th pass; 6th pass: the ADS1299-4 or the ADS1299 by `ADS_CHANNELS`); otherwise `ads=0` with the ID that was read.
- **I²C.** The bus is scanned at boot. MAX30102 is at 0x57 and BMI270 at 0x68/0x69. There are no drivers for them yet.

## Build
```
pio run -e xiao_esp32s3        # PlatformIO, espressif32 ~6.13.0, board seeed_xiao_esp32s3; 4-channel ADS1299-4
pio run -e xiao_esp32s3_bench  # bench build (see above), 4-channel
pio run -e xiao_esp32s3_8ch    # 8-channel ADS1299 (tag rev-b-8ch, or a board reworked to 8 channels)
pio run -t upload  # XIAO on USB
```

## Status
- **Compile:** all three environments (`xiao_esp32s3`, `xiao_esp32s3_bench`, `xiao_esp32s3_8ch`) build with **0 errors and 0 warnings** (12 Dec 2026, 6th pass; PlatformIO, espressif32 6.13.0, Arduino core 2.0.17). RAM 13.9 % (45 kB), flash 28.1 % (938 kB of 3.3 MB). The verbose build shows `-DADS_CHANNELS=8` on both `main.cpp` and `ADS1299.cpp` in the 8-channel env, so the library and the sketch agree.
- **6th pass:** `ADS_CHANNELS` flag for the 4-channel ADS1299-4 (default) and the 8-channel ADS1299 (CHANGES F15). **Gain is still 24** (CHnSET 0x68), while decision D29 says 12 for analysed recording: not changed here, to settle at bring-up.
- **5th pass:** clean ADS1299 restart after USB plug-in then unplug (`adsStarted` flag, sequence in a comment in `loop()`), 150 ms wait for the internal reference after the CONFIG3 write, CONFIG3 = 0xEE (BIAS_MEAS cleared). CHANGES F10–F12. Log: [build-log.txt](build-log.txt).
- **Bench test:** not done (no board yet). On the first board, in order:
  1. Rails come up with the switch on and USB unplugged.
  2. Rails go off when USB is plugged in.
  3. ADS1299 ID: low 5 bits 0x1C on the ADS1299-4 (0x1E on the 8-channel ADS1299, which reads 0x3E).
  4. Shorted-input noise.
  5. Lead-off flags.
  6. Alpha with eyes closed.
