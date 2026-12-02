"""Pine forbids reassigning (:=, +=, -=) a GLOBAL variable inside a function. List any such case."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinelex import clean
import re, sys
s = open(sys.argv[1]).read()
code = clean(s)
lines = code.split('\n')
i, issues = 0, 0
while i < len(lines):
    m = re.match(r'^(method\s+)?(\w+)\s*\(([^)]*)\)\s*=>\s*$', lines[i])
    if m:
        params = {p.strip().split()[-1] for p in m.group(3).split(',') if p.strip()}
        j, body = i + 1, []
        while j < len(lines) and (not lines[j].strip() or lines[j].startswith(' ')):
            body.append(lines[j]); j += 1
        local = set(params)
        for l in body:
            local |= set(re.findall(r'^\s*(?:var\s+|varip\s+)?(?:[A-Za-z_][\w<>]*\s+)?([A-Za-z_]\w*)\s*=(?!=)', l))
            for d in re.findall(r'for\s+(?:\[(\w+),\s*(\w+)\]|(\w+))', l):
                local |= {x for x in d if x}
            t = re.match(r'^\s*\[([^\]]+)\]\s*=', l)
            if t:
                local |= {x.strip() for x in t.group(1).split(',')}
        for l in body:
            for a in re.findall(r'(?<![\.\w])([A-Za-z_]\w*)\s*(?::=|\+=|-=)', l):
                if a not in local:
                    issues += 1
                    print(m.group(2), "reassigns global", a)
        i = j
    else:
        i += 1
print("global reassignments inside functions:", issues)
