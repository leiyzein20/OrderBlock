"""Bars, clocks and indicators for the XAU/USD backtests.

All prices are BID prices (Twelve Data XAU/USD and TradingView spot gold both print the bid side or a mid very
close to it). Times are UTC in the file; every rule is evaluated in New York time (America/New_York), the clock
the strategy is written in. The gold day runs 17:00 New York to 17:00 New York (unified v4 TIME-02)."""
from __future__ import annotations

import numpy as np
import pandas as pd

NY = "America/New_York"


def load_bars(path: str) -> pd.DataFrame:
    """CSV with time_utc, open, high, low, close -> DataFrame indexed by UTC time, with New York clock columns."""
    df = pd.read_csv(path)
    df["time_utc"] = pd.to_datetime(df["time_utc"], utc=True)
    df = df.set_index("time_utc").sort_index()
    df = df[~df.index.duplicated(keep="last")]
    return add_clock(df)


def add_clock(df: pd.DataFrame) -> pd.DataFrame:
    ny = df.index.tz_convert(NY)
    df = df.copy()
    df["ny_min"] = ny.hour * 60 + ny.minute            # minute of the New York day
    df["ny_dow"] = ny.dayofweek                          # Monday 0 … Sunday 6
    # gold day = New York date of (time + 7 h): 17:00 NY rolls to the next day; Sunday evening belongs to Monday
    gd = (ny + pd.Timedelta(hours=7)).normalize()
    df["gday"] = gd.tz_localize(None)
    df["year"] = df["gday"].dt.year
    return df


def in_window(ny_min: np.ndarray, start: int, end: int) -> np.ndarray:
    """True where the New York minute is inside [start, end) (wraps midnight when start > end)."""
    if start < end:
        return (ny_min >= start) & (ny_min < end)
    return (ny_min >= start) | (ny_min < end)


def atr(df: pd.DataFrame, n: int = 14) -> np.ndarray:
    """Wilder ATR on the bars of df."""
    h, l, c = df["high"].to_numpy(), df["low"].to_numpy(), df["close"].to_numpy()
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    out = np.empty_like(tr)
    out[:n] = np.nan
    if len(tr) >= n:
        out[n - 1] = tr[:n].mean()
        for i in range(n, len(tr)):
            out[i] = (out[i - 1] * (n - 1) + tr[i]) / n
    return out


def ema(x: np.ndarray, n: int) -> np.ndarray:
    a = 2.0 / (n + 1)
    out = np.empty_like(x, dtype=float)
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out


def resample(df: pd.DataFrame, rule: str) -> pd.DataFrame:
    """Higher-timeframe candles from M5 bars, labelled by their OPEN time (left), anchored to New York time so H4
    candles start at 18:00, 22:00, 02:00 … New York like a 17:00-roll broker."""
    ny = df[["open", "high", "low", "close"]].copy()
    ny.index = ny.index.tz_convert(NY)
    off = "18h" if rule in ("4h", "240min") else None
    r = ny.resample(rule, label="left", closed="left", offset=off).agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    r.index = r.index.tz_convert("UTC")
    return r


def htf_on_m5(df: pd.DataFrame, htf: pd.DataFrame, values: np.ndarray, rule_minutes: int) -> np.ndarray:
    """Map a higher-timeframe series onto M5 bars WITHOUT look-ahead: an M5 bar sees the value of the last HTF candle
    that had CLOSED by the M5 bar's close (HTF open + its length <= M5 open + 5 min)."""
    htf_close = htf.index + pd.Timedelta(minutes=rule_minutes)
    m5_close = df.index + pd.Timedelta(minutes=5)
    pos = np.searchsorted(htf_close.values, m5_close.values, side="right") - 1
    out = np.full(len(df), np.nan)
    ok = pos >= 0
    out[ok] = values[pos[ok]]
    return out
