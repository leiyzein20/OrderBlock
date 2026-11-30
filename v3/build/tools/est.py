"""Rough compiled-size estimate: tokens with every user function / method body inlined at each call site.
Calibration from v2: TradingView's compiled count was about 1.73 x this estimate."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinelex import clean
import re, sys
from functools import lru_cache
src = open(sys.argv[1]).read()
code = clean(src)
TOK = re.compile(r'"(?:[^"\\]|\\.)*"|#[0-9A-Fa-f]{6,8}|[A-Za-z_][A-Za-z0-9_]*|\d+\.?\d*(?:e-?\d+)?|:=|==|!=|<=|>=|=>|\+=|-=|[^\s\w]')
bodies, kind, glob, cur = {}, {}, [], None
for ln in code.split('\n'):
    m = re.match(r'^(method\s+)?(\w+)\s*\([^)]*\)\s*=>(.*)$', ln)
    if m:
        cur = m.group(2); bodies[cur] = [ln]; kind[cur] = bool(m.group(1))
        if m.group(3).strip(): cur = None
        continue
    if ln and not ln[0].isspace(): cur = None
    (bodies[cur] if cur else glob).append(ln)
def calls(text):
    out = {}
    for n in bodies:
        pat = (r'\.' if kind[n] else r'(?<![\w\.])') + n + r'\('
        k = len(re.findall(pat, text))
        if k: out[n] = k
    return out
own = {n: len(TOK.findall('\n'.join(b))) for n, b in bodies.items()}
cl = {n: calls('\n'.join(b[1:]) if len(b) > 1 else b[0].split('=>', 1)[1]) for n, b in bodies.items()}
@lru_cache(None)
def ex(n, depth=0):
    return own[n] + sum(k * ex(m, depth + 1) for m, k in cl[n].items() if m != n and depth < 20)
g = '\n'.join(glob)
gc = calls(g)
total = len(TOK.findall(g)) + sum(k * ex(m) for m, k in gc.items())
print("estimated inlined tokens:", total, " -> compiled approx", int(total * 1.73), "of 100,256")
for m, v in sorted(((m, k * ex(m)) for m, k in gc.items()), key=lambda x: -x[1])[:15]:
    print(f"  {m:14s} sites={gc[m]:3d} expanded={ex(m):6d} total={v}")
print("global tokens:", len(TOK.findall(g)))
