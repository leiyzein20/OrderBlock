"""Round trip: Python events written in the Pine log format must compare as MATCH; a changed price must not."""
import random
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from reference.bars import Bar
from reference.zone_engine import ZoneEngine
from reference.tools import compare_events as ce

NY = ZoneInfo("America/New_York")


def fmt(t):
    return datetime.fromtimestamp(t / 1000, tz=timezone.utc).astimezone(NY).strftime("%Y-%m-%dT%H:%M")


def walk(n=600, seed=7):
    random.seed(seed)
    t0 = int(datetime(2026, 12, 1, 0, 0, tzinfo=NY).timestamp() * 1000)
    bars, p = [], 3650.0
    for i in range(n):
        o = p
        c = o + random.gauss(0, 3.0)
        h = max(o, c) + abs(random.gauss(0, 1.5))
        l = min(o, c) - abs(random.gauss(0, 1.5))
        bars.append(Bar(round(o, 2), round(h, 2), round(l, 2), round(c, 2), t0 + i * 900_000))
        p = c
    return bars


def log_lines(bars):
    lines = [f"BAR;{fmt(b.t)};{b.o};{b.h};{b.l};{b.c}" for b in bars]
    for code, te, a, b, t0 in ZoneEngine().run([Bar(x.o, x.h, x.l, x.c, x.t) for x in bars]):
        if abs(code) in (1, 2, 3, 4, 10, 20):
            lines.append(f"EVT;v2;15m;{code};{fmt(t0)};{a:.2f};{(b or 0):.2f};0;{fmt(te)}")
    return lines


def test_round_trip_match(tmp_path, capsys):
    bars = walk()
    f = tmp_path / "log.txt"
    lines = log_lines(bars)
    assert sum(1 for x in lines if x.startswith("EVT")) > 20
    f.write_text("\n".join(lines))
    assert ce.main(["--logs", str(f)]) == 0
    assert "MATCH" in capsys.readouterr().out


def test_mismatch_is_reported(tmp_path, capsys):
    bars = walk()
    lines = log_lines(bars)
    i = next(k for k, x in enumerate(lines) if x.startswith("EVT;v2;15m;1") or x.startswith("EVT;v2;15m;-1"))
    parts = lines[i].split(";")
    parts[5] = f"{float(parts[5]) + 1:.2f}"
    lines[i] = ";".join(parts)
    f = tmp_path / "log.txt"
    f.write_text("\n".join(lines))
    assert ce.main(["--logs", str(f)]) == 1
    assert "FIRST MISMATCH" in capsys.readouterr().out
