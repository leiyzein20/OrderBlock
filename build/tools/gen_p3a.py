import sys
zs = ["h","l","c","a","a2","x","rlo","rhi","rfl","rt","phl","pht","pll","plt"] + [f"e{i}" for i in range(24)]
zc = ["zH","zL","zC","zAtr","zAtr2","zX","zRLo","zRHi","zRFl","zRT","zPHl","zPHt","zPLl","zPLt"] + [f"b{i}" for i in range(24)]
sl = [f"s{i}" for i in range(16)]
H = lambda ns: ", ".join(n + "[1]" for n in ns)
o = ["""
// =====================================================================================
// SECTION 6 · HIGHER-TIMEFRAME WRAPPERS AND REQUESTS
// Each wrapper runs its engine on the requested timeframe and returns every value with [1].
// Called with lookahead_on, this is TradingView's documented way to read only CLOSED candles
// (no repainting). The same wrapper is used even when the chart timeframe equals the request.
// Tuple budget: zone 38 + 1H 5 + 4H 5 + daily 22 + weekly 4 = 74 of 127 elements; 5 of 40 requests.
// =====================================================================================
f_zoneHTF(int n, float disc, float spr, float obf, float mj, int mp) =>""",
"    [" + ", ".join(zs) + "] = f_zoneEngine(n, disc, spr, obf, mj, mp)",
"    [" + H(zs) + "]",
"""
// bias + range only (1H and 4H)
f_bias(int n, float disc, float spr) =>
    float atr = ta.atr(14)
    array<float> fx = array.new<float>(23, 0.0)
    [x, rLo, rHi, rFl, rT, u1, u2, u3, u4, u5, u6, u7] = f_core(fx, n, disc, spr, atr)
    [x[1], rLo[1], rHi[1], rFl[1], rT[1]]

// daily bias + range + support/resistance areas
f_daily(int n, float disc, float spr) =>""",
"    [x, rLo, rHi, rFl, atr, " + ", ".join(sl) + "] = f_srEngine(5, 250, 40.0, n, disc, spr)",
"    float bars = bar_index",
"    [" + H(["x", "atr", "rLo", "rHi", "rFl", "bars"] + sl) + "]",
"""
// prior week high / low (light request)
f_weekly() =>
    float atr = ta.atr(14)
    float bars = bar_index
    [high[1], low[1], atr[1], bars[1]]
""",
"[" + ", ".join(zc) + "] = request.security(syminfo.tickerid, zoneTF, f_zoneHTF(iIntLen, iDisc, iSpread, iObFvg, iMajLeg, iBusSlots), lookahead = barmerge.lookahead_on)",
"[hX, hRLo, hRHi, hRFl, hRT] = request.security(syminfo.tickerid, q2TF, f_bias(iIntLen, iDisc, iSpread), lookahead = barmerge.lookahead_on)",
"[fX, fRLo, fRHi, fRFl, fRT] = request.security(syminfo.tickerid, q3TF, f_bias(iIntLen, iDisc, iSpread), lookahead = barmerge.lookahead_on)",
"[dX, dAtr, dRLo, dRHi, dRFl, dBars, " + ", ".join(f"d{i}" for i in range(16)) + "] = request.security(syminfo.tickerid, q4TF, f_daily(iIntLen, iDisc, iSpread), lookahead = barmerge.lookahead_on)",
"[wPH, wPL, wAtr, wBars] = request.security(syminfo.tickerid, q5TF, f_weekly(), lookahead = barmerge.lookahead_on)",
"",
"// the 24 bus floats of the zone candle that just closed (read only on the first chart bar after it)",
"f_bus() =>",
"    array.from(" + ", ".join(f"b{i}" for i in range(24)) + ")",
]
open(sys.argv[1], "w").write("\n".join(o) + "\n")
print("tuple total", len(zc) + 5 + 5 + 22 + 4)
