"""Pure matching rules: no database access, so they are easy to test."""
from decimal import Decimal
from math import asin, cos, radians, sin, sqrt

AXIS_TOLERANCE = 10


def axis_gap(a, b):
    gap = abs(a - b) % 180
    return min(gap, 180 - gap)  # 175 and 5 degrees are only 10 apart


def match(mine, theirs, multifocal, tolerance=Decimal('0.25')):
    """mine/theirs: {'R': eye, 'L': eye}. Returns (score, label), or None if unsafe."""
    score, same_axis = Decimal('0'), True
    for side in ('R', 'L'):
        a, b = mine.get(side), theirs.get(side)
        if not a or not b:
            return None
        sph, cyl = abs(a.sph - b.sph), abs(a.cyl - b.cyl)
        if sph > tolerance or cyl > tolerance:
            return None
        if a.cyl and b.cyl:
            gap = axis_gap(a.axis, b.axis)
            if gap > AXIS_TOLERANCE:
                return None
            same_axis = same_axis and gap == 0
        if multifocal and (a.add is None or a.add != b.add):
            return None
        score += sph + cyl
    if score == 0 and same_axis:
        return score, 'Exact'
    return score, 'Close' if score <= Decimal('0.5') else 'Acceptable'


def haversine_km(lat1, lng1, lat2, lng2):
    lat1, lng1, lat2, lng2 = (radians(float(v)) for v in (lat1, lng1, lat2, lng2))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))
