"""Line-based cleaner shared by the checkers: replaces every string literal with "" and removes // comments,
without being fooled by // inside strings (e.g. " // ") or quotes inside comments."""


def clean_line(line):
    out, i, n = [], 0, len(line)
    while i < n:
        ch = line[i]
        if ch in '"\'':
            q = ch
            j = i + 1
            while j < n and line[j] != q:
                j += 2 if line[j] == '\\' else 1
            out.append('""')
            i = j + 1
        elif ch == '/' and i + 1 < n and line[i + 1] == '/':
            break
        else:
            out.append(ch)
            i += 1
    return ''.join(out).rstrip()


def clean(src):
    return '\n'.join(clean_line(l) for l in src.split('\n'))
