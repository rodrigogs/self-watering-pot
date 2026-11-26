"""The faceted, twisted outer form shared by the pot and the saucer."""
import math

import cadquery as cq

import params as P


def total_height() -> float:
    return P.POT_H + P.T_FLOOR


def apothem(z_asm: float) -> float:
    return P.FACET_A0 + (P.FACET_A1 - P.FACET_A0) * z_asm / total_height()


def twisted_prism(z0: float, z1: float, offset: float = 0.0, z_shift: float = 0.0, step: float = 3.0) -> cq.Workplane:
    """Twisted polygon solid between assembly heights z0 and z1, drawn z_shift lower (pot frame: -T_FLOOR)."""
    n = max(2, math.ceil((z1 - z0) / step) + 1)
    wires = []
    for i in range(n):
        z = z0 + (z1 - z0) * i / (n - 1)
        r = (apothem(z) + offset) / math.cos(math.pi / P.FACETS)
        turn = P.FACET_PHASE + P.FACET_TWIST * min(max(z, 0.0), P.FACET_Z_STRAIGHT) / P.FACET_Z_STRAIGHT
        pts = []
        for k in range(P.FACETS):
            a = math.radians(turn + (k + 0.5) * 360.0 / P.FACETS)
            pts.append(cq.Vector(r * math.cos(a), r * math.sin(a), z + z_shift))
        wires.append(cq.Wire.makePolygon(pts + [pts[0]]))
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, True))


def corner_radius(z_asm: float) -> float:
    return apothem(z_asm) / math.cos(math.pi / P.FACETS)


def corner_angle(z_asm: float, k: int = 0) -> float:
    turn = P.FACET_PHASE + P.FACET_TWIST * min(max(z_asm, 0.0), P.FACET_Z_STRAIGHT) / P.FACET_Z_STRAIGHT
    return turn + (k + 0.5) * 360.0 / P.FACETS
