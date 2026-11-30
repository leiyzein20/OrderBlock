"""Allowed vs blocked expectancy from XAU SMC v3 Pine Logs (Debug mode on).

Usage:  python -m v3.reference.tools.shadow_stats LOGFILE [--gross]
Reads CAND;v3;... and OUT;v3;... lines. Only shadow outcomes (isShadow = true) are counted, so every
candidate is counted exactly once whether or not it was traded. Results are in R, net of spread
(use --gross to add the spread back is not possible from logs; net is the honest figure).
"""
import sys
from collections import defaultdict

from v3.reference.quality import shadow_stats


def load(path):
    cands, outs = {}, {}
    for raw in open(path, encoding="utf-8", errors="replace"):
        line = raw.strip()
        i = line.find("CAND;v3;")
        j = line.find("OUT;v3;")
        if i >= 0:
            f = line[i:].split(";")
            # CAND;v3;build;id;tNY;dir;sessTag;bits;ff;sbits;score;grade;grade7;chop;atrR;x4;x1;x15;x5;entry;sl;tp1;tp2;tp3;tag;nearR;riskPct;riskSt;allowed
            cands[f[3]] = {"t": f[4], "dir": f[5], "sess": f[6], "bits": f[7], "ff": f[8], "grade": f[11],
                           "allowed": f[-1].lower() == "true"}
        elif j >= 0:
            f = line[j:].split(";")
            # OUT;v3;id;exitCode;resR;resUSD;mfe;mae;retested;isShadow
            if f[-1].lower() == "true":
                outs[f[2]] = {"code": f[3], "R": float(f[4]), "usd": float(f[5]), "mfe": float(f[6]), "mae": float(f[7])}
    return cands, outs


def report(cands, outs):
    rows = [(cands[k]["allowed"], v["R"]) for k, v in outs.items() if k in cands]
    st = shadow_stats(rows)
    print(f"setups with an outcome: {len(rows)}")
    print(f"allowed: n={st['allowed_n']:4d}  expectancy {st['allowed_mean']:+.2f}R")
    print(f"blocked: n={st['blocked_n']:4d}  expectancy {st['blocked_mean']:+.2f}R")
    by = defaultdict(list)
    for k, v in outs.items():
        c = cands.get(k)
        if c is None:
            continue
        by[("gate", c["ff"] or "ALLOWED")].append(v["R"])
        by[("grade", c["grade"])].append(v["R"])
        by[("session", c["sess"])].append(v["R"])
    for key in sorted(by):
        xs = by[key]
        print(f"  {key[0]:8s} {key[1]:10s} n={len(xs):4d}  {sum(xs) / len(xs):+.2f}R")
    return st


if __name__ == "__main__":
    report(*load(sys.argv[1]))
