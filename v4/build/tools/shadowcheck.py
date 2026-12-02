"""Report variables declared twice in one scope (error) or re-declared in a nested scope while the
outer one is still visible (Pine shadowing warning). Function parameters count as the outer scope."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinelex import clean
import re, sys
src = open(sys.argv[1]).read()
code = clean(src)
lines = code.split('\n')
decl_re = re.compile(r'^\s*(?:var\s+|varip\s+|const\s+)?(?:(?:array|map|matrix)<[^>]+>\s+|[A-Za-z_]\w*\s+)?([A-Za-z_]\w*)\s*=(?!=)')
stack = [(0, {})]      # (indent, {name: line})
pending = {}
in_type = False
problems = 0
for no, raw in enumerate(lines, 1):
    if not raw.strip():
        continue
    ind = len(raw) - len(raw.lstrip(' '))
    if in_type and ind > 0:
        continue
    in_type = False
    while stack and stack[-1][0] > ind:
        stack.pop()
    if stack[-1][0] < ind:
        stack.append((ind, dict(pending)))
    pending = {}
    s = raw.strip()
    if re.match(r'(type|enum)\s+\w+', s) and ind == 0:
        in_type = True
        continue
    fm = re.match(r'^(?:method\s+)?(\w+)\s*\(([^)]*)\)\s*=>(.*)$', s) if ind == 0 else None
    if fm:
        pending = {p.strip().split()[-1]: no for p in fm.group(2).split(',') if p.strip()}
        continue
    news = []
    m = re.match(r'^for\s+(\w+)\s*=', s) or re.match(r'^for\s+(\w+)\s+in\b', s)
    if m:
        pending = {m.group(1): no}
        news = [m.group(1)]
    m = re.match(r'^for\s+\[(\w+),\s*(\w+)\]\s+in', s)
    if m:
        pending = {m.group(1): no, m.group(2): no}
        news = list(m.groups())
    tm = re.match(r'^\[([^\]]+)\]\s*=(?!=)', s)
    if tm:
        news = [x.strip() for x in tm.group(1).split(',')]
    else:
        dm = decl_re.match(raw)
        if dm and not s.startswith(('if ', 'else', 'for ', 'while ')):
            news = [dm.group(1)]
    for n in news:
        for lvl, (sind, names) in enumerate(stack):
            if n in names and not (s.startswith('for') and lvl == len(stack) - 1 and False):
                where = "same scope" if lvl == len(stack) - 1 else "outer scope"
                if s.startswith('for') and n in pending:
                    where = "outer scope (loop variable)"
                problems += 1
                print(f"line {no}: '{n}' already declared in {where} (line {names[n]})")
                break
        if not s.startswith('for'):
            stack[-1][1][n] = no
print("redeclarations:", problems)
