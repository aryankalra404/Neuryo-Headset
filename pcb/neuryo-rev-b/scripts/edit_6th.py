#!/usr/bin/env python3
"""Rev B, 6th pass (12 Dec 2026): U4 becomes the 4-channel ADS1299-4PAGR (JLC C2651574).

Fields only: Value, MPN, LCSC, PARTNUMBER, Description and "# INPUT CHANNELS" of U4 in the schematic (both
units), Value, MPN and LCSC of U4 on the board. Same TQFP-64 PAG footprint, same pins; no footprint, track,
net or position changes. The 8-channel state is the git tag rev-b-8ch (docs/channel-decision.md).

Run from the rev B folder:
    python3 scripts/edit_6th.py Neuryo_RevB.kicad_sch Neuryo_RevB.kicad_pcb
"""
import sys

SCH = [  # (old, new, occurrences expected): U4 has two units in the schematic
    ('(property "Value" "ADS1299IPAGR"', '(property "Value" "ADS1299-4PAGR"', 2),
    ('(property "PARTNUMBER" "ADS1299IPAGR"', '(property "PARTNUMBER" "ADS1299-4PAGR"', 2),
    ('(property "MPN" "Texas Instruments ADS1299IPAGR"', '(property "MPN" "Texas Instruments ADS1299-4PAGR"', 2),
    ('(property "LCSC" "C476817"', '(property "LCSC" "C2651574"', 2),
    # placed symbols only (two tabs); the embedded library symbol (three tabs) keeps the library's own description
    ('\n\t\t(property "Description" "Low-Noise, 8-Channel,', '\n\t\t(property "Description" "Low-Noise, 4-Channel,', 2),
    ('(property "# INPUT CHANNELS" "8"', '(property "# INPUT CHANNELS" "4"', 2),
]
PCB = [
    ('(property "Value" "ADS1299IPAGR"', '(property "Value" "ADS1299-4PAGR"', 1),
    ('(property "MPN" "Texas Instruments ADS1299IPAGR"', '(property "MPN" "Texas Instruments ADS1299-4PAGR"', 1),
    ('(property "LCSC" "C476817"', '(property "LCSC" "C2651574"', 1),
]


def edit(path, rules):
    text = open(path, encoding='utf-8').read()
    for old, new, n in rules:
        found = text.count(old)
        assert found == n, f'{path}: expected {n} of {old!r}, found {found}'
        text = text.replace(old, new)
    assert 'ADS1299IPAGR' not in text and 'C476817' not in text, f'{path}: an 8-channel part field is left'
    open(path, 'w', encoding='utf-8').write(text)
    print(f'{path}: {sum(n for _, _, n in rules)} fields changed')


if __name__ == '__main__':
    edit(sys.argv[1], SCH)
    edit(sys.argv[2], PCB)
