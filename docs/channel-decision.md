# Rev B EEG chip: 4 or 8 channels (12 Dec 2026)

**Recommendation: fit the 4-channel ADS1299-4 (ADS1299-4PAGR, JLC C2651574, $38.11) on both Rev B boards, and wire it as ch 1 Fp1, ch 2 Fp2, ch 3 Fz, ch 4 eye (VEOG).** M1 stays the reference on SRB2 and Fpz stays the bias. Pz, M2 and the ECG channel come off Rev B. Rev C gets the 8-channel ADS1299 only if Study 1 shows that the extra sites add something. Rev C is needed anyway for the patient fault-current limits.

- **Why:** Rev B's one job is to show that Neuryo's own hardware records good prefrontal theta and alpha that agrees with the VIT wet cap and repeats from session to session. All of that is at Fp1, Fp2 and Fz, with an EOG channel to clean the theta band. The 4-channel part is the same chip family with the same noise. Two 4-channel chips cost about ₹6,900; two 8-channel chips cost about ₹37,000, which would take the board order to about ₹60–65k, over the whole ₹50,000 grant. The four extra channels on Rev B would buy one rest-only Pz site, offline linked mastoids, and a one-off ECG test. None of these is needed for Study 1, and each has a workaround (see the loss table). Every Study 1 test still runs on 4 channels; the ECG, cardiac and head-ECG checks each need their own session on the bench board (section 3b).
- **Money:** priced the way the v6 buy plan prices things, the whole one-headset prototype comes to about **₹50–53k with 4-channel chips**, against about ₹57–60k at the old 9 Nov 8-channel price and about **₹86–89k with 8-channel chips at today's price**. The 4-channel chip is the only option that keeps the prototype near the ₹50,000 grant (section 6).
- **This is not a new idea.** The Neuryo-Research montage review of 29 Oct already named **Fp1, Fp2, Fz, VEOG** as the 4-channel fallback (`00-montage-options.md`, option B; also `docs/v2.md`). This document checks that choice again against the current design (v7, D36 with no Cz, the rest-only session) and finds that it still holds.
- **The board does not change.** Each channel has its own P/N header pair (J18 = ch 1 … J15 = ch 4). Moving the eye lead from ch 6 to ch 4 means soldering it into J15 pad 2 (4N) instead of J13. The footprint (TQFP-64 PAG) is the same, so an 8-channel chip can replace the 4-channel one later by hot-air rework.
- **Not done here:** nothing is ordered and no other file is changed. The firmware changes for the 4-channel chip are listed below but not made.

---

## 1. What the use case needs

The product is a 5-minute **eyes-closed rest** recording at baseline, day 7 and later visits of a depression treatment course. It is a monitoring aid read next to the PHQ-9 (D01, D05, D28, D31). The planned measures and the sites they need:

