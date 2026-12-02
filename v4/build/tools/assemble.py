"""Build one script from the parts. Usage: python3 assemble.py MAP|SIG OUT part1 part2 ...
Lines between //@@MAP and //@@END go only into the Map script, //@@SIG ... //@@END only into Signals;
everything else (the shared core) goes into both.

CORE_HASH: the first 8 hex characters of the sha256 of the shared core (the lines that go into BOTH scripts,
excluding the line that holds the hash itself). It is written into the "@@CORE@@" placeholder, so Map and
Signals built from the same core always show the same CORE value, and any edit to shared logic changes it.
Use --check to verify that OUT is exactly what the parts produce (fails on drift)."""
import hashlib
import sys

args = sys.argv[1:]
check = "--check" in args
args = [a for a in args if a != "--check"]
target, out, parts = args[0], args[1], args[2:]
assert target in ("MAP", "SIG")
res, core, mode = [], [], None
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
        if mode is None and "@@CORE@@" not in line:
            core.append(line)
        if mode is None or mode == target:
            res.append(line)
    assert mode is None, f"unclosed marker in {p}"
h = hashlib.sha256('\n'.join(core).encode()).hexdigest()[:8]
src = ('\n'.join(res).rstrip('\n') + '\n').replace("@@CORE@@", h)
if check:
    cur = open(out).read()
    if cur != src:
        print("DRIFT:", out, "differs from the parts")
        sys.exit(1)
    print("ok", out, "core", h)
else:
    open(out, 'w').write(src)
    print("wrote", out, src.count('\n'), "lines, core", h)
