"""Scope-aware undeclared-identifier check for Pine v6 (indentation blocks, functions and methods)."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinelex import clean
import re, sys
src = open(sys.argv[1]).read()
code = clean(src)
lines = code.split('\n')
B = set("""true false na and or not if else for to in while break continue switch var varip by method type enum const
int float bool string color box line label table array map matrix void linefill polyline chart
indicator input request ta math str box line label table time time_close timenow volume high low open close bar_index
barstate syminfo timeframe chart runtime log alert plot plotshape shape location bgcolor display xloc yloc size text font position order
barmerge extend last_bar_index year month dayofmonth dayofweek hour minute timestamp nz format shape location
weekofyear""".split())
glob = set()
for m in re.finditer(r'^(?:method\s+)?(\w+)\s*\([^)]*\)\s*=>', code, re.M): glob.add(m.group(1))
for m in re.finditer(r'^(?:type|enum)\s+(\w+)', code, re.M): glob.add(m.group(1))
decl_re = re.compile(r'^\s*(?:var\s+|varip\s+|const\s+)?(?:(?:array|map|matrix)<[^>]+>\s+|[A-Za-z_]\w*\s+)?([A-Za-z_]\w*)\s*=(?!=)')
stack = [(0, set())]
pending = set()
in_typeblock = False
errors = []
for no, raw in enumerate(lines, 1):
    if not raw.strip():
        continue
    ind = len(raw) - len(raw.lstrip(' '))
    if in_typeblock and ind > 0:
        continue
    in_typeblock = False
    while stack and stack[-1][0] > ind:
        stack.pop()
    if stack[-1][0] < ind:
        stack.append((ind, set(pending)))
        pending = set()
    else:
        pending = set()
    s = raw.strip()
    if re.match(r'(type|enum)\s+\w+$', s):
        in_typeblock = True
        continue
    line_decl = set()
    fm = re.match(r'^(?:method\s+)?(\w+)\s*\(([^)]*)\)\s*=>(.*)$', s) if ind == 0 else None
    body = s
    if fm:
        params = {p.strip().split()[-1].split('=')[0] for p in fm.group(2).split(',') if p.strip()}
        if fm.group(3).strip():
            line_decl |= params; body = fm.group(3)
        else:
            pending = params; continue
    m = re.match(r'^for\s+(\w+)\s*=', s) or re.match(r'^for\s+(\w+)\s+in\b', s)
    if m: pending = {m.group(1)}
    m = re.match(r'^for\s+\[(\w+),\s*(\w+)\]\s+in', s)
    if m: pending = set(m.groups())
    tm = re.match(r'^\[([^\]]+)\]\s*=(?!=)', s)
    newdecl = set()
    if tm: newdecl = {x.strip() for x in tm.group(1).split(',')}
    dm = decl_re.match(raw)
    if dm and not s.startswith(('if ', 'else', 'for ', 'while ')): newdecl.add(dm.group(1))
    visible = set().union(*[sc for _, sc in stack]) | glob | B | line_decl | pending
    usage = body
    if dm and not tm:
        usage = body[body.index('=') + 1:] if '=' in body else body
    if tm:
        usage = body[body.index(']') + 1:]
    for mm in re.finditer(r'(?<![\.\w#])([A-Za-z_]\w*)(?!\w)', usage):
        n = mm.group(1)
        rest = usage[mm.end():]
        if re.match(r'\s*=(?!=)', rest) and '(' in usage[:mm.start()]:
            continue
        if n not in visible:
            errors.append((no, n))
    stack[-1][1].update(newdecl)
for no, n in errors:
    print(f"line {no}: '{n}' not visible here")
print("checked; problems:", len(errors))
