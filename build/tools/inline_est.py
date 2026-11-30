import re, sys
from functools import lru_cache
src = open(sys.argv[1]).read()
code = re.sub(r'//[^\n]*', '', src)
TOK = re.compile(r'"(?:[^"\\]|\\.)*"|#[0-9A-Fa-f]{6,8}|[A-Za-z_][A-Za-z0-9_]*|\d+\.?\d*(?:e-?\d+)?|:=|==|!=|<=|>=|=>|\+=|-=|[^\s\w]')
lines = code.split('\n')
bodies = {}; cur = None; glob = []
for ln in lines:
    m = re.match(r'^(\w+)\s*\([^)]*\)\s*=>(.*)$', ln)
    if m:
        cur = m.group(1); bodies[cur] = [ln]
        if m.group(2).strip(): cur = None
        continue
    if ln and not ln[0].isspace(): cur = None
    (bodies[cur] if cur else glob).append(ln)
names = set(bodies)
def calls(text):
    out = {}
    for n in names:
        k = len(re.findall(r'(?<![\w\.])' + n + r'\(', text))
        if k: out[n] = k
    return out
own = {n: len(TOK.findall('\n'.join(b))) for n, b in bodies.items()}
cl = {n: calls('\n'.join(b[1:]) if len(b) > 1 else b[0].split('=>',1)[1]) for n, b in bodies.items()}
@lru_cache(None)
def expanded(n):
    return own[n] + sum(k * expanded(m) for m, k in cl[n].items() if m != n)
g = '\n'.join(glob)
gcalls = calls(g)
total = len(TOK.findall(g)) + sum(k * expanded(m) for m, k in gcalls.items())
print("estimated inlined tokens:", total)
contrib = {m: k * expanded(m) for m, k in gcalls.items()}
for m, v in sorted(contrib.items(), key=lambda x: -x[1])[:18]:
    print(f"  {m:16s} sites={gcalls[m]:3d} expanded={expanded(m):6d} total={v}")
print("global tokens:", len(TOK.findall(g)))
