import sys
from pynescript.ast import parse
src = open(sys.argv[1]).read()
try:
    parse(src)
    print("PARSE OK")
except Exception as e:
    print("PARSE ERROR:", e)
