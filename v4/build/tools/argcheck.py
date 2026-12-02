"""Argument-count check for user functions f(...) and methods x.m(...) (named args counted too)."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinelex import clean
import re, sys
src = open(sys.argv[1]).read()
code = clean(src)
funcs, meths = {}, {}
for m in re.finditer(r'^(method\s+)?(\w+)\s*\(([^)]*)\)\s*=>', code, re.M):
    ps = [p for p in m.group(3).split(',') if p.strip()]
    (meths if m.group(1) else funcs)[m.group(2)] = len(ps) - (1 if m.group(1) else 0)
def args_at(s, i):
    depth = 0; n = 0; j = i; any_tok = False
    while j < len(s):
        ch = s[j]
        if ch in '([':
            depth += 1
            if depth > 1: any_tok = True
        elif ch in ')]':
            depth -= 1
            if depth == 0: return n + (1 if any_tok else 0)
        elif ch == ',' and depth == 1: n += 1
        elif not ch.isspace() and depth >= 1: any_tok = True
        j += 1
    return -1
bad = 0
for table, pat in ((funcs, r'(?<![\w\.]){}\('), (meths, r'\.{}\(')):
    for name, k in table.items():
        for m in re.finditer(pat.format(name), code):
            ls = code.rfind('\n', 0, m.start()) + 1
            if re.match(r'(method\s+)?' + name + r'\s*\(', code[ls:ls + 200]):
                continue
            n = args_at(code, m.end() - 1)
            if n != k:
                bad += 1
                print(f"line {code.count(chr(10), 0, m.start()) + 1}: {name} called with {n} args, defined with {k}")
print("functions:", len(funcs), "methods:", len(meths), "mismatches:", bad)
