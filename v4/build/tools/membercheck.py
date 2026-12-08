"""Every obj.name must be a declared UDT field, a user method, a Pine built-in method or a namespace member."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinelex import clean
code = clean(open(sys.argv[1]).read())
fields, intype = set(), False
for l in code.split('\n'):
    if re.match(r'^type\s+\w+', l):
        intype = True
        continue
    if intype:
        if l.startswith('    ') and l.strip():
            fields.add(re.match(r'^\s+(?:\w+<[^>]+>|\w+)\s+(\w+)', l).group(1))
            continue
        intype = False
methods = set(re.findall(r'^method\s+(\w+)', code, re.M))
types = set(re.findall(r'^(?:type|enum)\s+(\w+)', code, re.M))
builtin = set("""push pop shift unshift get set size clear insert remove last first sum median copy includes join slice delete
set_right set_left set_top set_bottom set_text set_bgcolor set_border_color set_border_style set_text_color set_lefttop
set_rightbottom set_x set_y set_xy set_xy1 set_xy2 set_x2 set_y1 set_y2 set_color set_style set_textcolor set_tooltip
get_text get_x get_y set_extend cell merge_cells new set_width sort_indices put keys values contains""".split())
ns = {'ta', 'math', 'str', 'array', 'label', 'line', 'box', 'table', 'color', 'input', 'request', 'timeframe', 'syminfo',
      'barstate', 'chart', 'xloc', 'yloc', 'size', 'text', 'extend', 'position', 'display', 'alert', 'log', 'runtime',
      'barmerge', 'dayofweek', 'format', 'order', 'shape', 'location', 'plot'} | types
nsm = {m.group(2) for m in re.finditer(r'\b(\w+)\.(\w+)', code) if m.group(1) in ns}
used = set(re.findall(r'(?<=[\w\)\]])\.(\w+)', code))
bad = sorted(u for u in used if u not in fields | methods | builtin | nsm and not u.isdigit())
print("unknown member names:", bad)
