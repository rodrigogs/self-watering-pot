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
    r_fl = P.FLANGE_R + 1.0      # flange stock: make_pot trims it to FLANGE_R, so no faces coincide
    z_lip = P.Z_SHOULDER + (r_fl - P.R_SKIRT) + P.FLANGE_LIP
    a10 = _wall_meets(c_out, -1.0, z_lip + r_fl)
    r_stock = P.r_band() / math.cos(math.pi / P.FACETS) + 0.3     # round stock for the rim band, trimmed to the facets later
    a11 = _wall_meets(c_out, 1.0, P.POT_H - P.BAND_H - r_stock)
    r_foot_in = P.R_FOOT - P.WALL
    top = P.POT_H
    return [
        (0.0, 0.0), (P.R_FOOT - ch, 0.0), (P.R_FOOT, ch), (P.R_FOOT, P.Z_FUNNEL0), a3,
        (P.R_SKIRT - P.WALL, P.Z_SHOULDER), (P.R_SKIRT - P.WALL, 0.0),
        (P.R_SKIRT - ch, 0.0), (P.R_SKIRT, ch), (P.R_SKIRT, P.Z_SHOULDER),
        (r_fl, P.Z_SHOULDER + r_fl - P.R_SKIRT), (r_fl, z_lip), a10, a11,
        (r_stock, top - P.BAND_H), (r_stock, top),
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


def fill_path(z: float) -> tuple[float, float]:
    """(radius, angle) of the fill bore's centre at pot height z."""
    from facets import apothem, corner_angle

    zb = P.FILL_Z_BEND

    def in_corner(zz):
        return (apothem(zz + P.T_FLOOR) - P.FILL_R - P.FILL_FACE_WALL) / math.cos(math.pi / P.FACETS)

    ang = corner_angle(z + P.T_FLOOR, P.FILL_CORNER)
    if z >= zb:
        return in_corner(z), ang
    r_exit, z_exit = P.FILL_EXIT
    f = (zb - z) / (zb - z_exit)
    return in_corner(zb) + (r_exit - in_corner(zb)) * f, ang


def _fill_bore() -> cq.Workplane:
    top, z_exit = P.POT_H, P.FILL_EXIT[1]
    n = int((top + 1.0 - (z_exit - 2.0)) / 1.5) + 1
    wires = []
    for i in range(n + 1):
        z = (z_exit - 2.0) + (top + 1.0 - (z_exit - 2.0)) * i / n
        r, ang = fill_path(min(z, top))
        a = math.radians(ang)
        wires.append(cq.Wire.makeCircle(P.FILL_R, cq.Vector(r * math.cos(a), r * math.sin(a), z), cq.Vector(0, 0, 1)))
    bore = cq.Workplane("XY").add(cq.Solid.makeLoft(wires))
    r, ang = fill_path(top)                      # small funnel at the mouth
    a = math.radians(ang)
    mouth = cq.Workplane("XY").add(cq.Solid.makeCone(P.FILL_R, P.FILL_R + 0.9, 2.0,
                                                    cq.Vector(r * math.cos(a), r * math.sin(a), top - 1.9), cq.Vector(0, 0, 1)))
    return bore.union(mouth)


def make_pot() -> cq.Workplane:
    from accessories import socket_outline
    from facets import twisted_prism

    pts = pot_profile()
    body = revolve_profile(pts)
    rods = flutes()
    if rods is not None:
        body = body.union(rods)
    # faceted body from the flange up: solid between the round wall and the facets (the slicer fills it
    # with sparse infill), flaring at 45 degrees from the round waist so nothing overhangs
    zs = -P.T_FLOOR
    z1 = P.POT_H + P.T_FLOOR
    zl = P.Z_SHOULDER + (P.FLANGE_R - P.R_SKIRT) + P.FLANGE_LIP
    far = 60.0
    limit = revolve_profile([(0.0, -5.0), (P.FLANGE_R, -5.0), (P.FLANGE_R, zl), (far, zl + far - P.FLANGE_R),
                             (far, P.POT_H + 5.0), (0.0, P.POT_H + 5.0)])
    # starts 0.3 inside the flange, above its 45 degree underside
    outside_wall = revolve_profile([(P.R_SKIRT, P.Z_SHOULDER + 0.3), (far, P.Z_SHOULDER + 0.3 + far - P.R_SKIRT),
                                    (far, P.POT_H), (P.r_out(P.POT_H) - 0.5, P.POT_H), (P.R_SKIRT - 0.5, P.Z_SHOULDER + 2.0)])
    body = body.intersect(limit)      # trims the flange stock to the round waist
    body = body.union(twisted_prism(P.Z_SHOULDER, z1, 0.0, zs).intersect(outside_wall).intersect(limit))
    for a in P.FOOT_SLOT_ANGLES:
        body = body.cut(radial_box(11.0, 15.0, 1.6, -0.5, 14.0, a))
    for a in P.WINDOW_ANGLES:
        body = body.cut(prism_uz([(u, z - 0.5 if z == 0 else z) for u, z in WINDOW], 27.0, 32.0, a))
    for a in P.VENT_ANGLES:
        body = body.cut(radial_box(22.0, 26.0, 1.5, 20.0, 45.0, a))
    for s in P.LUG_STARTS:
        body = body.union(arc_solid(lug_profile(), s, P.LUG_ARC))
    body = body.intersect(twisted_prism(-2.0, z1 + 2.0, 0.0, zs))
    body = body.cut(_fill_bore())
    outline = socket_outline()
    for a in P.SOCKET_ANGLES:
        body = body.cut(prism_uv(outline, P.POT_H - P.SOCKET_LEN, P.POT_H + 1.0, a))
    return body


def make_fill_cap() -> cq.Workplane:
    """Push-in plug for the fill bore, in the pot frame: a pin and a flat head."""
    top = P.POT_H
    r, ang = fill_path(top)
    pin = cq.Workplane("XY").circle(P.FILL_R - 0.2).extrude(4.0).translate((0, 0, top - 4.0))
    head = cq.Workplane("XY").circle(P.FILL_R + 1.2).extrude(1.2).translate((0, 0, top))
    a = math.radians(ang)
    return pin.union(head).translate((r * math.cos(a), r * math.sin(a), 0))
