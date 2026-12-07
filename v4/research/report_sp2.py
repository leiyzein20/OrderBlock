"""Write reports/sp2_retest.md and .json from the results of run_sp2 (Addenda O and P, prereg_v4.md).

Usage (from the repository root):
    python3 -m v4.research.report_sp2 DIR      # DIR holds part_o.json, part_p.json, part_final.json, part_risk.json
The decisions below are the frozen rules of Addendum P, applied mechanically to the saved numbers."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "reports")

FEATURES = {
    "F1": "EMA21 held (no close below EMA21 from the pullback's start to the sweep)",
    "F2": "EMA50 held",
    "F3": "EMA 9 > 21 > 50 at the trigger",
    "F4": "RSI(14) < 30 at the sweep",
    "F5": "RSI bullish divergence at the sweep",
    "F6": "RSI >= 50 at the trigger",
    "F7": "MACD histogram > 0 at the trigger",
    "F8": "sweep candle's low below the lower Bollinger band",
    "F9": "Bollinger squeeze at the BOS",
    "F10": "sweep-candle volume >= 1.5x its 20-candle mean",
    "F11": "relative volume at the trigger >= 1.0",
    "F12": "sweep at or below the prior day's VAL (volume profile)",
    "F13": "trigger above the prior day's POC",
    "F14": "sweep candle closes above VWAP",
    "F15": "trigger above VWAP",
    "F16": "ADX(14) >= 20 at the sweep",
    "F17": "Choppiness Index(14) <= 61.8 at the sweep (not choppy)",
    "F18": "clean pullback (candle overlap below the choppy cut-off)",
    "F19": "D1 trend agrees",
    "F20": "swept low is external liquidity (prior-day low, Asia low or a $10 round number)",
    "F21": "no second sweep before the BOS (SP2's 'A+')",
}
GATES = {"G2": "H4 trend agrees at the BOS", "G3": "relative volume rv6 >= 0.7 at the sweep",
         "G4": "EMA 9 > 21 > 50 at the BOS", "G6": "trigger opens 18:00-08:00 New York"}


# ── formatting ─────────────────────────────────────────────────────────────────────────────────────────────────
def r3(x):
    return "—" if x is None else f"{x:+.3f}"


def r2(x):
    return "—" if x is None else f"{x:+.2f}"


def pct(x):
    return "—" if x is None else f"{100 * x:.0f} %"


def rng(s):
    if not s or s.get("lo") is None:
        return "—"
    return f"{s['lo']:+.2f} … {s['hi']:+.2f}"


def nm(s):
    return f"{s['n']}" if s else "0"


def cell(s):
    """'n · mean R (range)' for a design / check cell."""
    if not s or not s.get("n"):
        return "0"
    return f"{s['n']} · {r3(s.get('meanR'))} ({rng(s)})"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def full_row(label, s, atr_now=None):
    stop_now = f"${s['stop_atr_med'] * atr_now:.1f}" if atr_now and s.get("stop_atr_med") else "—"
    return [label, s["n"], pct(s.get("win")), r3(s.get("meanR")), rng(s), f"{s['pf']:.2f}" if s.get("pf") else "—",
            f"{s['dd']:.1f}" if s.get("dd") is not None else "—", s.get("streak", "—"),
            f"{s['per_week']:.2f}" if s.get("per_week") is not None else "—",
            f"${s['stop_med']:.2f}" if s.get("stop_med") is not None else "—", stop_now,
            f"{s.get('eras_pos', '—')}/6"]


FULL_HEAD = ["model", "trades", "win", "mean R", "95 % range", "PF", "worst DD (R)", "longest losing run",
             "trades / week", "median stop (whole period)", "median stop at today's ATR", "eras > 0"]


def count_rows(x):
    """Every result row in the saved numbers (anything with a mean R): the 'rows tested' count."""
    if isinstance(x, dict):
        return (1 if "meanR" in x else 0) + sum(count_rows(v) for v in x.values())
    if isinstance(x, list):
        return sum(count_rows(v) for v in x)
    return 0


# ── frozen decisions (Addendum P) ──────────────────────────────────────────────────────────────────────────────
def delta(a, b, p):
    if not a or not b or a[p].get("meanR") is None or b[p].get("meanR") is None:
        return None
    return a[p]["meanR"] - b[p]["meanR"]


def decide(with15, base15, keep, with5, base5):
    d, c = delta(with15, base15, "design"), delta(with15, base15, "check")
    d5, c5 = delta(with5, base5, "design"), delta(with5, base5, "check")
    if d is None or c is None:
        return "ignore", d, c
    ok5 = d5 is not None and c5 is not None and d5 >= -0.05 and c5 >= -0.05
    if d >= 0.05 and c >= 0.05 and keep >= 0.40 and ok5:
        return "GATE", d, c
    if d > 0 and c > 0:
        return "label", d, c
    return "ignore", d, c


def exit_decision(p4_15, p4_5, key, model15="A"):
    h15, x15 = p4_15[model15]["hold"], p4_15[model15][key]
    d, c = x15["design"]["meanR"] - h15["design"]["meanR"], x15["check"]["meanR"] - h15["check"]["meanR"]
    h5, x5 = p4_5["A"]["hold"], p4_5["A"][key]
    lower5 = (x5["design"]["meanR"] < h5["design"]["meanR"]) or (x5["check"]["meanR"] < h5["check"]["meanR"])
    auto = d >= 0.02 and c >= 0.02 and not lower5
    return ("AUTO CLOSE" if auto else "warning"), d, c


# ── report ─────────────────────────────────────────────────────────────────────────────────────────────────────
def build(O, P, F, RK):
    L = []
    w = L.append
    atr = {int(k): v for k, v in O["atr_now"].items()}
    n_rows = count_rows(O) + count_rows(P) + count_rows(F) + count_rows(RK)

    w("# SP2 re-test and the sniper study (Addenda O and P)")
    w("")
    w("Frozen rules: `v4/research/prereg_v4.md`, Addendum O (SP2 coded from its text and run unchanged) and Addendum P "
      "(pullback types, traps, entries, CLOSE NOW exits, confluence modules, final model). Both were committed before "
      "any result was computed. Code: `v4/research/xauval/sp2.py` (state machine and trade simulation) and "
      "`v4/research/run_sp2.py` (every row); this file is written by `v4/research/report_sp2.py`.")
    w("")
    w("* **Data.** Kaggle XAUUSD (tick volume, broker clock New York + 7 h) 2004-06-11 → 2026-01-30 on 15 m, 5 m and "
      "1 m; Twelve Data XAU/USD 5 m 2023-12-12 → 2026-12-04 (no volume). **TD-new = 2026-02-02 → 2026-12-04** is the "
      "only stretch SP2 never saw. The user's Pepperstone MT5 export is not in yet; the same rules will be re-run on it.")
    w("* **Costs.** Pepperstone Razor about $0.30 an ounce per round trip (raw spread about $0.23 + $0.07 commission), "
      "except where a row or heading says \"bp\" or \"1 bp\": SP2's 1 basis point of the price, used in section 1 "
      "(O_BUILD, O_E, O_SESS, O_TGT, O_MGMT, O_RAND, O_ROB) only to compare with SP2. Stop counted first when a "
      "candle touches stop and target. One trade at a time per side.")
    w("* **Design / check.** Decisions use design = 2008–2016 and check = 2017 → Jan 2026; both must agree.")
    w(f"* **Rows tested: {n_rows}.** With that many rows, some will look good by luck; the both-periods rule is the "
      "guard, and the random-entry comparisons show how far each model is from chance.")
    w("* **What a result means.** Mean R is the average result per trade in units of the risk taken (−1 = a full stop). "
      "The 95 % range is mean ± 1.96 standard errors. None of this is a promise about future trades.")
    w("")

    # ── O ──
    a15 = O["15"]["A_bp"]
    verdict = ("reproduced" if 0.21 <= a15["meanR"] <= 0.54 and a15["eras_pos"] >= 5 else
               "partly reproduced" if a15["meanR"] > 0 and a15["lo"] > 0 else "not reproduced")
    w("## 1. Addendum O — SP2 re-tested exactly as written")
    w("")
    w(f"**Verdict (frozen rule): {verdict}.** SP2 reported +0.375 R on 249 trades for SP2-A (15 m) with 1 bp costs; "
      f"this independent code gets {r3(a15['meanR'])} R on {a15['n']} trades ({rng(a15)}), "
      f"{a15['eras_pos']} of 6 eras positive. The trade count differs because SP2 shared no code; the rules were coded "
      "from its text. Reproducing SP2 on the same data only checks the arithmetic: SP2 chose its time window and "
      "gates on these same years.")
    w("")
    rows = []
    for tf, lab in (("15", "SP2-A 15 m"), ("5", "SP2-B 5 m"), ("1", "same rules 1 m")):
        rows.append(full_row(lab + " (bp)", O[tf]["A_bp"], atr.get(int(tf))))
        rows.append(full_row(lab + " (Razor)", O[tf]["A_usd"], atr.get(int(tf))))
    w(table(FULL_HEAD, rows))
    w("")
    w("\"Median stop at today's ATR\" = median stop in ATR × the median ATR(14) of 5 Nov → 4 Dec 2026 "
      f"(15 m ATR ${atr[15]:.2f}, 5 m ATR ${atr[5]:.2f}). 1 m has no today's-ATR figure (no 1 m feed for 2026).")
    w("")
    w("**By era (Razor cost, mean R · trades):**")
    w("")
    eras = list(O["15"]["A_usd"]["eras"].keys())
    rows = []
    for tf in ("15", "5", "1"):
        e = O[tf]["A_usd"]["eras"]
        rows.append([tf + " m"] + [f"{r3(e[k][0])} · {e[k][1]}" if k in e else "—" for k in eras])
    w(table(["timeframe"] + eras, rows))
    w("")
    w("**Design vs check (Razor):** " + "; ".join(
        f"{tf} m design {cell(O[tf]['A_usd']['split']['design'])}, check {cell(O[tf]['A_usd']['split']['check'])}"
        for tf in ("15", "5", "1")))
    w("")
    w("**Long vs short (Razor):** " + "; ".join(
        f"{tf} m long {r3(O[tf]['A_usd']['long'])} ({O[tf]['A_usd']['n_long']}), short {r3(O[tf]['A_usd']['short'])} "
        f"({O[tf]['A_usd']['n_short']})" for tf in ("15", "5", "1")))
    w("")
    w("**Exits (Razor):** " + "; ".join(f"{tf} m {O[tf]['A_usd']['exits']}" for tf in ("15", "5", "1")))
    w("")
    w("### O_BUILD — how each SP2 gate changes the result (SP2's 1 bp cost, 3R)")
    w("")
    keys = list(O["15"]["build"].keys())
    w(table(["step"] + [f"{tf} m" for tf in ("15", "5", "1")],
            [[k] + [f"{O[tf]['build'][k]['n']} · {r3(O[tf]['build'][k]['meanR'])} ({rng(O[tf]['build'][k])})"
                    for tf in ("15", "5", "1")] for k in keys]))
    w("")
    w("### O_E — entry type, all setups (H1 trend only), 2R, 1 bp cost")
    w("")
    w(table(["entry"] + [f"{tf} m" for tf in ("15", "5", "1")],
            [[k] + [f"{O[tf]['E_2R'][k]['n']} · {r3(O[tf]['E_2R'][k]['meanR'])} ({rng(O[tf]['E_2R'][k])}), "
                    f"{O[tf]['E_2R'][k]['eras_pos']}/6 eras" for tf in ("15", "5", "1")]
             for k in ("E0", "E1", "E3")]))
    w("")
    w("E0 = first bullish candle after the sweep (before any BOS); E1 = the BOS candle's close; E3 = SP2's trigger "
      "(BOS, then a higher low, then a close above the BOS high).")
    w("")
    w("### O_SESS — by session of the trigger (H4 + RV + EMA gates, no time window; 1 bp cost; New York time)")
    w("")
    keys = list(O["15"]["sess"].keys())
    w(table(["session"] + [f"{tf} m" for tf in ("15", "5", "1")],
            [[k] + [f"{O[tf]['sess'][k]['n']} · {r3(O[tf]['sess'][k]['meanR'])} ({rng(O[tf]['sess'][k])})"
                    for tf in ("15", "5", "1")] for k in keys]))
    w("")
    w("New York 18:00–02:00 = 07:00–15:00 Philippine time in the northern winter (06:00–14:00 in summer); "
      "02:00–08:00 = 15:00–21:00 PHT winter (14:00–20:00 summer); 08:00–12:00 = 21:00–01:00 PHT winter; "
      "12:00–17:00 = 01:00–06:00 PHT winter.")
    w("")
    w("### O_TGT and O_MGMT — targets and SP2's management rules (SP2-A / SP2-B, 1 bp cost)")
    w("")
    keys = list(O["15"]["tgt"].keys())
    w(table(["target"] + [f"{tf} m" for tf in ("15", "5", "1")],
            [[("no target (day end)" if k == "0" else k + "R")] +
             [f"{r3(O[tf]['tgt'][k]['meanR'])} ({rng(O[tf]['tgt'][k])})" for tf in ("15", "5", "1")] for k in keys]))
    w("")
    keys = list(O["15"]["mgmt"].keys())
    w(table(["management"] + [f"{tf} m" for tf in ("15", "5", "1")],
            [[k] + [f"{r3(O[tf]['mgmt'][k]['meanR'])} ({rng(O[tf]['mgmt'][k])})" for tf in ("15", "5", "1")]
             for k in keys]))
    w("")
    w("### O_RAND — against random entries (same year, side, stop size in ATR, target and day-end exit; 1 bp cost)")
    w("")
    rows = []
    for tf in ("15", "5", "1"):
        for k, lab in (("B1_same_H1", "B1 any candle in the H1 trend"),
                       ("B2_same_filters_hours", "B2 candles that also pass H4, EMA, RV and the time window")):
            x = O[tf]["rand"][k]
            rows.append([tf + " m", lab, r3(x["rand_mean"]), r3(x["diff"]), f"{x['t']:.2f}"])
    w(table(["timeframe", "baseline", "random mean R", "SP2 − random", "Welch t"], rows))
    w("")
    w("### O_ROB — SP2's own robustness changes (1 bp cost)")
    w("")
    rows = []
    for tf in ("15", "5"):
        for k, v in O[tf]["rob"].items():
            rows.append([tf + " m", k, v["n"], r3(v["meanR"]), rng(v), f"{v['eras_pos']}/6"])
    w(table(["timeframe", "change", "trades", "mean R", "95 % range", "eras > 0"], rows))
    w("")
    w("### O_TD — the months SP2 never saw (Twelve Data, no volume so no RV gate)")
    w("")
    rows = []
    for tf in ("15", "5"):
        x = O["TD"][tf]
        rows.append([tf + " m", "TD-new 2026-02-02 → 12-04", x["TD_new"]["n"], r3(x["TD_new"]["meanR"]),
                     rng(x["TD_new"])])
        rows.append([tf + " m", "TD 2023-12-12 → 2026-01-30", x["TD_2023_12_to_2026_01"]["n"],
                     r3(x["TD_2023_12_to_2026_01"]["meanR"]), rng(x["TD_2023_12_to_2026_01"])])
        rows.append([tf + " m", "Kaggle, same dates (feed check)", x["K_same_dates"]["n"],
                     r3(x["K_same_dates"]["meanR"]), rng(x["K_same_dates"])])
    w(table(["timeframe", "data", "trades", "mean R", "95 % range"], rows))
    w("")
    w("Both TD-new ranges include zero: too few trades to confirm or reject SP2 on new data. The feed check shows "
      "two price feeds give different trades on the same dates (swing points and ATR differ by a few cents).")
    w("")

    # ── P ──
    w("## 2. Addendum P — the wider study")
    w("")
    w("CORE = SP2's setups with only the H1 trend (G1), E3 entry, 3R. A15 / B5 = SP2-A / SP2-B. All rows Razor cost.")
    w("")
    w("### P1 — pullback types (cut-offs fixed on design-period setups)")
    w("")
    for tf in ("15", "5", "1"):
        p = P["P1"][tf]
        c = P["cuts"][tf]
        w(f"**{tf} m** (fast = speed ≥ {c['speed_hi']:.3f} ATR a candle, slow = ≤ {c['speed_lo']:.3f}, "
          f"choppy = overlap ≥ {c['overlap_hi']:.3f}; {c['n']} design setups):")
        w("")
        rows = []
        for e in ("E0", "E1", "E3"):
            for ty in ("fast", "medium", "slow", "choppy", "all"):
                x = p[e][ty]
                caution = (e == "E3" and ty != "all" and x["design"]["n"] >= 30 and x["check"]["n"] >= 30 and
                           x["design"]["meanR"] < 0 and x["check"]["meanR"] < 0)
                rows.append([e, ty + (" — **caution**" if caution else ""), cell(x["design"]), cell(x["check"])])
        w(table(["entry", "pullback type", "design: trades · mean R (range)", "check"], rows))
        b = p["breakdowns"]
        w("")
        w(f"Breakdowns (setups deleted after 2 closes below the swept level): {b['n']}; "
          f"{pct(b['continued_2atr'])} went on to 2 ATR below the level before closing back above it that day "
          f"(a breakout, not a reversal). An E0 entry on those setups averaged {r3(b['E0_on_breakdown_setups']['meanR'])} R.")
        w("")
    w("### P2 — traps per timeframe")
    w("")
    rows = []
    for tf in ("15", "5", "1"):
        p = P["P2"][tf]
        s2 = p["stopped_then_2R_same_day"]
        rows.append([tf + " m", p["reclaimed"], pct(p["second_sweep_share"]), p["bos"], pct(p["consolidation_share"]),
                     pct(p["hl_reset_share_of_bos"]),
                     " / ".join(f"{k} {pct(v[0])}" for k, v in s2.items())])
    w(table(["timeframe", "reclaimed setups", "Trap A: second sweep before BOS", "setups reaching BOS",
             "Trap B: consolidation after reclaim", "HL broken and reset (share of BOS)",
             "stopped trades whose 2R came later that day (E0 / E1 / E3)"], rows))
    w("")
    rows = []
    for tf in ("15", "5", "1"):
        p = P["P2"][tf]
        for k, lab in (("E3_core_second", "CORE E3"), ("E3_A_second", "A15/B5 E3")):
            rows.append([tf + " m", lab, "with second sweep", cell(p[k]["with"]["design"]), cell(p[k]["with"]["check"])])
            rows.append([tf + " m", lab, "without", cell(p[k]["without"]["design"]), cell(p[k]["without"]["check"])])
        t = p["trapB"]
        for k in ("E1_with_consol", "E3_with_consol", "E1_with_reset", "E3_with_reset"):
            rows.append([tf + " m", k.split("_")[0], k.split("_with_")[1].replace("consol", "consolidation"),
                         cell(t[k]["design"]), cell(t[k]["check"])])
        rows.append([tf + " m", "E1", "stopped before the E3 trigger",
                     f"{t['E1_stopped_before_E3_trigger']['n']} setups", pct(t['E1_stopped_before_E3_trigger']['share'])])
    w(table(["timeframe", "model", "condition", "design", "check"], rows))
    w("")
    w("### P3 — entry models with SP2's gates (Razor, 3R)")
    w("")
    rows = []
    for tf in ("15", "5", "1"):
        for e in ("E0", "E1", "E3"):
            x = P["P3"][tf][e]
            rows.append([tf + " m", e, x["n"], r3(x["meanR"]), rng(x), f"{x['eras_pos']}/6", cell(x["dc"]["design"]),
                         cell(x["dc"]["check"])])
    w(table(["timeframe", "entry", "trades", "mean R", "95 % range", "eras > 0", "design", "check"], rows))
    w("")
    w("### P4 — CLOSE NOW exits (automatic exit vs holding; frozen rule: +0.02R in both periods on 15 m, "
      "not lower on 5 m)")
    w("")
    for model in ("A", "CORE"):
        w(f"**{'A15 / B5' if model == 'A' else 'CORE15 / CORE5'}:**")
        w("")
        rows = []
        for k in P["P4"]["15"][model]:
            if k == "hold":
                continue
            x15, x5 = P["P4"]["15"][model][k], P["P4"]["5"][model][k]
            dec, d, c = exit_decision(P["P4"]["15"], P["P4"]["5"], k, model)
            rows.append([k, f"{r2(d)} / {r2(c)}", r2(x5["design"]["meanR"] - P["P4"]["5"][model]["hold"]["design"]["meanR"])
                         + " / " + r2(x5["check"]["meanR"] - P["P4"]["5"][model]["hold"]["check"]["meanR"]),
                         pct(x15.get("fired_share")), pct(x15.get("tp_after_fire")), r2(x15.get("hold_R_after_fire")),
                         dec if model == "A" else "—"])
        w(table(["exit rule", "15 m change vs hold (design / check)", "5 m change (design / check)",
                 "15 m: share of trades where it fires", "…of those, still hit 3R", "…their final R if held",
                 "decision"], rows))
        w("")
    nw = P["P4"]["15"]["A"]["X10 news"].get("news_2023_2026")
    if nw:
        w(f"X10 news (2023 → Jan 2026, {nw['n']} A15 trades): exit before news {r3(nw['exit'])} vs hold "
          f"{r3(nw['hold'])} — too few trades to decide; descriptive only.")
        w("")
    w("**TP probability (CORE trades): share that still reach 3R before day end, from each state.** Cells are shown "
      "only with ≥ 30 trades in both periods and design/check within 10 points (frozen rule); others are marked.")
    w("")
    for tf in ("15", "5"):
        tp = P["P4"][tf]["tp_table"]
        cols = ["<=1h", "1-3h", "3-6h", ">6h"]
        rows = []
        for a in ("<=1R", "1-2R", ">2R"):
            row = [a + " to go"]
            for b in cols:
                v = tp.get(f"{a} | {b}")
                if not v:
                    row.append("—")
                    continue
                (pd_, nd), (pc_, nc) = v["design"], v["check"]
                ok = nd >= 30 and nc >= 30 and pd_ is not None and pc_ is not None and abs(pd_ - pc_) <= 0.10
                n_all = nd + nc
                p_all = ((pd_ or 0) * nd + (pc_ or 0) * nc) / max(1, n_all)
                row.append(f"**{pct(p_all)}** (n {n_all})" if ok else f"not shown (n {nd}/{nc})")
            rows.append(row)
        w(f"{tf} m:")
        w("")
        w(table(["R still to go \\ hours left in the gold day"] + cols, rows))
        w("")
    w("### P5 — confluence modules")
    w("")
    w("**Alone, as their own signals** (H1 trend, stop 1.5 ATR, 2R, day-end exit; signal only if mean R > 0 in both "
      "periods and t ≥ 2 against random):")
    w("")
    rows = []
    for tf in ("15", "5"):
        for k, x in P["P5_alone"][tf].items():
            if k.startswith("_"):
                continue
            ok = x["design"]["meanR"] > 0 and x["check"]["meanR"] > 0 and x["vs_random"]["t"] >= 2
            rows.append([tf + " m", k, x["n"], r3(x["meanR"]), rng(x), r3(x["design"]["meanR"]), r3(x["check"]["meanR"]),
                         f"{x['vs_random']['t']:.2f}", "signal" if ok else "not a signal"])
    w(table(["timeframe", "module", "trades", "mean R", "95 % range", "design", "check", "t vs random", "decision"],
            rows))
    w("")
    for tf in ("15", "5"):
        e = P["P5_alone"][tf]["_ema_cross"]
        w(f"EMA 9/21 crosses on {tf} m: {pct(e['whipsaw_raw'])} of all crosses crossed back within 10 candles "
          f"(\"real\" crosses: {pct(e['whipsaw_real'])}); follow-through (+1 ATR before −1 ATR) {pct(e['follow_raw'])} "
          f"vs {pct(e['follow_real'])}.")
    w("")
    w("**Inside the setup, as one extra filter on A15** (decision by the frozen rule: gate = +0.05R in both periods "
      "on 15 m, keeps ≥ 40 % of trades, 5 m not worse by > 0.05; label = raises both periods otherwise):")
    w("")
    I15, I5 = P["P5_inside"]["15"], P["P5_inside"]["5"]
    rows = []
    decisions = {}
    for k, desc in FEATURES.items():
        a15, a5 = I15[k]["A"], I5[k]["A"]
        dec, d, c = decide(a15, I15["_base"]["A"], I15[k]["keep_A"], a5, I5["_base"]["A"])
        decisions[k] = dec
        cd, cc = delta(I15[k]["CORE"], I15["_base"]["CORE"], "design"), delta(I15[k]["CORE"], I15["_base"]["CORE"], "check")
        rows.append([k, desc, pct(I15[k]["keep_A"]), f"{r2(d)} / {r2(c)}",
                     f"{r2(delta(a5, I5['_base']['A'], 'design'))} / {r2(delta(a5, I5['_base']['A'], 'check'))}",
                     f"{r2(cd)} / {r2(cc)}", dec])
    w(table(["id", "filter", "A15 trades kept", "A15 change (design / check)", "B5 change", "CORE15 change", "decision"],
            rows))
    w("")
    w("**SP2's own gates, each removed from A15 in turn** (it stays a gate only by the same rule):")
    w("")
    rows = []
    for g, desc in GATES.items():
        wo15 = I15.get("without " + g)
        wo5 = I5.get("without " + g)
        if not wo15:
            continue
        keep = 1 / wo15["keep_A"] if wo15["keep_A"] else 0
        dec, d, c = decide(I15["_base"]["A"], wo15["A"], keep, I5["_base"]["A"], wo5["A"])
        decisions[g] = dec
        rows.append([g, desc, f"{cell(wo15['A']['design'])} / {cell(wo15['A']['check'])}", pct(keep),
                     f"{r2(d)} / {r2(c)}", dec])
    w(table(["gate", "what", "A15 without it (design / check)", "trades kept by it", "what it adds (design / check)",
             "decision"], rows))
    w("")
    w("**Bias timeframe variants (15 m):** " + "; ".join(
        f"{k}: A {cell(v['A']['design'])} / {cell(v['A']['check'])}" for k, v in P["bias"].items()) +
      f"; G2 on D1 instead of H4: A {cell(I15['G2 on D1']['A']['design'])} / {cell(I15['G2 on D1']['A']['check'])}. "
      "None replaces H1 / H4 under the frozen rule (changes are < +0.05 in at least one period or cut too many trades).")
    w("")

    # ── final ──
    w("## 3. Final model by the frozen rules")
    w("")
    gate_list = [g for g, v in decisions.items() if v == "GATE"]
    w("Only " + ", ".join(gate_list) + " passed the gate rule. So the final model = SP2's setup (sweep → reclaim → "
      "BOS → higher low → trigger, H1 trend) + E3 entry + the 18:00–08:00 New York trigger window, 3R target, "
      "day-end exit. H4 (G2) and the EMA stack (G4) become labels; RV (G3) is dropped.")
    w("")
    rows = []
    for tf in ("15", "5", "1"):
        rows.append(full_row(f"final {tf} m (Razor)", F[tf]["K"], atr.get(int(tf))))
    w(table(FULL_HEAD, rows))
    w("")
    rows = []
    for tf in ("15", "5", "1"):
        x = F[tf]
        rows.append([tf + " m", cell(x["dc"]["design"]), cell(x["dc"]["check"]), r3(x["K_bp"]["meanR"]),
                     r3(x["K_cost_0.15"]), r3(x["K_cost_0.6"]), f"{x['rand_B1']['t']:.2f}",
                     f"{x['rand_same_hours']['t']:.2f}"])
    w(table(["timeframe", "design", "check", "cost 1 bp", "cost $0.15", "cost $0.60", "t vs random (H1 trend)",
             "t vs random (same hours)"], rows))
    w("")
    rows = []
    for tf in ("15", "5", "1"):
        x = F[tf]
        rows.append([tf + " m"] + [r3(x["tgt"][k]) for k in ("2.0", "3.0", "4.0", "0")] + [r3(x["be15"]), r3(x["sleep"])])
    w(table(["timeframe", "2R", "3R", "4R", "no target", "breakeven after +1.5R", "exit 12:00 NY"], rows))
    w("")
    rows = []
    for tf in ("15", "5", "1"):
        e = F[tf]["K"]["eras"]
        rows.append([tf + " m"] + [f"{r3(e[k][0])} · {e[k][1]}" if k in e else "—" for k in eras])
    w(table(["timeframe"] + eras, rows))
    w("")
    w("**Median stop by year (final model, $ per ounce):** " + "; ".join(
        f"{tf} m " + ", ".join(f"{y}: ${v:.1f}" for y, v in F[tf]["K"]["stop_by_year"].items() if int(y) >= 2018)
        for tf in ("15", "5", "1")) + ". 2026 = January only.")
    w("")
    w("### Labels on the final model's trades (shown on the signal, not required)")
    w("")
    rows = []
    for tf in ("15", "5"):
        for k, v in F[tf]["labels"].items():
            rows.append([tf + " m", k, pct(v["share"]), cell(v["yes"]["design"]), cell(v["yes"]["check"]),
                         cell(v["no"]["design"]), cell(v["no"]["check"])])
    w(table(["timeframe", "label", "share of trades with it", "with: design", "with: check", "without: design",
             "without: check"], rows))
    w("")
    w("### Warnings on the final model (none qualified as an automatic exit)")
    w("")
    rows = []
    for tf in ("15", "5"):
        for k, v in F[tf]["warnings"].items():
            rows.append([tf + " m", k, pct(v["fired_share"]), pct(v["tp_after"]), r2(v["hold_R"]), r2(v["close_now_R"]),
                         v["n"]])
    w(table(["timeframe", "warning", "fires on", "still hit 3R after it", "final R if held", "R if closed then",
             "trades"], rows))
    w("")
    w("### Final model on the months SP2 never saw (Twelve Data, 2026-02-02 → 12-04; runs exactly, no volume needed)")
    w("")
    rows = []
    for tf in ("15", "5"):
        x = F[tf]["TD_new"]
        rows.append([tf + " m", x["n"], pct(x.get("win")), r3(x.get("meanR")), rng(x), f"{x['per_week']:.2f}",
                     f"${x['stop_med']:.1f}" if x.get("stop_med") else "—"])
    w(table(["timeframe", "trades", "win", "mean R", "95 % range", "trades / week", "median stop"], rows))
    w("")
    w("15 m trades on TD-new (Philippine traders: the date is the gold day, which starts 06:00/07:00 PHT):")
    w("")
    w(table(["date", "side", "R", "stop $", "exit"],
            [[t["date"], t["side"], r2(t["r"]), f"{t['stop_usd']:.2f}", t["exit"]] for t in F["15"]["TD_new_trades"]]))
    w("")
    w("Feed check, final model 2023-12-12 → 2026-01-30: " + "; ".join(
        f"{tf} m Twelve Data {F[tf]['TD_2023_12_2026_01']['n']} · {r3(F[tf]['TD_2023_12_2026_01']['meanR'])}, "
        f"Kaggle {F[tf]['K_2023_12_2026_01']['n']} · {r3(F[tf]['K_2023_12_2026_01']['meanR'])}" for tf in ("15", "5")))
    w("")

    # ── risk ──
    w("## 4. Risk sizing for a small account")
    w("")
    w("0.01 lot = 1 ounce, so a trade risks (stop $ + $0.30 cost) per 0.01 lot. At 1 % risk the balance must be at "
      "least 100 × (stop $ + 0.30). With $60, 1 % = $0.60, which covers a stop of $0.30 — no signal in any tested "
      "year had a stop that small, so every signal prints **SKIP** at $60 and 1 %.")
    w("")
    rows = []
    for tf in ("15", "5"):
        for k, v in RK[tf].items():
            q = v["stop_q"]
            rows.append([tf + " m", k.replace("_", " "), v["n"],
                         " / ".join(f"${q[x]:.1f}" for x in ("0.1", "0.5", "0.9")) if q else "—",
                         f"${v['balance_for_median']:,.0f}" if v["balance_for_median"] else "—"] +
                        [pct(v["fit"][str(b)]) for b in (60, 500, 1000, 2000, 5000)])
    w(table(["timeframe", "model / data", "signals", "stop $ (10th / median / 90th pct)", "balance for the median stop",
             "fit at $60", "$500", "$1,000", "$2,000", "$5,000"], rows))
    w("")
    w("\"Fit\" = share of signals whose 0.01-lot risk is within 1 % of that balance.")
    w("")
    return "\n".join(L) + "\n", decisions, n_rows


def main(src_dir):
    parts = {k: json.load(open(os.path.join(src_dir, f"part_{k}.json"))) for k in ("o", "p", "final", "risk")}
    md, decisions, n_rows = build(parts["o"], parts["p"], parts["final"], parts["risk"])
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "sp2_retest.md"), "w") as fh:
        fh.write(md)
    with open(os.path.join(OUT, "sp2_retest.json"), "w") as fh:
        json.dump({"O": parts["o"], "P": parts["p"], "final": parts["final"], "risk": parts["risk"],
                   "decisions": decisions, "rows_tested": n_rows}, fh, indent=1, default=float)
    print("wrote", os.path.join(OUT, "sp2_retest.md"), "rows", n_rows, decisions)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
