"""Concatenate the v3 parts into one Pine file. Usage: python3 assemble.py OUT part1 part2 ..."""
import sys
out = sys.argv[1]
src = '\n'.join(open(p).read().rstrip('\n') for p in sys.argv[2:]) + '\n'
open(out, 'w').write(src)
print("wrote", out, src.count('\n'), "lines")
