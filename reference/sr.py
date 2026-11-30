"""Prompt Section 10.3: merge S/R zones across W, D and 4H, colour by position, flip on a zone-TF close."""

SUPPORT, RESIST, NONE = 1, -1, 0
RANK = {"W": 3, "D": 2, "4H": 1}


def merge(cands, atr_d, atr_by_tf, gap_atr=0.05, max_w_atr=0.60):
    """cands: dicts(top, bot, tf, score, grade_ok, broken). Returns merged display zones."""
    out = []
    for c in sorted([x for x in cands if x.get("grade_ok", True) and not x.get("broken", False)],
                    key=lambda x: x["bot"]):
        c = dict(c, tags=[c["tf"]], rank=RANK[c["tf"]])
        last = out[-1] if out else None
        if last is not None and c["bot"] <= last["top"] + gap_atr * atr_d:
            u_top, u_bot = max(last["top"], c["top"]), min(last["bot"], c["bot"])
            hi_tf = c["tf"] if c["rank"] > last["rank"] else last["tf"]
            if u_top - u_bot <= max_w_atr * atr_by_tf[hi_tf]:
                tags = sorted(set(last["tags"] + c["tags"]), key=lambda t: -RANK[t])
                out[-1] = dict(last, top=u_top, bot=u_bot, tags=tags, score=min(8, max(last["score"], c["score"]) + 1),
                               rank=max(last["rank"], c["rank"]), tf=tags[0])
            elif c["rank"] > last["rank"]:
                out[-1] = c
        else:
            out.append(c)
    return out


def tag(z, role):
    return "+".join(z["tags"]) + (" S " if role == SUPPORT else " R ") + f"{z['score']}/8"


class RoleState:
    """Role / flip / retest state of one displayed zone, driven by the zone-TF close (closeRef)."""

    def __init__(self, top, bot):
        self.top, self.bot = top, bot
        self.role = NONE
        self.flipped = False
        self.retested = False
        self.inside = False

    def update(self, close_ref, zone_high=None, zone_low=None):
        if close_ref > self.top:
            new = SUPPORT
        elif close_ref < self.bot:
            new = RESIST
        else:
            self.inside = True
            return
        self.inside = False
        if new != self.role and self.role != NONE:
            self.flipped = True
            self.retested = False
        elif self.flipped and not self.retested:
            # rejection touch from the new side: wick into the zone, close back on the new side
            if new == SUPPORT and zone_low is not None and zone_low <= self.top:
                self.retested = True
            if new == RESIST and zone_high is not None and zone_high >= self.bot:
                self.retested = True
        self.role = new


def display_band(top, bot, role, atr_d, ltf_chart=True, band_atr=0.25):
    """Filled near-edge band on <= 15m charts when the zone is taller than band_atr x ATR(D)."""
    if not ltf_chart or top - bot <= band_atr * atr_d:
        return top, bot
    if role == SUPPORT:
        return top, top - band_atr * atr_d
    return bot + band_atr * atr_d, bot
