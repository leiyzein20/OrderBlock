# Building the two scripts

`XAU_SMC_v2_Map.pine` and `XAU_SMC_v2_Trade.pine` are generated from the shared source in `parts/`.
Lines between `//@@MAP` and `//@@END` go only into the Map script; `//@@TRADE` … `//@@END` only into Trade.
Everything else (inputs, engines, liquidity, support/resistance) is identical in both.

```
python3 build/tools/gen_p3a.py build/parts/p3a.pine          # wrappers + request.security calls
P="build/parts/p1.pine build/parts/p2a.pine build/parts/p2b.pine build/parts/p3a.pine build/parts/p3b.pine build/parts/p3c.pine build/parts/p3d.pine build/parts/p4.pine"
python3 build/tools/assemble.py MAP   XAU_SMC_v2_Map.pine   $P
python3 build/tools/assemble.py TRADE XAU_SMC_v2_Trade.pine $P
```

Checks used before every delivery (no offline Pine compiler exists):
- `scopecheck.py FILE`: every identifier is declared in a visible block
- `argcheck.py FILE`: every user-function call has the right number of arguments
- `inline_est.py FILE`: compiled-size estimate (TradingView's count was about 1.7 x this estimate; limit 100,256)
- `check.py FILE`: syntax parse with pynescript (`pip install pynescript`)