| Measure (where it is planned) | Sites the evidence uses | Fits in 4 ch (Fp1, Fp2, Fz, eye)? |
|---|---|---|
| **Week-1 drop in prefrontal theta** (cordance or relative power): the core signal (D13) | Prague: Fp1, Fp2, Fz ([Brunovsky, K80](https://em-consulte.com/article/1299706/article/comparable-efficacy-of-prefrontal-theta-cordance-i), n=167, AUC 0.75–0.87); UCLA: Fp1, Fpz, Fp2 ([K79](https://ajp.psychiatryonline.org/doi/10.1176/ajp.2006.163.8.1426)); meta-analysis of frontal change, SMD 0.80, largest for theta ([Srivastava 2026, K85](https://journals.sagepub.com/doi/xml/10.1177/02537176241271716)) | **Yes.** Exactly the Prague region. Full-head *cordance* cannot be reproduced with 4 *or* 8 channels (D18); Neuryo has to validate its own frontal version either way |
| **ATR / frontal theta and alpha** (BRITE-MD line) | A **four-channel frontal** montage (F7, F8, A1, A2 against Fpz; sources disagree on the exact sites) ([Iosifescu 2009, P19](https://pubmed.ncbi.nlm.nih.gov/19574030/); [editorial K98](https://pmc.ncbi.nlm.nih.gov/articles/PMC6494046/)); ATR 74% in BRITE-MD ([Leuchter 2009, K76](https://utsouthwestern.elsevierpure.com/en/publications/comparative-effectiveness-of-biomarkers-and-clinical-indicators-f)) | **Yes.** The best-known depression response EEG index was developed on 4 frontal channels |
| **Eyes-closed alpha, iAF at Fz** (11 Nov note: second report value) | Fz from 2 min eyes closed ([Voetterl 2023, M18](https://depressioninstitute.uci.edu/wp-content/uploads/sites/37/Voetterl_NMH23.pdf)); forehead alpha rises with eyes closed at Fp1/Fp2/AFz ([Shiroma 2025, M16](https://frontiersin.org/journals/psychiatry/articles/10.3389/fpsyt.2025.1503715/full)) | **Yes** |
| **Frontal midline theta** | Fz; resting retest r ≈ 0.7 ([McEvoy, P36](https://pubmed.ncbi.nlm.nih.gov/10699407/)) | **Yes** |
| **Frontal alpha asymmetry** | F3/F4 or Fp1/Fp2 | Fp1/Fp2 only, as now. FAA is **not** a headline measure: pooled d = −0.007 ([van der Vinne 2017, M13](https://cris.maastrichtuniversity.nl/en/publications/frontal-alpha-asymmetry-as-a-diagnostic-marker-in-depression-fact/)), ICC 0.276 and no change with treatment ([M14](https://pmc.ncbi.nlm.nih.gov/articles/PMC6883336)) (D04) |
| **P300 / ERPs** | Pz or Cz, **with an oddball task** (D08; [Arikan, M10](https://www.kemalarikan.com/wp-content/uploads/pdf/p300-parameters-in-major-depressive-disorder-v2.pdf): MDD effect at Cz −0.69, Pz −0.34) | **No**, but the session has no task, so Pz cannot measure P300 in it either. D36 dropped Cz for the same reason. Even with a task, the depression effect on P300 is small, r = −0.15 over 127 studies ([Santopetro, P69](https://pubmed.ncbi.nlm.nih.gov/40412458/)) |
| **Eye-artifact handling** (D14, D26) | A dedicated EOG channel: regression needs an EOG reference, and ICA does not work on few channels ([Jiang 2019, P14](https://www.mdpi.com/1424-8220/19/5/987); ICA needs about 40+ channels, [Ronca 2024, P198](https://pmc.ncbi.nlm.nih.gov/articles/PMC11505294/)) | **Yes:** ch 4 |
| **Comparison with the VIT wet cap** (v3 "still to prove" 2: theta and alpha at Fp1, Fp2, Fz; same day and 1-week retest) | Fp1, Fp2, Fz on both systems | **Yes.** Re-reference the cap to the same left mastoid (record M1/A1 on the cap) so both systems use one reference |
| **Which channels earn a place** (the full-cap subset test) | 19+ channel wet cap at VIT | Not a Rev B job. The cap answers it, as D36 already says for Cz |

**What the evidence requires:** at least Fp1 and Fp2 (D13), preferably Fz (the Prague region), and an EOG channel (D26). That is four channels. No source in the library compares channel counts for tracking change within a patient. The library sets the count from Neuryo's own full-cap study ("Still open", `00-decisions.md`), and going from 4 to 8 does not unlock ICA, average reference or full-head cordance.

## 2. The 4-channel map and why

| ADS1299-4 | Site | Lead goes to | Why it is in |
|---|---|---|---|
| ch 1 | Fp1 | J18 pad 2 (1N), unchanged | D13, core theta |
| ch 2 | Fp2 | J17 pad 2 (2N), unchanged | D13, core theta |
| ch 3 | Fz | J16 pad 2 (3N), unchanged | Prague region, FMT, iAF at Fz; the one hair pod, which the product needs proven |
| ch 4 | **Eye (VEOG), 20 mm below the left eye** | **J15 pad 2 (4N), was J13 (ch 6)** | D26; EOG < 5 Hz overlaps theta ([Schlögl 2007, P12](https://pub.ista.ac.at/~schloegl/publications/schloegl2007eog.pdf)) |
| SRB2 | M1 reference | J19 REF, unchanged | D25 |
| BIAS | Fpz | J10, unchanged | |
| — | Pz, M2, ECG | not fitted on Rev B | see section 3 |

**Alternatives considered:**

| 4-ch map | Verdict |
|---|---|
| **Fp1, Fp2, Fz, eye** (recommended) | Covers every rest-session measure in section 1; meets D13 and D26; one hair site |
| Fp1, Fp2, Fz, Pz (current ch 1–4, no rewiring) | **No.** Breaks D26: no EOG reference in the theta band. Pz has no task to serve (D36's reasoning applies to Pz too) and is the second hair pod that must pass before a session counts (D11) |
| Fp1, Fp2, Fz, M2 | **No.** Gains offline linked mastoids and a cardiac reference but loses the EOG reference. Eye artifacts bias theta at Fp1/Fp2 directly, while the cardiac artifact can be timed from the earlobe PPG (section 3) |
| Fp1, Fp2, eye, M2 (drop Fz) | **No.** Loses the Prague region and iAF at Fz, and leaves the hair pod, the riskiest part of the product, untested |
| Fz in place of the eye, removing EOG from Fp1/Fp2 themselves | **No.** Regressing Fp1/Fp2 on themselves takes out the frontal theta Neuryo wants to measure |

**It matches the v7 design.** The v7 page already has a "Midline module" option: a forehead-only setup with channels 3 and 4 off and the Fz and Pz leads parked (`docs/v7.md`, "Midline module"; the page lists that setup as ch 1, 2, 5, 6). On the 4-channel board the forehead-only setup becomes Fp1, Fp2 and eye, which leaves ch 3 free for M2 if a session needs it. Every v7 part stays as drawn: the strip, Fz and Pz pods, M1, M2 and eye pads, and the ear clip. On Rev B, the Pz pod and the M2 pad are simply not wired.

**Remap = wiring + firmware only.** Channel order on the board is set by which header the lead is soldered into. All eight channels have the same 2.2 kΩ input and the same filter, and every header has both P and N pads. So putting the eye on ch 4 needs no board change. The v7 pod builds solder each lead into its header holes, so the eye lead goes to J15 and the Pz and M2 leads are left off. The Pz pod and its band window can stay on the frame for a later 8-channel build.

## 3. What is lost by dropping Pz, M2 and ECG

| Item | What is lost | Size | Mitigation |
|---|---|---|---|
| **Pz channel** | P300 (needs a task the session does not have); the strongest eyes-closed alpha, which is largest over parietal and occipital sites (P08 in `02-positions/sites-per-measure.md`), so alpha peak frequency is easiest to read there | **Small** | Alpha still rises with eyes closed at Fp1/Fp2/AFz ([M16](https://frontiersin.org/journals/psychiatry/articles/10.3389/fpsyt.2025.1503715/full)), and the planned iAF marker is read at Fz (M18). The full-cap study says whether Pz adds anything. Keep the Pz window and pod on the band so the pod can go back in |
| **M2: offline re-referencing** (linked mastoids) | Every channel is referenced to the left mastoid only. Left and right are referenced slightly differently (M1 is nearer the left hemisphere), and Neuryo cannot switch to the linked-mastoid convention that 34% of psychiatric EEG uses (M12, cited in D25) | **Small** | Every Neuryo trend is within one patient on one fixed reference, so the bias is the same at every visit and cancels in change scores. For the cap comparison, re-reference the cap to M1. FAA, the one left-right measure, is not a headline value (D04). Average reference is not possible with 4 *or* 8 channels (D25, [Yao 2019, P04](https://link.springer.com/10.1007/s10548-019-00707-x)) |
| **M2: cardiac reference** (D16) | M2 − M1 is the cleanest heartbeat trace for regressing the cardiac field artifact out of every channel. The artifact reaches about 17 µV on scalp EEG ([Kern 2013, P112](https://brainworks.biologie.uni-freiburg.de/2013/journal%20papers/kern-neuroimage-2013.pdf)); ear and jaw sites follow ECG closely, r 0.94–0.98 ([von Rosenberg 2017, P111](https://www.commsp.ee.ic.ac.uk/~mandic/WvR_DPM_et_al_Hearables_ECG_RSOS_2017.pdf)) | **Small to medium**, the largest loss | Use the earlobe MAX30102 beat times to place heartbeat templates (the pulse arrives a roughly fixed delay after the R wave within a session) and subtract the averaged template. This is **untested**: it needs a bench check on Rev B (template subtraction with and without, theta power at Fp1/Fp2). Bias at Fpz and a low-impedance M1 pad also keep it down |
| **M2: head-ECG test** (v4: M2 − M1 against chest ECG, X28) | Cannot run in the same session as the EEG | **Minimal** | Run it in a separate session on the bench board, with M2 and chest ECG on two channels (section 3b) |
| **ECG channel** (ch 8, test kit only) | The earlobe-PPG vs ECG check (D09, D22) cannot run *in the same session* as the full EEG montage | **Minimal** | The v6 buy plan already leaves the ECG pair out ("the earlobe sensor already gives heart rate; add it after the demo", `docs/buy-plan/make_pdf_v6.py`). When it is wanted, run a separate ECG session on the bench board on any of ch 1–4: two chest pads on that channel's P and N pads, SRB2 off for that channel (CHnSET bit 3 = 0). It's the same circuit ch 8 would have used. Or use the VIT lab's ECG |
| **ch 7 spare** | No free input for Cz or an extra site | **Minimal** | D36 already left ch 7 free and unused |
| **Blink and eye artifacts** (kept, not lost) | | — | Blinks (tens to over 100 µV) are obvious on Fp1/Fp2 and can be rejected without EOG. The EOG channel is for the slow eye drift and rolling eye movements of eyes-closed rest, which look like delta and theta at Fp1/Fp2. VEOG = ch 4 − ch 1 (both on M1) |
| **Heart rate** (kept) | | — | From the MAX30102 on the earlobe, unchanged; labelled pulse-rate variability (D09) |

## 3b. Study 1 on a 4-channel board

Study 1 runs the ten tests in Neuryo-Research `00-montage-options.md` section 6 (plus Cz, strip vs paste, head-ECG and forehead PPG, per `00-product-v4.md` section 7). Check each against a 4-channel Rev B:

- **Two boards with different jobs.** The pod board has its leads soldered in (Fp1, Fp2, Fz, eye, M1, Fpz). The bench board gets headers J10 and J15–J19 fitted, so its four channels can be rewired between sessions.
- **Cost of 4 channels:** each volunteer sits for more sessions, and the cardiac test cannot record Fz and the eye at the same time as M2 and ECG. No test is lost.

| # | Test | On 4 channels? |
|---|---|---|
| 1 | Same-day and 1-week retest against the wet cap | **Yes**, at Fp1, Fp2, Fz, as designed |
| 2 | Impedance over 30–60 min on Indian hair | **Yes** (Fz pod, forehead pads). For the Pz pod, move it onto a bench-board channel for that session, or measure it with an impedance meter |
| 3 | Earlobe PPG vs ECG | **Yes, separate session**: bench board, ECG on one channel with SRB2 off, or the VIT lab ECG |
| 4 | Artifact rejection; theta at Fp1/Fp2 before and after VEOG regression | **Yes**: this is what ch 4 is for |
| 5 | Reference comparison (single vs offline linked mastoids) | **Partly**: the cap data re-referenced to M1 vs linked A1/A2 answers the montage question; for a Neuryo recording, swap the eye for M2 on the bench board for one session |
| 6 | Cardiac artifact at the mastoid | **Yes, separate session**: bench board as Fp1, Fp2, M2, ECG. This same session tests the PPG-timed template subtraction against ECG timing, which section 3 relies on |
| 7 | Reduced-montage cordance | Cap only, any board |
| 8, 9 | Placement repeatability; setup time and comfort | Frame tests; channel count does not matter |
| 10 | Electrical safety bench test | Same for either chip |
| — | Cz, forehead strip vs paste, head-ECG, forehead PPG (product plan) | Cz: dropped (D36). Strip vs paste: **yes**. Head-ECG (M2 − M1 vs chest ECG): **yes, separate session** on the bench board (M2 and ECG on two channels). Forehead PPG: I²C, not an EEG channel |

## 4. Signal quality

- **Same amplifier.** TI publishes the ADS1299-4, -6 and 8-channel ADS1299 in one datasheet. Only supply current and power are given per part: 22 mW for the -4, 39 mW for the 8-channel ([SBAS499C](https://www.ti.com/lit/ds/symlink/ads1299.pdf), Electrical Characteristics, Power dissipation). Noise (0.16 µVrms / 1.13 µVpp at gain 12, 250 SPS), CMRR, input impedance, lead-off and SRB2 routing are shared specs. So the 6 µVpp noise target and the bring-up plan are unchanged.
- **Bias drive.** The bias amplifier's DC gain scales with the number of channels feeding it (Rf × N / 330 kΩ, X01), so deriving it from 4 inputs instead of 7 gives a little less loop gain. The checklist already has a bias on/off test at 51 kΩ (REVIEW-CHECKLIST section 2). Run it on the 4-channel board as written.
- **Artifact rejection.** It is unchanged for eye artifacts (the EOG channel stays) and for muscle (no extra channel helps either way). Cardiac rejection is weaker, as covered in section 3. Fewer contacts also means fewer chances for a session to fail its contact check (D11): one hair pod instead of two, and 6 contacts instead of 8.
- **Spatial coverage.** Prefrontal and frontal midline only. That is where the depression early-change evidence sits (D13), and at rest the single-electrode midline depression difference was at the most anterior site, not further back ([Cook 2014, P202](https://pmc.ncbi.nlm.nih.gov/articles/PMC6333308)).

## 5. Is a 4-channel frontal device useful to a psychiatrist or psychologist?

**Yes, for this product, with one condition:** the report has to show a validated trend, not more traces. Clinicians ask for a simple way to see progress and say they feel overloaded by data ([Rogan 2024, K18](https://mental.jmir.org/2024/1/e49577); [Wu 2020, K60](https://formative.jmir.org/2020/8/e18123)). The symptom score leads the report (D05). A clinician never sees the channel count. They see whether the patient's frontal theta and alpha moved from baseline, and whether that move is real (D03, D33). Four channels can deliver that.

The cleared psychiatric EEG aids are small montages with an EOG channel:
- NEBA reads theta/beta at **one site (Cz)** with EOG and a linked-ears reference, retest ICC 0.83 ([FDA De Novo K112711, P67](https://www.accessdata.fda.gov/cdrh_docs/reviews/K112711.pdf)).
- UB ERP uses 7 sites plus gel EOG, for a task-based P300 ([K253767, C03](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253767.pdf)).
- The large qEEG systems (eVox, iSyncWave) are a different product: 19-channel normative brain maps.

**What 4 channels cannot claim:** full-head cordance (D18; 8 channels cannot either), P300, and any topographic map. None is planned.

### Comparable devices

| Device | EEG channels | Sites | Price | Intended use / status | Source |
|---|---|---|---|---|---|
| **Neuryo Rev B (this recommendation)** | 4 (+ PPG, IMU) | Fp1, Fp2, Fz, VEOG; ref M1, bias Fpz | about ₹16–18k per board in a 2-board order (not a product price) | Clinic session, research prototype | this doc |
| Muse 2 | 4 | TP9, AF7, AF8, TP10; ref Fpz | $249 at launch | Meditation, wellness | [Muse](https://choosemuse.com/muse-2/), [TechRadar](https://www.techradar.com/reviews/muse-2-review) |
| Muse S Athena | 7 + fNIRS + PPG | (older Muse: TP9, AF7, AF8, TP10) | $474.99 | Wellness, "not a medical device" | [C04](https://choosemuse.com/products/muse-s-athena) |
| Emotiv Insight | 5 | AF3, AF4, T7, T8, Pz | $499 | Research and personal, not medical | [C05](https://emotiv.gitbook.io/insight-2-user-manual/introduction/technical-specifications), [C97](https://www.emotiv.com/pages/comparison) |
| Emotiv EPOC X | 14 | AF3, F7, F3, FC5, T7, P7, O1, O2, P8, T8, FC6, F4, F8, AF4 | $1,199 | Research | [C97](https://www.emotiv.com/pages/comparison) |
| OpenBCI Cyton | 8 (ADS1299) | user-placed | $1,249, board only | Research | [C98](https://shop.openbci.com/products/cyton-biosensing-board-8-channel) |
| OpenBCI Ganglion | 4 | user-placed | $624.99 | Research, education | [OpenBCI shop](https://shop.openbci.com/products/ganglion-board) |
| Neurosity Crown | 8 | CP3, C3, F5, PO3, PO4, F6, C4, CP4 | $1,499 | Focus, consumer and developer | [C99](https://neurosity.co/guides/neurosity-crown-vs-emotiv-epoc-x) |
| BrainBit Headband | 4 | T3, T4, O1, O2 | $499 | Neurofeedback, SDK; not medical | [BrainBit store](https://store.brainbit.com/products/brainbit-sdk) |
| Dreem 3S | 5 (6 dry electrodes) | frontal and occipital (Dreem 2: Fpz, F7, F8, O1, O2) | not public | FDA 510(k) K223539, sleep assessment, Rx | [K223539](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K223539.pdf), [Arnal 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7751170) |
| Neurable MW75 Neuro | 12 (fabric, in the ear pads) | around the ears | $699 (LT $499) | Focus tracking, consumer | [Business Wire](https://www.businesswire.com/news/home/20240924893354/en/Neurable-Inc.-Launches-First-Smart-Brain-Computer-Interface-Enabled-Headphones-for-Consumer-Market), [Notebookcheck](https://www.notebookcheck.net/Headphones-with-brain-tracking-via-EEG-Neurable-unveils-MW75-Neuro-LT.1128364.0.html) |
| Sens.ai | 3 dry (reports vary) | frontal and parietal midline (vendor wording) | about $1,500 | Neurofeedback, wellness, not medical | [Business Wire 2023](https://www.businesswire.com/news/home/20231023128643/en/), [App Store](https://apps.apple.com/us/app/sens-ai/id1612297335) |
| Mendi | 0 (fNIRS) | prefrontal | $299 | Neurofeedback, wellness | [Mendi](https://www.mendi.io/products/mendi) |
| Flow FL-100 | 0 (tDCS) | 2 pads over the DLPFC | about $500–800 US (estimate) | **Depression treatment**, FDA PMA P230024 (Dec 2025), Rx, home | [FDA](https://www.accessdata.fda.gov/cdrh_docs/pdf23/P230024B.pdf), [Psychiatric Times](https://psychiatrictimes.com/view/fda-approves-first-at-home-brain-stimulation-device-for-treatment-of-depression) |
| NEBA | 1 + EOG | Cz; linked-ears reference | — | FDA De Novo, ADHD assessment aid | [P67](https://www.accessdata.fda.gov/cdrh_docs/reviews/K112711.pdf) |
| UB ERP | 7 dry + gel EOG | Fp1, Fp2, F3, F4, Fz, Cz, Pz | — | FDA 510(k) K253767 (2026), P300, clinic | [C03](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253767.pdf) |
| iSyncWave (iMediSync) | 19 dry | full 10-20 | not found | FDA K220056 as an EEG recorder; depression/anxiety indicators are marketing (Soterix), not a cleared claim | [K220056](https://fda.innolitics.com/device/K220056), [Soterix](https://soterixmedical.com/SPRYTMS/eeg-guided-tms) |
| Evoke eVox | 19 (gel cap) | full 10-20 | $15–20k + about $300 per test | FDA K171781, EEG/ERP, clinics | [C53](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171781.pdf), [C90](https://www.neurotechreports.com/pages/Evoke_Neuroscience_profile.html) |
| Brainify.AI | not published | — | — | Software; EMBARC-based response models use 32–64-channel caps | [Cambridge repository](https://www.repository.cam.ac.uk/items/8d251848-cbd4-43e3-bc48-ec2fe9b544db), [K93](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2809952) |
| Marbles EASE 2.0 (India) | not stated | — | ₹5 lakh | EEG + neuromodulation for depression, anxiety and OCD; reported as CDSCO-approved | [C88](https://biospectrumindia.com/news/16/28463/marbles-health-launch-of-ease-2-0-next-generation-of-portable-neuromodulation-and-eeg-treatment-ecosystem.html) |

**What the table shows:** consumer headsets cluster at 4–8 channels, and most of them avoid Fp1/Fp2 or use them only for wellness scores. Products with a clinical claim are either small montages with EOG built for one measure (NEBA, UB ERP) or 19-channel normative systems. Neuryo at 4 channels belongs with the first group. What sets it apart is the measure (week-1 frontal change within one patient) and the EOG channel, not the channel count.

## 6. Is 8 channels worth it right now?

**No.** The money is large next to the grant, and on Rev B the four extra channels buy little:

- **Rev B is not the patient device.** The self-review allows Rev B only on battery, on the owner and consented volunteers, in supervised sessions. It recommends Rev C before any wider study, to limit every electrode path to 50 µA or less single-fault (`pcb/neuryo-rev-b/REVIEW-CHECKLIST.md` section 8). Any channel count chosen now is for the bench and Study 1, not for patients.
- **Study 1 answers the channel question without Rev B.** The 19+ channel VIT cap is the reference for the subset test (D36, "Still open" in `00-decisions.md`). If it shows Pz, M2 or another site adds to week-1 change or retest reliability, Rev C carries the 8-channel chip, by which time the price may have recovered (the `ads1299-price-watch` task keeps watching; DigiKey India shows a restock on 29 Apr 2027).
- **The upgrade path stays open.** The footprint is the same (TQFP-64 PAG): hot-air the -4 off and an ADS1299 on, then revert the firmware changes. Rework risk: a 0.5 mm-pitch QFP on a two-sided board can lift pads, and the removed -4 ($38) is lost. Rework one board only if a bench test truly needs 8 channels before Rev C.

### Cost of the options

Chip prices were read on 12 Dec 2026; re-read them in the cart before paying. The table prices each option two ways:
- **Board order:** the parent session's estimate. Two bare 4-layer ENIG boards plus the JLC assembly (about $185 besides the chips, plus Indian import duty), plus about ₹3,000 of hand parts, at about ₹90/$.
- **Whole prototype:** the v6 buy-plan method (`docs/buy-plan/data_v6.py`, `make_pdf_v6.py`). Card rate ₹97.34/$, about 10% + ₹500 duty through VIT, and the plan's other items, about ₹24,200 at 9 Nov prices (about ₹4,100 less if the lab has the filament and tools). The range spans the plan's $160 non-chip JLC estimate and the $185 from the 12 Dec quote. For reference, the plan as written (two 8-channel chips at the 9 Nov price of $70.82) comes to about **₹57–60k**, already over the grant.

| Option | EEG chips | Board order | Whole prototype | Inside ₹50k grant? | Notes |
|---|---|---|---|---|---|
| **A. 2 × ADS1299-4 at JLC (recommended)** | 2 × $38.11 ≈ ₹6,900 (489 in stock) | **≈ ₹31–35k** | **≈ ₹50–53k** | **About at the grant**; under it if the lab has filament and tools | Both boards assembled and working; same footprint for a later upgrade. Saves about $65 against the $141.63 the buy plan budgeted for the chips |
| B. 2 × ADS1299 (8 ch) at JLC | 2 × $206.56 ≈ ₹37,000 | ≈ ₹60–65k | ≈ ₹86–89k | **No** | The chips alone are about 75% of the grant |
| C. 1 × ADS1299IPAG from LCSC (tray, C843552, $154.38, 5 in stock), hand-soldered; second board left without a chip | ≈ ₹20k landed for one | ≈ ₹43–48k | ≈ ₹62–64k | **No** | One working board, no spare; hand-soldering a 0.5 mm TQFP-64 |
| D. Mixed at JLC: one 4-ch, one 8-ch | $38.11 + $206.56 ≈ ₹22,000 | ≈ ₹46–50k | ≈ ₹68–71k | **No** | Gets all channels in one session on one board; costs about ₹15,000 more than A |
| E. Wait for the 8-ch price | — | Unknown | — | — | Holds the whole project (the frame, pods and firmware need a board) for 4+ months on a restock date |
| F. ADS1298 (LCSC C527440, about $20, 1,960 in stock) | ≈ ₹3,600 for two | — | — | — | **Not a drop-in.** See below |
| G. ADS1299-6 | — | — | — | — | LCSC lists it as unavailable / not recommended for new designs |
| H. Borrow an 8-channel ADS1299 board from a VIT lab (e.g. an OpenBCI Cyton) | ₹0 | — | — | — | Worth asking ([ideas-v4-review](ideas-v4-review.md) section 5 already suggests it). Complements A; does not replace Rev B. |

**Why not the ADS1298** ([SBAS459K](https://www.ti.com/lit/ds/symlink/ads1298.pdf)):
1. **No reference routing.** It has no SRB1 or SRB2. On the PAG package, pins 17 and 18 (SRB1 and SRB2 on the ADS1299) are TESTP_PACE_OUT1 and TESTN_PACE_OUT2, so Rev B's M1 reference would land on a test or pace output. Using it means routing the reference to every channel's other input: a board change.
2. **Noisier.** At its lowest high-resolution rate (500 SPS, 131 Hz bandwidth, 5 V supply, 4 V reference), noise is 0.5 µVrms / 3.3 µVpp at gain 8, and 2.9 µVpp at gain 12 on the 3 V / 2.4 V setup (Tables 1 and 3). That is about three times the ADS1299's 0.16 µVrms at gain 12 (≈ 1.13 µVpp, 65 Hz).
3. **Smaller input range.** Gain tops out at 12, and the 2.4 V or 4 V reference gives a smaller range at a given gain.

It is an ECG part: the datasheet is built around the Wilson central terminal and pace detection. It might make sense as a Rev C cost-down study, not for Rev B.

## 7. Risks of the 4-channel swap, and what to do

| Risk | Size | What to do |
|---|---|---|
| **Unused inputs IN5–IN8.** On the -4, pins 1–8 are "ADS1299-6 and ADS1299 only" inputs. The datasheet says "Connect unused analog inputs directly to AVDD" (pin-table note 2, section 10.1.1). On Rev B they run through 2.2 kΩ and the input filters to J11–J14, so they float at DC | Small deviation | Leave J11–J14 unfitted and plug nothing into ch 5–8 (the -4 has no CH5SET–CH8SET, so those inputs cannot be switched off in software). On Rev C, tie unused inputs to AVDD if a -4 is used |
| **Firmware written for 8 channels** (ID check, frame length, registers) | Medium if missed: the ID check would refuse to start | Make the changes listed below before the first power-up (**not made here**) |
| **Labels move: the eye is now ch 4, and Pz is gone** | Medium (risk of mislabelled data) | Change the labels in the app and the analysis code at the same time as the wiring; write the montage into every file's header |
| **Cardiac artifact handled only by PPG timing** (D16 needs some form of ECG handling) | Small to medium | Bench test it on Rev B; if it fails, put M2 on ch 4 for a cardiac test session, or wait for Rev C |
| **The research library says "eye channel at every channel count" (D26) and "8-channel ADS1299" (v3, X22)** | Process | Record this choice as a new decision (D37) in Neuryo-Research, and update `pcb/README.md`, the v7 doc and the buy plan: not done here |
| **The 4-channel price or stock moves before ordering** (489 at JLC) | Small | Read it in the cart; the price-watch task can watch C2651574 too |
| **Later rework to 8 channels** | Small to medium | Prefer fitting the 8-channel chip on Rev C; if a Rev B board must be reworked, use the bench board, not the pod board |

### Firmware changes needed for the ADS1299-4 (listed, not made)

In `pcb/neuryo-rev-b/firmware/src/main.cpp` and `lib/ADS1299`:
1. **ID check, line 253.** It expects `(id & 0x1F) == 0x1E`. The ADS1299-4 reads **0x1C**: bit 4 = 1, DEV_ID = 11, NU_CH = **00** (SBAS499C Table 12). Accept 0x1C (or check DEV_ID only and log NU_CH). The comment at line 74 ("0x3E expected") changes too.
2. **Data frame.** The read is 3 status + 4 × 3 = **15 bytes**, not 27 (`ADS1299.cpp` line 253: "Read all 27 bytes"). DAISY_IN is grounded on this board, so clocking out 27 would only append zeros. Read 15 bytes, and either keep the 28-byte BLE packet with ch 5–8 zero-filled (so the app stays unchanged) or shorten it and update the app.
3. **Channel settings, lines 278–279.** Loop CH1SET…**CH4SET** only; CH5SET–CH8SET do not exist on the -4. Remove the CH8SET ECG write; for an ECG bench session, clear SRB2 (bit 3) on the one channel used.
4. **BIAS_SENSN, line 272:** 0b0111 1111 → **0b0000 1111** (channels 1–4).
5. **LOFF_SENSP, line 275:** 0b1000 0001 → **0b0000 0001** (ch 1 P, the reference, only; no ch 8 ECG+). **LOFF_SENSN, line 276:** 0xFF → **0x0F**. Lines 219–220 write zeros and are fine.
6. Any other register written by bit for channels 5–8 (LOFF_FLIP, and the LOFF_STATP/N decoding of the status word) is limited to bits 0–3.
7. Separate and pre-existing, not caused by this swap: lines 278–279 write **gain 24** (GAIN = 110), while D29 says gain 12 for analysed recording. Settle that in the same pass.

## 8. What would change this recommendation

- The 8-channel ADS1299 comes back near its 9 Nov price (about $71) before ordering: then 8-ch on both boards costs only about ₹6,000 more than A and keeps M2 and ECG. Re-decide.
- A bench test needs 8 channels before Rev C exists: borrow a lab board (H) or rework one Rev B board (D).
- Study 1 shows Pz, M2 or another site improves week-1 change or retest reliability: fit the 8-channel chip on Rev C.
- An oddball task is added to the session: P300 needs Pz or Cz (D08), so the product goes back to 8 channels.

## 9. Other material checked

- **Neuryo-Research.** Read: `00-decisions.md` (D01–D36 and Still open), `00-montage-options.md` (options A–D, scoring, the ten-test validation plan), `00-product-v4.md` (validation-build montage; "the commercial build keeps only the subset that holds week-1 change and retest … expected to be 4 to 6"), `00-pod-review-v7.md`, `CHANGELOG.md`, `01-measures/early-change-replication.md`, `02-positions/` (sites-per-measure, reference-and-bias, channels-reference-repeatability), `04-electronics/ads1299.md`, `05-competitors/`, `06-clinical-use/clinician-needs.md`, `09-direction/direction-options.md`, and the evidence rows cited above. Nothing in it needs more than these four channels for the rest session. Its two channel-count statements point the same way: "No source compares channel counts for within-patient change" and "Going above 8 does not enable ICA".
- **Psychiatrists' trust.** In a survey of 515 French psychiatrists, connected biosensors were seen as risky by 79.6%, and about half would wait for validated evidence (K03, `06-clinical-use/clinician-needs.md`). Usefulness to them depends on validated repeatability (D03, D33), not on channel count.
- **v7 design** (`designs/v7`, `docs/v7.md`): every electrode it draws stays. See section 2 for the Midline module.

## Sources

**Datasheets and parts:**
- TI ADS1299-x datasheet SBAS499C: [ti.com/lit/ds/symlink/ads1299.pdf](https://www.ti.com/lit/ds/symlink/ads1299.pdf). Used: pin table and note 2, section 10.1.1, Table 12 ID register, data format (216 bits for 8 channels), power per variant.
- TI ADS129x datasheet SBAS459K: [ti.com/lit/ds/symlink/ads1298.pdf](https://www.ti.com/lit/ds/symlink/ads1298.pdf). Used: PAG pin functions 17/18, noise Tables 1 and 3, gains.
- [TI ADS1299-4 product page](https://www.ti.com/product/ADS1299-4) · [TI ADS1299 product page](https://www.ti.com/product/ADS1299)
- [JLC C2651574 ADS1299-4PAGR](https://jlcpcb.com/parts/componentSearch?searchTxt=C2651574) · [JLC C476817 ADS1299IPAGR](https://jlcpcb.com/partdetail/TexasInstruments-ADS1299IPAGR/C476817) · [LCSC C843552 ADS1299IPAG](https://www.lcsc.com/product-detail/C843552.html) · [LCSC C527440 ADS1298](https://www.lcsc.com/product-detail/C527440.html). Prices and stock as read by the parent session on 12 Dec 2026.
- [OpenBCI Cyton SDK, SRB1/SRB2 per channel](https://docs.openbci.com/Cyton/CytonSDK/)

**Depression EEG evidence** (codes are rows in Neuryo-Research `evidence-log.csv`):
- K80 [Brunovsky et al., prefrontal theta cordance Fp1/Fp2/Fz](https://em-consulte.com/article/1299706/article/comparable-efficacy-of-prefrontal-theta-cordance-i) · K79 [UCLA placebo lead-in, Fp1/Fpz/Fp2](https://ajp.psychiatryonline.org/doi/10.1176/ajp.2006.163.8.1426) · K91 [de la Salle et al., Ottawa replication](https://pmc.ncbi.nlm.nih.gov/articles/PMC10773969/) · K97 [Singh et al., Indian cohort](https://journals.sagepub.com/doi/10.1177/15500594221142396) · K85 [Srivastava et al. meta-analysis](https://journals.sagepub.com/doi/xml/10.1177/02537176241271716)
- P19 [Iosifescu 2009, four-channel frontal ATR](https://pubmed.ncbi.nlm.nih.gov/19574030/) · K98 [Iosifescu editorial](https://pmc.ncbi.nlm.nih.gov/articles/PMC6494046/) · K76 [Leuchter 2009 BRITE-MD](https://utsouthwestern.elsevierpure.com/en/publications/comparative-effectiveness-of-biomarkers-and-clinical-indicators-f)
- M18 [Voetterl 2023, iAF at Fz](https://depressioninstitute.uci.edu/wp-content/uploads/sites/37/Voetterl_NMH23.pdf) · M16 [Shiroma 2025, forehead alpha](https://frontiersin.org/journals/psychiatry/articles/10.3389/fpsyt.2025.1503715/full) · P36 [McEvoy, FMT retest](https://pubmed.ncbi.nlm.nih.gov/10699407/) · P202 [Cook 2014, midline sites at rest](https://pmc.ncbi.nlm.nih.gov/articles/PMC6333308)
- M13 [van der Vinne 2017, FAA](https://cris.maastrichtuniversity.nl/en/publications/frontal-alpha-asymmetry-as-a-diagnostic-marker-in-depression-fact/) · M14 [van der Vinne 2019, FAA stability](https://pmc.ncbi.nlm.nih.gov/articles/PMC6883336)
- M10 [Arikan, P300 in MDD](https://www.kemalarikan.com/wp-content/uploads/pdf/p300-parameters-in-major-depressive-disorder-v2.pdf) · P69 [Santopetro, P300 meta-analysis](https://pubmed.ncbi.nlm.nih.gov/40412458/)
- K93 [Schwartzmann 2023, CAN-BIND to EMBARC](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2809952)

**Artifacts and reference:**
- P12 [Schlögl 2007, EOG](https://pub.ista.ac.at/~schloegl/publications/schloegl2007eog.pdf) · P14 [Jiang 2019, artifact removal review](https://www.mdpi.com/1424-8220/19/5/987) · P198 [Ronca 2024, ICA channel needs](https://pmc.ncbi.nlm.nih.gov/articles/PMC11505294/)
- P111 [von Rosenberg 2017, head ECG](https://www.commsp.ee.ic.ac.uk/~mandic/WvR_DPM_et_al_Hearables_ECG_RSOS_2017.pdf) · P112 [Kern 2013, cardiac field artifact](https://brainworks.biologie.uni-freiburg.de/2013/journal%20papers/kern-neuroimage-2013.pdf) · P04 [Yao 2019, reference review](https://link.springer.com/10.1007/s10548-019-00707-x)

**Clinicians:** K18 [Rogan 2024](https://mental.jmir.org/2024/1/e49577) · K60 [Wu 2020](https://formative.jmir.org/2020/8/e18123)

**Devices:** see the links in the table in section 5.

**Project files:** `docs/v2.md` (4-channel fallback), `docs/v3.md`, `docs/v4.md`, `docs/v6.md` (D36), `docs/v7.md`, `docs/ideas-v4-review.md`, `pcb/README.md` (channel map), `pcb/neuryo-rev-b/REVIEW-CHECKLIST.md` (section 8), `pcb/neuryo-rev-b/firmware/src/main.cpp`; Neuryo-Research `00-decisions.md` (D04, D08, D13–D16, D18, D25, D26, D28, D36, Still open), `00-montage-options.md` (options B and C), `01-measures/early-change-replication.md`, `05-competitors/`.
