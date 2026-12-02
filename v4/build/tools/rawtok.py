"""Raw token count (each token once, comments removed) plus a breakdown by kind."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinelex import clean
src = open(sys.argv[1]).read()
TOK = re.compile(r'"(?:[^"\\]|\\.)*"|#[0-9A-Fa-f]{6,8}|[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*|\d+\.?\d*(?:e-?\d+)?|:=|==|!=|<=|>=|=>|\+=|-=|[^\s\w]')
code = re.sub(r'//[^\n]*', '', '\n'.join(l for l in src.split('\n')))   # keep strings: count each as one token
code = clean(src)
toks = TOK.findall(code)
dotted = sum(1 for t in toks if '.' in t and not t[0].isdigit())
print(f"{sys.argv[1].split('/')[-1]}: raw tokens {len(toks)} (dotted names counted as one: {dotted}); split-dotted total {len(toks) + sum(t.count('.') * 2 for t in toks if '.' in t and not t[0].isdigit())}")
