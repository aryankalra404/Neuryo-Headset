# Rev B assembly notes

JLCPCB assembles both sides from the order folder [review/order-draft-do-not-order/](review/order-draft-do-not-order/): Gerbers and drill in `gerber-and-drill/`, [bom-jlc.csv](review/order-draft-do-not-order/bom-jlc.csv) and [cpl-jlc.csv](review/order-draft-do-not-order/cpl-jlc.csv) (97 parts, the same in both). The parts in [bom-hand.csv](review/order-draft-do-not-order/bom-hand.csv) are not assembled by JLCPCB: U6 (XIAO), J1, J6, J7, J10–J19, JP1 and TP1.

## Check in JLCPCB's placement preview (before paying)
`cpl-jlc.csv` carries KiCad's angles as exported; no part is pre-rotated. The 11 Nov review expects JLCPCB's viewer to show these parts turned. For each one, compare pin 1 in the preview with the position below and rotate it there if it is wrong. Tick **"Confirm Parts Placement"** when ordering. "Expected" is a prediction from a community rotation table and the bottom-side rule (180° minus KiCad's angle); it is **Unverified** until the preview shows it. Positions are mm from the board's top-left corner, y down; Mid X/Y are the same points in the CPL file's frame.

| # | Part | Side | CPL angle | Expected in preview | Correct pin 1 / orientation | CPL Mid X, Mid Y |
|---|---|---|---|---|---|---|
| 1 | **D6** (SD05T1G) | Bottom | 0 | 180 | **Cathode on the VBAT pad at (72.29, 22.30), the pad nearer the board centre.** Reversed, it is a forward diode across the battery | 171.9011, −102.3036 |
| 2 | U4 (ADS1299-4) | Top | 0 | 270 | Pin 1 at the top of the left pad column, (33.68, 21.25), at the silkscreen dot | 138.0011, −105.0036 |
| 3 | U1 (LM27762) | Top | 180 | 90 | Pin 1 bottom-right, (69.20, 12.50) | 166.7511, −91.2536 |
| 4 | U3 (TPS7A20) | Top | 180 | 90 | Pin 1 bottom-right, (65.75, 20.55), on the C10 side | 162.9511, −99.6036 |
| 5 | D1–D5 (TPD4E1B06) | Top | 0 | 180 | Pin 1 top-left, x = 17.15; y = 5.60, 14.35, 24.35, 34.35, 43.10 | x 116.7511 |
| 6 | Q1 (2N7002) | Top | 0 | 270 | The single pin (drain) toward the right edge, (76.0, 3.4); gate top-left | 173.5011, −83.4036 |
| 7 | R45 (330 Ω) | Bottom | 135 | 45 | Along the CS diagonal, pads at (66.10, 26.03) and (64.90, 24.83) (a resistor: only the axis matters) | 164.0011, −105.4336 |

## XIAO ESP32-S3 (U6)
1. Solder the castellations with an iron. The XIAO pads have no paste, so the module sits flat.
2. Turn the board over. Solder BAT+ (VIN) and BAT− (GND) through their plated holes from the back. BAT− is the hole nearer the USB end.
3. Pad 25 (the module's GND copper) may stay unsoldered; pad 13 is the ground pin.
4. Pads 15–22 (JTAG, EN, USB test pads under the module) have no mask opening. Nothing is soldered there.

## Two boards, two jobs (6th pass, ADS1299-4)
Rev B carries the 4-channel ADS1299-4 ([docs/channel-decision.md](../../docs/channel-decision.md), sections 2 and 3b). Header pad 1 = P (+), pad 2 = N (−).

| Header | J18 | J17 | J16 | J15 | J19 | J10 | J11–J14 |
|---|---|---|---|---|---|---|---|
| Channel | ch 1 | ch 2 | ch 3 | ch 4 | REF (SRB2) | BIAS | ch 8–5 |
| Pod board | Fp1, pad 2 | Fp2, pad 2 | Fz, pad 2 | **eye (VEOG), pad 2** (was J13 on the 8-channel board) | M1, pad 1 | Fpz, pad 1 | **empty** |
| Bench board | header | header | header | header | header | header | **empty** |

- **Pod board:** no headers. Solder each electrode lead into its header's pad 2; M1 into J19 pad 1 (REF; pad 2 is the unconnected SRB2_HDR) and Fpz into J10 pad 1 (BIAS; pad 2 is GND), as before. The eye lead goes into **J15 pad 2**. The Pz and M2 leads are not fitted.
- **Bench board:** fit headers J10 and J15–J19, so its four channels can be rewired between sessions (Study 1 tests 3, 5 and 6, the head-ECG test; decision doc 3b).
- **J11–J14 stay empty on both boards, with nothing plugged in.** They lead to IN5–IN8, which the ADS1299-4 does not use and cannot switch off in software. On Rev B they float behind 2.2 kΩ (TI asks for unused inputs tied to AVDD; CHANGES W3).
- ECG on the bench board: the two chest pads on the P and N pads of one of ch 1–4, with SRB2 cleared on that channel (CHnSET bit 3; the firmware writes SRB2 closed on all four, so this needs a firmware change for that session).

## Bench board (first bring-up)
- Remove Q1 (the USB interlock, top-right corner) by hand and keep it.
- Flash the bench build: `pio run -e xiao_esp32s3_bench -t upload`. It prints "BENCH BUILD: interlock ignored, not for use on a person".
- Inputs shorted, or on a signal generator. **Never on a person.**
- Probe points: MISO (TP7, bottom), DRDY (TP8, top), AEN (TP9, bottom); SCLK, MOSI and CS on R43, R44 and R45.

## Battery
- Before the first plug-in, check each cell's lead polarity against the "+" mark beside J1 with a multimeter. The board has no reverse-polarity protection.

## Electrodes
- Electrodes go on the **−** hole (pad 2) of channels 1–4 (J18, J17, J16, J15).
- Leave the **+** holes of channels 1–4 empty, J10 pin 2 (GND), and all of J11–J14.
- The 8-channel layout (ch 1–7 on the − holes, ECG on ch 8 +/−) is history: git tag `rev-b-8ch`, CHANGES 6th pass.

## In the pod
- Fix the XIAO's antenna at the rear of the pod, away from the electrode leads.
- USB is never plugged in while the headset is worn. The interlock stops recording; it does not isolate the wearer.
