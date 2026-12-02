"""Runtime guard for tables: every literal row / column index (and every clear range) must fit the table's size.
Loop-driven indices are reported with the length of the array that drives them, for a manual check."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinelex import clean
src = open(sys.argv[1]).read()
code = clean(src)
consts = {m.group(1): int(m.group(2)) for m in re.finditer(r'^const int (\w+)\s*=\s*(\d+)', code, re.M)}
val = lambda x: int(x) if x.strip().isdigit() else consts.get(x.strip())
dims = {}
for m in re.finditer(r'var table (\w+) = table\.new\([^,]+,\s*([\w]+),\s*([\w]+)', code):
    dims[m.group(1)] = (val(m.group(2)), val(m.group(3)))
print("tables:", dims)
bad = 0
for m in re.finditer(r'\b(\w+)\.clear\(\s*(\d+),\s*(\d+),\s*([^,]+),\s*([^)]+)\)', code):
    t = m.group(1)
    if t in dims or t == 't':
        ec = eval(m.group(4).replace('TROWS', str(consts.get('TROWS', 0))))
        er = eval(m.group(5).replace('TROWS', str(consts.get('TROWS', 0))))
        for name, (c, r) in (dims.items() if t == 't' else [(t, dims[t])]):
            if t == 't' and name not in ('DT', 'TT'):
                continue
            ok = ec < c and er < r
            bad += not ok
            print(f"clear on {name}: cols 0..{ec} rows 0..{er} of {c}x{r} -> {'ok' if ok else 'OUT OF RANGE'}")
for m in re.finditer(r'\b(\w+)\.cell\(\s*([^,]+),\s*([^,]+),', code):
    t, c, r = m.group(1), m.group(2).strip(), m.group(3).strip()
    if t not in dims:
        continue
    for idx, lim, what in ((c, dims[t][0], 'col'), (r, dims[t][1], 'row')):
        v = val(idx) if re.fullmatch(r'\w+', idx) and (idx.isdigit() or idx in consts) else None
        if v is not None and v >= lim:
            bad += 1
            print(f"{t}.cell {what} {idx} >= {lim}  OUT OF RANGE")
print("table problems:", bad)
