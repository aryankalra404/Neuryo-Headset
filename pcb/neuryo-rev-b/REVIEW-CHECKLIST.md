# Rev B review checklist

Nothing has been ordered. The planned professor review is not going to happen; the **self-review of 9 Dec 2026** below replaces it.

## Self-review summary (9 Dec 2026)

**Checked.** Every item below, against primary sources and the design files:
- TI datasheets: ADS1299 (SBAS499C), LM27762 (SNVSAF7C), TPS7A20 (SBVS338H), TPD4E1B06 (SLVSBQ8E).
- Espressif ESP32-S3 datasheet v2.2, and the XIAO ESP32-S3 schematic Seeed links from its wiki (titled XIAO ESP32-S3-Sense, KiCad V1.3, 10 Feb 2026).
- The Arduino-ESP32 2.0.17 / ESP-IDF sources installed with PlatformIO.
- The schematic, board, netlist, ERC/DRC reports and `main.cpp`.

ERC, DRC with schematic parity and the netlist export were rerun with kicad-cli 10.0.8, and both firmware environments were rebuilt.

**Changed** ([CHANGES.md, self-review](CHANGES.md#self-review-9-dec-2026)): the firmware only. The schematic, the board and the BOM are the 5th-pass files.
- **F13, a real firmware error.** The USB interrupt did not release SCLK and MOSI. They are SPI-peripheral outputs routed through the GPIO matrix, so clearing their output-enable bits had no effect. They stayed driven into the unpowered ADS1299 for about 20 ms on every plug-in. It now selects the plain-GPIO output first, as ESP-IDF's own `gpio_ll_output_disable()` does.
- **F14.** The ADS1299 now restarts after a USB_SENSE pulse shorter than 20 ms. Before, it stayed silent.
- **BOM, unchanged.** The 5th-pass parts stand, and all of them were in stock on 9 Dec. The JLCPCB test quote was made from the reference MPNs, so it picked the reference parts for R1, R9, R10, R11–R27 and C9/C33. JLCPCB has 0 of those Vishay resistors and only 6 of the Murata capacitor. For C2/C3/C49 it picked a Yageo equivalent. **Re-quote by uploading `bom-jlc.csv`, which carries the LCSC numbers** (CHANGES S1).
- **C50, needs your action.** The quote matched C50 to **C171819, a 10 nF part**. The BOM keeps the correct 100 nF C14663. **Fix that line in the JLCPCB quote.**

**What remains.**
- Hardware measurements: bring-up, the interlock, pod fit, battery leads, SW1 direction, the module pull-ups. Each item below says what to measure and the pass value.
- Order-time checks: stock, the C50 line, the placement preview, the Gerber viewer.
- One judgement call for later: the input resistors for patient fault current (section 8).

**Go / no-go: GO to order once the ADS1299 price is acceptable**, on these conditions. *6th pass (12 Dec): the price question is settled by fitting the 4-channel ADS1299-4PAGR (C2651574, $38.11) instead ([docs/channel-decision.md](../../docs/channel-decision.md), CHANGES 6th pass); the conditions below still apply:*
1. Correct C50 in the JLCPCB quote to C14663 (100 nF).
2. Re-quote from `bom-jlc.csv` (not from MPNs) and check in the cart that every line is in stock (all were on 9 Dec).
3. Go through the placement preview, D6 first (section 9).
4. Do the paper-fit print (section 9) before paying.

No board change is needed. The firmware fixes do not affect the order. Wearing the board on a person is a separate decision: see the section 8 recommendation.

Legend:
- **[x] Settled**: one-line finding and its source.
- **[ ] Needs hardware**: what to measure and the pass/fail value.
- **[ ] Open**: still to do, at order time or later.

## 1. Import fidelity (the base everything rests on)
- [ ] **Open (low risk). Sheet-by-sheet PDF comparison** of `baseline-import/` against `low-cost-eeg/Production_Files/PCB Schematic and Layout.pdf`. This visual comparison was not repeated. The machine checks agree: the same 118 references as the reference BOM, the imported board and schematic agree net for net, and the rev B netlist differs from the import only by the CHANGES entries (6.4 below).
- [x] **Settled. Imported footprints** (ADS1299 PAG0064A, LM27762 DSS0012B with its thermal pad and three vias, TPS7A20 DBV0005A, TPD4E1B06 DCK).
  - The analog-half footprints are the reference board's own, and that board was built, reflowed and recorded EEG (Final Report, ch. 5).
  - The U3 DBV pattern matches TI's land pattern pad for pad (11 Nov review, section 2).
  - The 11 malformed courtyards are an import artifact and are on the baseline too.
- [ ] **Needs hardware (pod). Stack-up** JLC04161H-7628, 1.6 mm, ENIG (CHANGES B12).
  - Nothing electrical depends on it: no controlled-impedance line is left.
  - ENIG is recommended for the XIAO's flat underside pads.
  - The pod documents do not state a board thickness. **Measure:** on the printed pod, a 1.6 mm board (or a 1.6 mm spacer) in the slot or clip. **Pass:** it seats without forcing.

## 2. Each change against its reason ([CHANGES.md](CHANGES.md))
- [x] **Settled. Change 1 (SRB2).**
  - Netlist: SRB2 = C31.1, R27.2, U4.18; U4.17 (SRB1) is unconnected; J19.2/D5.5 are on their own net SRB2_HDR.
  - Firmware: MISC1 0x00, CH1–7SET 0x68 (SRB2 closed), CH8SET 0x60. *6th pass, ADS1299-4 (default build): CH1–4SET 0x68 only.*
  - Bias and lead-off on the N inputs (BIAS_SENSN 0x7F, LOFF_SENSN 0xFF, LOFF_SENSP 0x81) are consistent with electrodes on the − pins. *6th pass, ADS1299-4: 0x0F, 0x0F, 0x01.* Confirm the lead-off flags at bring-up.
  - *Source:* `review/netlist.net`; `main.cpp`; ADS1299 datasheet register map.
- [x] **Settled. Change 2 (interlock): schematic, Q1 pinout and EN thresholds.**
  - Netlist: AEN = Q1.3 (D), R38.2, U1.8, U1.12, U3.3, TP9; VUSB = Q1.1 (G), R37, R39, XIAO 5V.
  - LM27762 EN: VIH 1.2 V, VIL 0.4 V, absolute maximum VIN (SNVSAF7C 5.1, 5.5).
  - TPS7A20 EN: VEN(HI) 0.9 V, VEN(LOW) 0.3 V, IEN 90 nA typical / 250 nA maximum. Its 500 kΩ "smart" pull-down is disconnected once VEN > VEN(HI) (SBVS338H 5.5, pin table).
- [x] **Settled. ★ LM27762 EN pull-up 100 kΩ.**
  - The datasheet still gives no EN input current (SNVSAF7C, EC table p. 5).
  - **The bound:** at VIN = 3.0 V, AEN stays above 1.2 V unless the two EN pins together leak more than about 17 µA. That is over three times the whole chip's 5 µA maximum shutdown current (ISD).
  - TPS7A20 EN (≤ 0.25 µA) and Q1's off-state leakage (a small-signal MOSFET; not re-read here) take little of that margin.
  - Before the TPS7A20 enables, its 500 kΩ makes AEN = 0.83 × VIN, already above its 0.9 V threshold. 100 kΩ is fine.
  - The bench check is in section 7 (Interlock): AEN at TP9.
- [x] **Settled, with a firmware fix. ADS1299 unpowered while the XIAO drives SPI on USB.**
  - The ADS1299 limits digital inputs to DVDD + 0.3 V, or 10 mA per pin when exceeded (SBAS499C 7.1, note 2).
  - With DVDD at 0 V, the 330 Ω of R43–R45 limits each line to about (3.3 − 0.6) / 330 ≈ 8 mA, under the limit.
  - The firmware now actually releases the lines (F13, see section 4), so this lasts microseconds, not 20 ms.
  - The plug-in edge: Q1 starts cutting the rails at VBUS ≈ 1–2.5 V, while USB_SENSE only reads high at VBUS ≈ 4.1 V. During that sub-millisecond rise the 330 Ω is the protection.
- [x] **Settled. Change 4.** Netlist: ADS_START = R36 (10 k to GND) + U4.38; ADS_RESET = R30 (10 k to DVDD) + U4.36 + XIAO D10; PWDN R31 and CLKSEL R29 are 10 k to DVDD. The datasheet asks for mode pins "through ≥10-kΩ resistors" (SBAS499C, Unused Inputs and Outputs). The firmware pulses D10 open-drain for 10 µs, then sends RESET and START by command (F2, F9).
- [ ] **Needs hardware. Change 5, does bias still work at 51 kΩ?** (The safety side is section 8.) **Measure:** record 60 s with the electrodes on, with BIAS on (CONFIG3 0xEE) and then off (PD_BIAS = 0, CONFIG3 0xEA). Compare the 50 Hz amplitude and the DC drift on channels 1–4 (1–7 on the 8-channel chip; on the -4 the bias is derived from 4 inputs, so a little less loop gain, decision doc section 4). **Pass:** with bias on, 50 Hz is no higher and the drift no larger than with it off. Otherwise, run with it off as the reference author did.
- [x] **Settled. ★ USB sense, the XIAO 5V pin voltage on USB.**
  - **There is no diode drop.** The XIAO's 5V header pin is the USB-C VBUS net itself. The Schottky (D2, LMBR4010BST5G) sits between VBUS and the module's VIN, and VBUS carries only 100 kΩ (R9) + 1 µF (C10) to GND.
  - So the 5V pin reads the host's VBUS: 4.4–5.25 V under the USB limits, giving 2.64–3.15 V on GPIO8 through 100 k / 150 k.
  - The ESP32-S3 needs VIH ≥ 0.75 × VDD = 2.48 V and allows at most VDD + 0.3 = 3.6 V. There is margin at both ends.
  - *Source:* Seeed schematic, sheet 4; ESP32-S3 datasheet Table 5-4.
- [x] **Settled. Battery divider and ★ GPIO3 (CS) strapping pin.**
  - GPIO1 is ADC1_CH0 (ESP32-S3 datasheet Table 2-8).
  - VIN / 2 is at most 2.1 V, within the ADC range at Arduino's default attenuation. The divider draws 9.5 µA.
  - GPIO3 picks the JTAG source only if EFUSE_STRAP_JTAG_SEL is burnt with the other JTAG eFuses at 0. All of them default to 0, and GPIO3 is then "Ignored" (datasheet section 3.4, Table 3-5).
  - Even if the eFuse were burnt, CS idles high through R28, which selects the default USB Serial/JTAG.

## 3. Layout items that need a human eye
- [ ] **Needs hardware (print). ★ Board is 77 × 50 mm.** **Measure:** print the pod (v7) and the board outline 1:1, or use a bare board. **Pass:**
  - Both mounting holes (Ø3.2 at 5, 5 and 5, 45 mm from the top-left) land on the pod bosses within 0.3 mm.
  - The clip at the right end holds the board edge without rocking.
  - The 2 mm wall plus 0.5 mm air holds around JP1's footprint, J1 and the XIAO.
- [x] **Settled. ★ U3 (TPS7A2033) area re-laid out.** Read from the board file.
  - **Caps:** C9 (DVDD out, 10 µF) is 2.0 mm from pin 5, and C10 (VIN in, 1 µF) is 2.65 mm from pin 1. TI asks only to "place input and output capacitors as close to the device as possible" (SBVS338H 7.4.1), and both meet the 1 µF minimum.
  - **DVDD path:** pin 5 → 0.5 mm F.Cu → C9 → via (59.5, 18.5) → 1.02 mm B.Cu to the existing DVDD vias. Netlist: DVDD = U3.5, C9, U4.48/50, R28–R31, C46, C47, TP4.
  - **GND return:** C9.2 → U3.4 ("No internal electrical connection" per the pin table, so tying it to GND is harmless) → U3.2 → via (67.2, 19.6) to the In1 GND plane → C10.2. That is 0.3–0.4 mm tracks, about 4.8 mm from C9 to the via.
  - DVDD only feeds the ADS1299's digital side, so the trace resistance and inductance do not matter at that current. No change is needed.
  - Note: DVDD follows VIN once the cell is below about 3.4 V. That is fine: ADS1299 DVDD runs from 1.8 to 3.6 V, and the dropout is at most 145 mV at 300 mA.
- [ ] **Needs hardware (pod). Battery entry at the right-hand end.** **Measure:** on the printed pod with the board fitted. **Pass:** the J1 plug inserts and its cable exits without bending tighter than about 5 mm, and the PCM12 actuator (about 1 mm past the edge) moves through its slot over its full travel.
- [ ] **Needs hardware. ★ SW1 "on" position.** **Measure:** with a multimeter, find the slider position that gives continuity between terminals 2 and 1. **Pass:** below 1 Ω in that position and open in the other. Mark that position "ON" on the silkscreen for rev C, and with a paint pen on these boards.
- [x] **Settled. SW1 rating, 0.3 A.**
  - The firmware leaves BLE at the default +9 dBm (Arduino SDK `CONFIG_BT_CTRL_DFT_TX_POWER_LEVEL_P9`), where the ESP32-S3 peaks at 193 mA at 3.3 V (datasheet Table 5-8).
  - Through the XIAO's buck, plus the analog side (tens of mA), the battery peak is about 0.25 A at worst (low cell). That fits 0.3 A with modest margin.
  - **Do not raise the TX power** (21 dBm peaks at 335 mA). With USB in, SW1 carries the 110 mA charge current (Seeed schematic).
- [x] **Settled. XIAO footprint.** Pads match Seeed's module PCB to about 0.02 mm. Pad 25 is GND. Pads 15–22 are copper only. BAT+/BAT− are plated through-holes (CHANGES R8, P1; 11 Nov review section 2).
- [x] **Settled. I²C lines on B.Cu over In2 (VIN/DVDD).** At 400 kHz with 4.7 kΩ pull-ups, the edges are hundreds of ns. A decoupled power plane is an adequate AC reference. The reference board routes its SPI over DVDD the same way.
- [x] **Settled (low risk). Stitching-via gaps (B10, 19 vias at x ≥ 56).**
  - These are all at the digital end. In1 stays a GND plane, DRC is clean, and 0 items are unconnected.
  - The vias only tie the outer pours together; nothing at x < 56 lost a via.
  - This is reasoning, not a field-solver check.
- [x] **Settled. Q1 land pattern.** KiCad SOT-23 against Nexperia: same pitch and row spacing, pads 0.2 mm larger (11 Nov review, section 2).
- [ ] **Needs hardware (print). No third mounting hole.** **Measure:** fit the board in the printed pod and press on the right-hand end (J1/SW1) with a finger, as when plugging the battery. **Pass:** the clip keeps the board seated with no visible lift.

## 4. Firmware ([firmware/](firmware/))
- [x] **Settled. F1–F14 read.** Both environments build with 0 errors and 0 warnings (9 Dec, after F13/F14; [build-log.txt](firmware/build-log.txt)). *6th pass (F15): `ADS_CHANNELS` flag, 4 by default; all three environments (`xiao_esp32s3`, `_bench`, `_8ch`) build with 0 errors and 0 warnings (12 Dec).* Register values and timings were checked against the datasheet in the 11 Nov review. Nothing has run on hardware.
- [x] **Settled. Electrode wiring for the user.** Electrodes go on the − pins of channels 1–7, so the sign is inverted. **The host app must flip the sign of channels 1–7** (not channel 8, which is differential ECG). *6th pass, ADS1299-4: flip channels 1–4 (ch 4 is now the eye); channels 5–8 arrive as zeros. Change the app's channel labels at the same time as the wiring (decision doc section 7).*
- [ ] **Needs hardware. Gain and sample rate.** **Measure:** at gain 24 (±187.5 mV), each channel's DC offset on real electrodes (strip, pods, mastoid, eye pads) over 10 minutes. **Pass, keep gain 24:** every channel stays within ±150 mV (80 % of range). **Otherwise** switch to gain 12 at 250 SPS (CHnSET 0x58, on the 8-channel chip CH8SET 0x50, CONFIG1 0x96) and make design note D29 and the firmware agree.
- [x] **Settled, fix made (F13). ★ USB interlock releases SCLK and MOSI?**
  - **It did not.** Arduino attaches SCLK/MOSI with `pinMatrixOutAttach` (ROM `gpio_matrix_out`). With `GPIO_FUNCn_OEN_SEL` = 0, its reset value, the pad's output enable comes from the SPI peripheral, so clearing `GPIO_ENABLE` only released CS.
  - The ISR now also writes `SIG_GPIO_OUT_IDX` (256) to the three pins' `OUT_SEL` registers, as ESP-IDF's `gpio_ll_output_disable()` does.
  - Still scope it: section 9, "USB plug-in then unplug".

## 5. Parts and assembly
- [ ] **Open (order time). Stock and price.** All on JLCPCB "Extended":
  - ~~ADS1299IPAGR C476817: $206.85 pre-order at JLCPCB against TI's $90.77; waiting for the price to come down.~~ 12 Dec: $206.56 at JLCPCB; replaced (6th pass).
  - **ADS1299-4PAGR C2651574: $38.11, 489 in stock at JLCPCB** (read by the parent session on 12 Dec 2026; 2 needed). Re-read price and stock in the cart before paying.
  - LM27762DSSR C473398, TPS7A2033PDBVR C2862740, TPD4E1B06DCKR C840093: part pages re-checked 9 Dec (MPN and package).
  - Stock of the parts the quote disagreed on, read on the JLCPCB part pages on 9 Dec, is in CHANGES S1. Read the rest in the cart.
- [x] **Settled. Order from [bom-jlc.csv](review/fab-draft-do-not-order/bom-jlc.csv)**, 97 parts in 31 lines, every line with an MPN and an LCSC number.
  - Unchanged from the 5th pass; checked 9 Dec against the owner's JLCPCB quote (CHANGES S1–S2). Quote from this file, not from MPNs. A quote made from MPNs picks the out-of-stock reference parts for R1, R9, R10, R11–R27 and C9/C33, and a Yageo part for C2/C3/C49.
  - C2/C3/C49 are Samsung C107365 (313,760 in stock on 9 Dec). The reference Murata has no JLCPCB part.
  - **The quote's C50 = C171819 is wrong** (TDK 10 nF). Use C14663.
  - Use the order folder [review/order-draft-do-not-order/](review/order-draft-do-not-order/) (same bom-jlc.csv). The XIAO, J1, the headers, JP1 and TP1 are hand-soldered ([bom-hand.csv](review/order-draft-do-not-order/bom-hand.csv)).
  - The quote showed JLCPCB adding edge rails (77 × 70 mm panel); snap them off by hand.
- [ ] **Needs hardware. Battery polarity** (CHANGES B14). **Measure:** with SW1 off, plug each cell in and measure J1 pin 2 (the "+" side) against pin 1. **Pass:** +3.0 to +4.2 V. A negative reading means that cell's leads are reversed: do not switch on. Re-pin or mark it.
- [x] **Settled. Two-sided assembly.** The JLCPCB quote was made as Standard PCBA, both sides. Bottom parts as listed in CHANGES (C15–C31, R32–R35, C49, D6, R39–R42, C50, R45, R46, R47).
- [x] **Settled (pinout). I²C header pinout** J6/J7: 1 GND, 2 3V3, 3 SDA, 4 SCL (netlist), the same order as a Qwiic cable (GND, 3.3 V, SDA, SCL; SparkFun Qwiic guide). The leads are soldered to the modules, so any module pin order can be wired to it. Module pull-ups: section 9.
- [ ] **Open (order time). Fab outputs.** Upload from `review/order-draft-do-not-order/gerber-and-drill/` (unchanged by this review). In JLCPCB's Gerber viewer, **pass:** exactly 4 non-plated holes (2 SW1 pegs Ø0.9, 2 mounting holes Ø3.2), J1's holes plated at 0.8 mm, 11 layers.

## 6. KiCad check results to confirm
- [x] **Settled. ERC** (rerun 9 Dec): 231 items, identical to the 5th pass. The 1 error is U1 PGOOD on GND, allowed by the datasheet: "Connect pin to ground if PGOOD is not used" (SNVSAF7C 7.1).
- [x] **Settled. DRC** (rerun 9 Dec, with schematic parity): 0 unconnected. Errors are the 11 import courtyards, the 1 import zero-length track, and J1 hole / C49 courtyard (decided in section 9). The only changed messages are field-parity notes for the 25 parts whose MPN changed.
- [x] **Settled. Schematic ↔ board.** 78 of 78 multi-pin nets identical; the netlist is unchanged by this review.
- [x] **Settled. Netlist diff.** `review/netlist-diff-original-vs-revb.txt` lists:
  - the 15 changed pins of kept parts (AEN, SRB1→SRB2, SRB2_HDR);
  - the added parts C50, J6, J7, Q1, R36–R47, TP7–TP9 and U6;
  - the removed module side.

  Every entry is in CHANGES (R1–R9, P3–P6). Nothing else is there.

## 7. Bench tests added by the 3rd-pass review (9 Nov)
- [ ] **Needs hardware. Interlock.**
  - **On battery, switch on. Pass:**
    - AVDD +2.45 to +2.55 V;
    - AVSS −2.45 to −2.55 V;
    - DVDD 3.20–3.40 V (cell ≥ 3.5 V);
    - AEN (TP9) ≥ 0.9 × VIN;
    - Q1 gate (R37) < 0.5 V.
  - **Plug USB in. Pass:**
    - USB_SENSE (R40) 2.6–3.2 V;
    - AEN < 0.2 V;
    - AVDD, AVSS and DVDD below 0.1 V in magnitude within 100 ms.
  - **Unplug. Pass:** the rails return and the status reads `ads=1` with the ID's low 5 bits 0x1C on the ADS1299-4 (the 8-channel chip reads `id=3E`).
- [ ] **Needs hardware. Input-capacitor A/B (CHANGES "Not changed").**
  - Use 20 kΩ and 50 kΩ resistors as electrodes and about 5 kΩ for M1. Drive their common end with about 10 mVpp at 50 Hz and record the 50 Hz amplitude on channels 1–7.
  - Remove C15, C29, C27, C25, C23, C21 and C19 from one board and repeat.
  - *6th pass, ADS1299-4:* only ch 1–4's + inputs join SRB2, so the reference sees C31 + C15, C29, C27, C25 (5 nF, not 8 nF). Record channels 1–4 and remove only C15, C29, C27 and C25.
  - **Pass (keep the removal):** 50 Hz is lower on every channel, both the 20 k and the 50 k ones.
- [ ] **Needs hardware. DC offsets** on real electrodes: see section 4, "Gain and sample rate".
- [ ] **Needs hardware. SW1 direction:** see section 3.

## 8. Questions for the professor (answered by the self-review)
- [x] **Settled, recommendation. Fault current through the inputs.**
  - **Normal condition: meets 10 µA.** The DC current is the lead-off sources, 10 × 24 nA ≈ 0.24 µA (LOFF 0x04), plus input leakage.
  - **BIAS (R10 51 kΩ):** the worst single fault is the bias amplifier stuck at a rail, 2.5 V / 51 kΩ ≈ 49 µA. That meets 50 µA single-fault. Without R10 it would be the amplifier's 1.1 mA short-circuit current (SBAS499C, EC table).
  - **Inputs (2.2 kΩ): does not meet 50 µA single-fault** if the ADS1299 itself fails.
    - One input pin shorted to a rail, with the bias loop saturating at the other rail: about 5 V / (53 kΩ + electrodes), roughly 70–94 µA.
    - Two input pins at opposite rails: 5 V / (4.4 kΩ + 2 electrodes), about 100–350 µA.
  - The TPD4E1B06 adds no path. It is bidirectional to GND, ±5.5 V working, 0.5 nA leakage (SLVSBQ8E).
  - **Recommendation: do not change rev B.** Raising the inputs to 51 kΩ is not a drop-in value change. With SRB2 closed, the reference node sees about 8 nF, so its RC (51 kΩ × 8 nF = 0.41 ms against 51 µs per electrode) would turn 50 Hz common mode into roughly −19 dB differential, against about −46 dB now. It needs the input filter rebalanced and a bench test, which belongs in a rev C.
  - **Wear rev B only:**
    - on battery with Q1 fitted (never the bench board);
    - on the owner and ethics-approved, consented volunteers;
    - in supervised sessions;
    - stopping at any warmth or tingling.
  - **State the single-fault figures above in the ethics application.** Before any wider study, rev C should limit every electrode path to ≤ 50 µA single-fault (≥ 51 kΩ per path, or a current limiter) with a rebalanced filter.
- [x] **Settled. BIASREF pin.** Tied to AVSS with BIASREF_INT = 1. The datasheet: "Tie BIASREF directly to AVSS or leave floating if unused" (SBAS499C 10.1.1).

## 9. Before paying (owner)
- [ ] **Needs hardware. XIAO 5V pin on battery.**
  - Seeed's schematic shows that on battery, the only source on VBUS is the reverse leakage of D2 (LMBR4010BST5G) into 100 kΩ + 1 µF.
  - **Measure:** on the assembled board, on battery with no USB, the Q1 gate (R37) to GND. **Pass:** below 0.5 V (2N7002 VGS(th) is at least 1 V), and AEN ≥ 0.9 × VIN.
- [ ] **Needs hardware (before paying). Paper fit.** Print the top layer 1:1 (`review/layers.pdf`, F.Cu page, scale 100 %). **Pass:** the printed 77.0 mm outline measures 77.0 ± 0.3 mm, and the XIAO, the JST-PH socket and the PCM12 switch each sit on their pads with no overlap.
- [ ] **Open (order time). JLCPCB placement preview.** Follow [ASSEMBLY.md](ASSEMBLY.md), **D6 first**: its cathode must be on the VBAT pad (72.29, 22.30); reversed, it shorts the battery. Then U4, U1, U3, D1–D5, Q1, R45. Tick "Confirm Parts Placement".
- [ ] **Open (order time). JLCPCB stock.** Read it in the cart. On 9 Dec the tightest was R1 (Yageo C861109, 1,143 in stock). R11–R27 (Yageo C861295) had 64,248. If the cart shows the Vishay resistors or the Murata C9/C33 capacitor, the quote was made from the reference MPNs. Re-quote from `bom-jlc.csv`.
- [x] **Settled, recommendation. J1 hole vs C49 courtyard. Accept it.**
  - J1 pin 2's hole reaches 0.05 mm into C49's bottom courtyard.
  - C49's pad is 0.44 mm from the hole, and both are on VBAT, so a solder bridge from hand-soldering J1 would join two copper areas of the same net.
  - Moving C49 means editing proven copper for nothing.
- [ ] **Needs hardware. MAX30102 module pull-ups.** **Measure:** power the module alone from 3.3 V and read SDA and SCL to GND with nothing else connected. **Pass:** about 3.3 V (or floating, near 0 V): keep the module's pull-ups. **Fail:** about 1.8 V. With the board's 4.7 kΩ to 3.3 V, the high level would then be about 2.55 V, barely above the ESP32-S3's 2.48 V VIH, and the module's 1.8 V regulator would be back-fed: remove the module's pull-ups. Do the same check on the BMI270 breakout.
- [x] **Settled. Professor review.** Replaced by this self-review.
- [ ] **Needs hardware. Bench board.**
  - On one board, remove Q1 and flash the bench build (ASSEMBLY.md).
  - **Pass:** the status string shows `ads=1 id=3E` plus the bench warning, and a logic analyzer shows SCLK (2 MHz in bursts), MOSI, CS (R43–R45), MISO (TP7) and DRDY (TP8, 500 Hz falling edges) with AEN (TP9) high.
  - Keep that board as the bench board, never worn, or refit Q1.
- [ ] **Needs hardware. Hardware reset.** **Measure:** scope D10/RESET, analog side on. **Pass:** one low pulse of 8–20 µs at start-up, otherwise high (≥ 3.0 V) through R30. With USB in and Q1 fitted, D10 must not drive: it reads the same as R30's floating node, near 0 V with DVDD off.
- [ ] **Needs hardware. XIAO battery pads.** **Measure:** after soldering BAT+ and BAT− through their holes, with SW1 on, the resistance from J1 pin 2 to the XIAO's BAT+. **Pass:** below 1 Ω, and the module sits flat (no rocking, no visible gap).
- [ ] **Needs hardware. USB plug-in then unplug (F10, F13, F14).**
  - With the analog side running on battery, scope across R43, R44 and R45 (both ends) while plugging USB in.
  - **Pass, plug-in:** within 1 ms of USB_SENSE going high, the voltage across each resistor stays below 10 mV (no current, so the line is released) and SCLK shows no clock.
  - **Pass, unplug:** the status goes `ads=0`, then back to `ads=1 id=3E`, and data resumes within 3 s.
