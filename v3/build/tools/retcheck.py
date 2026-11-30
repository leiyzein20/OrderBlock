"""CE10235 guard: list functions / methods whose LAST body statement is a compound statement
(if / for / while / switch). Pine uses that block as the return value and requires every branch
to end with the same type, so such bodies must end with an explicit return expression instead."""
import re, sys
lines = open(sys.argv[1]).read().split('\n')
bad = 0
i = 0
while i < len(lines):
    m = re.match(r'^(method\s+)?(\w+)\s*\([^)]*\)\s*=>\s*$', lines[i])
    if m:
        j = i + 1
        last = None
        while j < len(lines) and (not lines[j].strip() or lines[j].startswith(' ') or lines[j].strip().startswith('//')):
            l = lines[j]
            if l.strip() and not l.strip().startswith('//') and len(l) - len(l.lstrip()) == 4:
                last = (j + 1, l.strip())
            j += 1
        if last and re.match(r'^(if |else|for |while |switch)', last[1]):
            bad += 1
            print(f"{m.group(2)} (line {i + 1}) ends with compound statement at line {last[0]}: {last[1][:50]}")
        i = j
    else:
        i += 1
print("compound-ending bodies:", bad)
