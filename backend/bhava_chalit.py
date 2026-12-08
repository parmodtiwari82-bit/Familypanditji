"""Sripati (Bhava Chalit) house geometry.

The Lagna is the midpoint of bhava 1 and the ecliptic Midheaven is the
midpoint of bhava 10. Each quadrant between these four angular midpoints
is trisected to obtain the remaining bhava madhyas. Bhava sandhis are
midpoints between adjacent madhyas. All longitudes are sidereal degrees.
"""
from __future__ import annotations

from math import isfinite


def _norm(angle: float) -> float:
    return angle % 360.0


def _forward_distance(start: float, end: float) -> float:
    return (end - start) % 360.0


def calculate_sripati_bhavas(
    ascendant_sidereal: float, midheaven_sidereal: float
) -> list[dict[str, float | int]]:
    """Return 12 Sripati bhavas with start sandhi, madhya and end sandhi.

    Angles are normalized to [0, 360). House intervals are half-open:
    [start_sandhi, end_sandhi), so an exact sandhi belongs to the next bhava.
    """
    for label, value in (
        ("ascendant_sidereal", ascendant_sidereal),
        ("midheaven_sidereal", midheaven_sidereal),
    ):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
            raise ValueError(f"{label} must be a finite number")

    asc = _norm(float(ascendant_sidereal))
    mc = _norm(float(midheaven_sidereal))
    ic = _norm(mc + 180.0)
    descendant = _norm(asc + 180.0)

    # Unwrap the four quadrants in zodiacal order, preserving forward arcs.
    anchors = [asc, ic, descendant, mc, asc + 360.0]
    unwrapped = [anchors[0]]
    for endpoint in anchors[1:]:
        candidate = endpoint
        while candidate <= unwrapped[-1]:
            candidate += 360.0
        unwrapped.append(candidate)

    spans = [unwrapped[i + 1] - unwrapped[i] for i in range(4)]
    if any(span <= 0.0 or span >= 180.0 for span in spans):
        raise ValueError(
            "Sripati quadrant geometry is undefined for these angular inputs"
        )

    madhyas: list[float] = []
    for quadrant in range(4):
        start = unwrapped[quadrant]
        step = spans[quadrant] / 3.0
        madhyas.extend((start, start + step, start + 2.0 * step))

    # The fourth anchor (MC) is house 10's madhya, already the first
    # midpoint of quadrant 4. Replace the generated fourth-quadrant start
    # with the correctly unwrapped MC and keep all 12 centers in order.
    madhyas = madhyas[:9] + [unwrapped[3], unwrapped[3] + spans[3] / 3.0,
                             unwrapped[3] + 2.0 * spans[3] / 3.0]

    # Compute each sandhi once, then reuse that exact float as the end
    # of one bhava and the start of the next. This avoids tiny rounding gaps.
    boundaries: list[float] = []
    for index, center in enumerate(madhyas):
        previous_center = madhyas[index - 1] if index else madhyas[-1] - 360.0
        boundaries.append(_norm((previous_center + center) / 2.0))

    result: list[dict[str, float | int]] = []
    for index, center in enumerate(madhyas):
        result.append({
            "number": index + 1,
            "start_sandhi": boundaries[index],
            "madhya": _norm(center),
            "end_sandhi": boundaries[(index + 1) % 12],
        })
    return result


def sripati_house_number(
    planet_sidereal_longitude: float, bhavas: list[dict[str, float | int]]
) -> int:
    """Assign a planet to exactly one Sripati bhava using half-open arcs."""
    if (isinstance(planet_sidereal_longitude, bool)
            or not isinstance(planet_sidereal_longitude, (int, float))
            or not isfinite(planet_sidereal_longitude)):
        raise ValueError("planet_sidereal_longitude must be a finite number")
    if not isinstance(bhavas, list) or len(bhavas) != 12:
        raise ValueError("bhavas must contain exactly 12 calculated houses")

    longitude = _norm(float(planet_sidereal_longitude))
    starts = [float(item["start_sandhi"]) for item in bhavas]
    for index, start in enumerate(starts):
        end = starts[(index + 1) % 12]
        if (longitude - start) % 360.0 < (end - start) % 360.0:
            return index + 1
    raise ValueError("bhava boundaries do not form a valid 360-degree partition")
