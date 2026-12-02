# Changelog

## v4.0-r1 — first v4 build (Essential bundle)

* Signals: display modes (Validated only / Forward test (demo) / Research / log-all); PUB-01 publication with family
  status constants (all RESEARCH), grade cutoff A, 3% cap, breakers and one live slot; the v4 lifecycle with
  `retire()` deleting every drawing of a signal on the candle it ends; one alert per event with BUILD and CFG;
  corrected spread maths (§11.1); taps outside a killzone dropped; failed sweeps fail LIQ; C11 BIAS_FLIP; fills
  counted including same-bar stops; weekly loss limit; optional account breaker; §14.8 status dashboard; Live row;
  PLAN / LAST panel fallbacks of v3 r12 removed (they showed entry and targets for unpublished setups).
* Map: retitled, BUILD / CORE / CFG in the header, legend rewritten (context only).
* Sessions: retitled v4.
* New Volume & Zones: prior gold-day profile (POC, VAH / VAL, HVN / LVN, naked POCs) and H1 supply / demand zones.
* Build: `assemble.py` writes CORE_HASH and has `--check`; checker fixes (`var` locals, `volume`, `set_extend`).
* See AUDIT.md for every audit item and its status.
