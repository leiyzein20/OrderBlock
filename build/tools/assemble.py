import sys
target = sys.argv[1]          # MAP or TRADE
out = sys.argv[2]
parts = sys.argv[3:]
res = []; mode = None
for p in parts:
    for line in open(p).read().split('\n'):
        t = line.strip()
        if t in ('//@@MAP', '//@@TRADE'):
            assert mode is None, (p, line); mode = t[4:]; continue
        if t == '//@@END':
            assert mode is not None, (p, line); mode = None; continue
        if mode is None or mode == target:
            res.append(line)
    assert mode is None, ('unclosed block in', p)
open(out, 'w').write('\n'.join(res))
