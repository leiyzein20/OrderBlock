"""Size of the script's MAIN BODY (CE10295): tokens and statements outside function / method bodies and
outside type / enum declarations. Inputs and var declarations count; function bodies do not."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinelex import clean
import re, sys
src = open(sys.argv[1]).read()
code = clean(src)
TOK = re.compile(r'"(?:[^"\\]|\\.)*"|#[0-9A-Fa-f]{6,8}|[A-Za-z_][A-Za-z0-9_]*|\d+\.?\d*(?:e-?\d+)?|:=|==|!=|<=|>=|=>|\+=|-=|[^\s\w]')
main, skip = [], False
for ln in code.split('\n'):
    if re.match(r'^(method\s+)?\w+\s*\([^)]*\)\s*=>', ln) or re.match(r'^(type|enum)\s+\w+', ln):
        skip = True
        if re.match(r'^(method\s+)?\w+\s*\([^)]*\)\s*=>\s*\S', ln):   # one-line function
            skip = False
        continue
    if ln and not ln[0].isspace():
        skip = False
    if not skip and ln.strip():
        main.append(ln)
toks = sum(len(TOK.findall(l)) for l in main)
print(f"main body: {len(main)} lines, {toks} tokens, {sum(1 for l in main if not l[0].isspace())} top-level statements")
