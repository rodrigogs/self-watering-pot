"""The pot: wicking foot, funnel, skirt with lugs, tapered wall and rim band, in its print frame."""
import math

import cadquery as cq

import params as P
from geo import arc_solid, prism_uv, prism_uz, radial_box, revolve_profile


def _wall_meets(c: float, m: float, b: float) -> tuple[float, float]:
    """Where the wall r = c + K z meets the line z = m r + b."""
    k = P.taper_k()
    r = (c + k * b) / (1 - k * m)
    return r, m * r + b


def pot_profile() -> list[tuple[float, float]]:
    k, t, ch = P.taper_k(), math.tan(math.radians(P.FUNNEL_DEG)), P.EDGE_CHAMFER
    c_out = P.R_SKIRT - k * P.Z_SHOULDER
    c_in = c_out - P.WALL
    dz = P.WALL / math.cos(math.radians(P.FUNNEL_DEG))
    under_b = P.Z_FUNNEL0 - P.R_FOOT * t
    a3 = _wall_meets(c_in, t, under_b)
    a17 = _wall_meets(c_in, t, under_b + dz)
    z_lip = P.Z_SHOULDER + (P.FLANGE_R - P.R_SKIRT) + P.FLANGE_LIP
    a10 = _wall_meets(c_out, -1.0, z_lip + P.FLANGE_R)
    a11 = _wall_meets(c_out, 1.0, P.POT_H - P.BAND_H - P.r_band())
    r_foot_in = P.R_FOOT - P.WALL
    top = P.POT_H
    return [
        (0.0, 0.0), (P.R_FOOT - ch, 0.0), (P.R_FOOT, ch), (P.R_FOOT, P.Z_FUNNEL0), a3,
        (P.R_SKIRT - P.WALL, P.Z_SHOULDER), (P.R_SKIRT - P.WALL, 0.0),
        (P.R_SKIRT - ch, 0.0), (P.R_SKIRT, ch), (P.R_SKIRT, P.Z_SHOULDER),
        (P.FLANGE_R, P.Z_SHOULDER + P.FLANGE_R - P.R_SKIRT), (P.FLANGE_R, z_lip), a10, a11,
        (P.r_band(), top - P.BAND_H), (P.r_band(), top - ch), (P.r_band() - ch, top),
        (P.r_in(top) + ch, top), (P.r_in(top - ch), top - ch), a17,
        (r_foot_in, t * r_foot_in + under_b + dz), (r_foot_in, P.FOOT_FLOOR), (0.0, P.FOOT_FLOOR),
    ]


def lug_profile() -> list[tuple[float, float]]:
    r_root, r_tip = P.R_SKIRT - P.LUG_EMBED, P.r_lug()

    def upper(r):
        return P.H_TAB - (r - P.r_tab()) - P.CLEAR_AXIAL

    lower_tip = upper(r_tip) - P.LUG_TIP
    return [(r_root, lower_tip - (r_tip - r_root)), (r_tip, lower_tip), (r_tip, upper(r_tip)), (r_root, upper(r_root))]


def flutes() -> cq.Workplane | None:
    """Rods along the tapered outer wall, evenly spaced, standing FLUTE_PROUD proud of it."""
    if P.FLUTES <= 0:
        return None
    z0, z1 = P.FLUTE_Z0, P.FLUTE_Z1
    inset = P.FLUTE_PROUD - P.FLUTE_R
    p0 = cq.Vector(P.r_out(z0) + inset, 0, z0)
    axis = cq.Vector(P.r_out(z1) + inset, 0, z1) - p0
    rod = cq.Solid.makeCylinder(P.FLUTE_R, axis.Length, p0, axis.normalized())
    rods = [rod.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), P.FLUTE_START + i * 360.0 / P.FLUTES)
            for i in range(P.FLUTES)]
    return cq.Workplane("XY").add(cq.Compound.makeCompound(rods))


WINDOW = [(-5.0, 0.0), (5.0, 0.0), (5.0, 13.0), (0.0, 18.0), (-5.0, 13.0)]


def make_pot() -> cq.Workplane:
    from accessories import socket_outline

    body = revolve_profile(pot_profile())
    rods = flutes()
    if rods is not None:
        body = body.union(rods)
    for a in P.FOOT_SLOT_ANGLES:
        body = body.cut(radial_box(11.0, 15.0, 1.6, -0.5, 14.0, a))
    for a in P.WINDOW_ANGLES:
        body = body.cut(prism_uz([(u, z - 0.5 if z == 0 else z) for u, z in WINDOW], 27.0, 32.0, a))
    for a in P.VENT_ANGLES:
        body = body.cut(radial_box(22.0, 26.0, 1.5, 20.0, 45.0, a))
    for s in P.LUG_STARTS:
        body = body.union(arc_solid(lug_profile(), s, P.LUG_ARC))
    for a in P.SOCKET_ANGLES:
        body = body.cut(prism_uv(socket_outline(), P.POT_H - P.SOCKET_LEN, P.POT_H + 1.0, a))
    return body
