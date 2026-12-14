"""Price statistics and the app's price tone thresholds (Tanqueo StationQuery.TierThresholds)."""

CHEAP, MID, EXPENSIVE = "cheap", "mid", "expensive"
MARGIN = 0.05


def average(prices):
    return sum(prices) / len(prices) if prices else None


class Thresholds:
    """p25 / median / p75 over a zone's prices; needs >= 4 prices, otherwise everything is MID."""

    def __init__(self, prices):
        self.enough = len(prices) >= 4
        if not self.enough:
            self.p25 = self.median = self.p75 = 0.0
            return
        s = sorted(prices)
        n = len(s)
        self.p25 = s[int((n - 1) * 0.25)]
        self.p75 = s[int((n - 1) * 0.75)]
        self.median = s[n // 2] if n % 2 == 1 else (s[n // 2 - 1] + s[n // 2]) / 2

    def tier(self, price):
        if not self.enough:
            return MID
        if price <= self.p25 and price <= self.median - MARGIN:
            return CHEAP
        if price >= self.p75 and price >= self.median + MARGIN:
            return EXPENSIVE
        return MID


def min_avg(prices):
    """(min, avg) or (None, None)."""
    if not prices:
        return None, None
    return min(prices), sum(prices) / len(prices)
