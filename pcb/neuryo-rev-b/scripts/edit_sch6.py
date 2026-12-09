"""Rev B schematic, self-review (9 Dec 2026): BOM part numbers from the owner's JLCPCB test quote (draft, not ordered).
usage: python3 edit_sch6.py in.kicad_sch out.kicad_sch
No connection or value changes: only the MPN, LCSC, Reference MPN and Fallback fields.

The quote matched these rows to the reference board's own parts (the MPNs of the Low-Cost-EEG production BOM), which
the 5th pass had replaced with in-stock equivalents because LCSC showed zero stock on 11 Nov. The reference part goes
back into MPN/LCSC; the 5th-pass equivalent moves to a new "Fallback" field (jlcbom.py puts it in the BOM note), to
use if JLCPCB is short of the reference part at order time. Every LCSC number was checked on its LCSC page (9 Dec):
MPN, value, tolerance, rating, case. C2/C3/C49: the reference Murata GCJ21BR71C475KA01K has no JLCPCB match; the quote
used Yageo CC0805KKX7R7BB475 (C277499, 4.7 uF 10 % 16 V X7R 0805). Not taken from the quote: C50 (the quote's C171819
is a TDK CGA3E2X7R1H103K080AA, 10 nF, not the 100 nF C50 needs; C14663 stays)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sch import *

src, dst = sys.argv[1], sys.argv[2]
s = parse(open(src).read())
log = []

# refs: (MPN, LCSC, Reference MPN or None to remove the field, Fallback)
BOM6 = {
    'R1': ('Vishay MCT06030D1303BP100', 'C1706338', None, 'Yageo RT0603BRD07130KL (C861109)'),
    'R9': ('Vishay MCT06030C1004FPW00', 'C2107808', None, 'UNI-ROYAL 0603WAF1004T5E (C22935, thick film)'),
    'R10': ('Vishay MCT06030D5102BP500', 'C1700586', None, 'Yageo RT0603BRD0751KL (C861458)'),
    'R11 R12 R13 R14 R15 R16 R17 R18 R19 R20 R21 R22 R23 R24 R25 R26 R27':
        ('Vishay MCT06030D2201BP500', 'C1702497', None, 'Yageo RT0603BRD072K2L (C861295)'),
    'C9 C33': ('Murata GRJ21BR61E106KE01L', 'C668336', None, 'Samsung CL21A106KAYNNNE (C15850)'),
    'C14': ('Murata GRM1885C2A152JA01D', 'C710906', None, 'Murata GRM1885C1H152JA01D (C162204, 50 V)'),
    'C2 C3 C49': ('Yageo CC0805KKX7R7BB475', 'C277499', 'Murata GCJ21BR71C475KA01K', 'Samsung CL21B475KOFNNNE (C107365)'),
}


def by_ref(r):
    return [y for y in kids(s, 'symbol') if ref_of(y) == r]


def set_field(y, name, value):
    for p in kids(y, 'property'):
        if p[1] == name:
            p[2] = value
            return
    a = kid(y, 'at')
    i = max(i for i, x in enumerate(y) if isinstance(x, list) and x[0] == 'property')
    y.insert(i + 1, ['property', name, value, ['at', a[1], a[2], '0'], ['hide', Sym('yes')],
                     ['effects', ['font', ['size', '1.27', '1.27']]]])


def del_field(y, name):
    y[:] = [x for x in y if not (isinstance(x, list) and x and x[0] == 'property' and x[1] == name)]


for refs, (mpn, lcsc, ref_mpn, fallback) in BOM6.items():
    for r in refs.split():
        ys = by_ref(r)
        assert ys, r
        for y in ys:
            set_field(y, 'MPN', mpn)
            set_field(y, 'LCSC', lcsc)
            if ref_mpn:
                set_field(y, 'Reference MPN', ref_mpn)
            else:
                del_field(y, 'Reference MPN')
            set_field(y, 'Fallback', fallback)
    log.append('%-60s MPN %s, LCSC %s, fallback %s' % (refs[:60], mpn, lcsc, fallback))

open(dst, 'w').write(dump(numify(s)) + '\n')
open(dst + '.log', 'w').write('\n'.join(log) + '\n')
print('\n'.join(log))
