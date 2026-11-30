import re, sys
src = open(sys.argv[1]).read()
code = re.sub(r'"(?:[^"\\]|\\.)*"', '""', src)
code = re.sub(r'//[^\n]*', '', code)
defs = {}
for m in re.finditer(r'^(\w+)\s*\(([^)]*)\)\s*=>', code, re.M):
    ps = [p for p in m.group(2).split(',') if p.strip()]
    defs[m.group(1)] = len(ps)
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
for name, k in defs.items():
    for m in re.finditer(r'(?<![\w\.])' + name + r'\(', code):
        line_start = code.rfind('\n', 0, m.start()) + 1
        if re.match(r'\s*' + name + r'\s*\([^)]*\)\s*=>', code[line_start:line_start+400]) and code[line_start:m.start()].strip() == '':
            continue
        n = args_at(code, m.end() - 1)
        if n != k:
            bad += 1
            ln = code.count('\n', 0, m.start()) + 1
            print(f"line {ln}: {name} called with {n} args, defined with {k}")
print("functions:", len(defs), "mismatches:", bad)
