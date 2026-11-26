"""The pot placed in the saucer, and the volumes of water and soil it holds."""
import cadquery as cq

import params as P
from pot import pot_profile
from geo import revolve_profile
from saucer import saucer_void


def place_pot(pot: cq.Workplane, deg: float | None = None, lift: float = 0.0) -> cq.Workplane:
    """The pot turned by `deg` (None means the locked position) and seated on the saucer floor plus `lift`."""
    deg = P.LOCK_DEG if deg is None else deg
    turned = pot.rotate((0, 0, 0), (0, 0, 1), deg) if deg else pot
    return turned.translate((0, 0, P.T_FLOOR + lift))


def free_water_ml(pot: cq.Workplane, saucer: cq.Workplane, h: float | None = None) -> float:
    h = P.Z_WATER if h is None else h
    soil_core = cq.Workplane("XY").circle(P.R_FOOT - P.WALL).extrude(h).translate((0, 0, P.T_FLOOR))
    water = saucer_void(h).cut(saucer).cut(place_pot(pot)).cut(soil_core)
    return sum(s.Volume() for s in water.solids().vals()) / 1000


def soil_ml() -> float:
    pts = pot_profile()
    top = P.POT_H - P.SOIL_MARGIN
    a17, a18, foot_floor = pts[19], pts[20], pts[21]
    cavity = [(0.0, P.FOOT_FLOOR), foot_floor, a18, a17, (P.r_in(top), top), (0.0, top)]
    return revolve_profile(cavity).val().Volume() / 1000
