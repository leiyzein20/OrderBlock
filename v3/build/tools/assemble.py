"""Build one script from the parts. Usage: python3 assemble.py MAP|SIG OUT part1 part2 ...
Lines between //@@MAP and //@@END go only into the Map script, //@@SIG ... //@@END only into Signals;
everything else goes into both."""
import sys
target, out, parts = sys.argv[1], sys.argv[2], sys.argv[3:]
assert target in ("MAP", "SIG")
res, mode = [], None
for p in parts:
    for n, line in enumerate(open(p).read().split('\n'), 1):
        t = line.strip()
        if t in ("//@@MAP", "//@@SIG"):
            assert mode is None, f"nested marker {p}:{n}"
            mode = t[4:]
            continue
        if t == "//@@END":
            assert mode is not None, f"END without start {p}:{n}"
            mode = None
            continue
        if mode is None or mode == target:
            res.append(line)
    assert mode is None, f"unclosed marker in {p}"
src = '\n'.join(res).rstrip('\n') + '\n'
open(out, 'w').write(src)
print("wrote", out, src.count('\n'), "lines")
