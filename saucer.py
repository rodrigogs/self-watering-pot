"""The saucer: water reservoir with twist-lock tabs, stops, detents, centering ribs and fill spout."""
import cadquery as cq

import params as P
from geo import arc_solid, prism_uv, revolve_profile

EMBED = 0.2


def _top(r: float) -> float:
    return P.T_FLOOR + P.H_RIM + (r - P.r_tab())


def saucer_profile() -> list[tuple[float, float]]:
    """Round stock; make_saucer trims the outside to the facets."""
    ro, rw = P.R_REVOLVE_OUT, P.WAIST_R
    crest = _top(rw)       # the rim rises to the waist, then falls away at 45 degrees to the facets
    return [(0.0, 0.0), (ro, 0.0), (ro, crest - (ro - rw)), (rw, crest), (P.R_SI, _top(P.R_SI)),
            (P.R_SI, P.T_FLOOR), (0.0, P.T_FLOOR)]


def _ramp(h_corner: float) -> list[tuple[float, float]]:
    re, rt, t = P.R_SI + EMBED, P.r_tab(), P.T_FLOOR
    # Flat top at H_RIM: a top on the wall's own cone would make coincident faces the kernel cannot fuse.
    return [(re, t + h_corner - (re - rt)), (rt, t + h_corner), (rt, t + P.H_RIM), (re, t + P.H_RIM)]


def tab_profile() -> list[tuple[float, float]]:
    return _ramp(P.H_TAB)


def stop_profile() -> list[tuple[float, float]]:
    return _ramp(P.H_TAB - 4.4)


def saucer_void(h_max: float) -> cq.Workplane:
    return cq.Workplane("XY").circle(P.R_SI).extrude(h_max).translate((0, 0, P.T_FLOOR))


def _rib(a: float) -> cq.Workplane:
    t, rt, re = P.T_FLOOR, P.r_tab(), P.R_SI + EMBED
    pts = [(rt, t - EMBED), (re, t - EMBED), (re, t + 18.0), (rt + 1.2, t + 18.0), (rt, t + 16.8)]
    rib = cq.Workplane("XZ").polyline(pts).close().extrude(1.0, both=True)
    return rib.rotate((0, 0, 0), (0, 0, 1), a)


def make_saucer() -> cq.Workplane:
    from facets import twisted_prism

    t = P.T_FLOOR
    body = revolve_profile(saucer_profile()).intersect(twisted_prism(-1.0, 45.0))
    if P.MAX_BEAD > 0:      # a line at the maximum water level, seen through the translucent wall
        re, z = P.R_SI + EMBED, t + P.Z_WATER
        body = body.union(revolve_profile([(re, z - P.MAX_BEAD - EMBED), (P.R_SI - P.MAX_BEAD, z), (re, z)]))
    for s in P.TAB_STARTS:
        body = body.union(arc_solid(tab_profile(), s, P.TAB_ARC))
        body = body.union(arc_solid(stop_profile(), s, P.STOP_ARC))
    if P.DETENT_BITE > 0:
        apex = P.r_lug() - P.DETENT_BITE
        tri = [(-1.5, P.R_SI), (0.0, apex), (1.5, P.R_SI), (1.5, P.R_SI + EMBED), (-1.5, P.R_SI + EMBED)]
        top = t + P.H_TAB - (P.R_SI - P.r_tab())
        for c in P.DETENT_CENTERS:
            body = body.union(prism_uv(tri, t - EMBED, top, c))
    for a in P.RIB_ANGLES:
        body = body.union(_rib(a))
    return body
