"""The saucer: water reservoir with twist-lock tabs, stops, detents, centering ribs and fill spout."""
import cadquery as cq

import params as P
from geo import arc_solid, prism_uv, revolve_profile

POCKET_Y0 = 28.0
EMBED = 0.2


def _top(r: float) -> float:
    return P.T_FLOOR + P.H_RIM + (r - P.r_tab())


def saucer_profile() -> list[tuple[float, float]]:
    ch, ro = P.EDGE_CHAMFER, P.r_so()
    return [(0.0, 0.0), (ro - ch, 0.0), (ro, ch), (ro, _top(ro)), (P.R_SI, _top(P.R_SI)),
            (P.R_SI, P.T_FLOOR), (0.0, P.T_FLOOR)]


def _ramp(h_corner: float) -> list[tuple[float, float]]:
    re, rt, t = P.R_SI + EMBED, P.r_tab(), P.T_FLOOR
    # Flat top at H_RIM: a top on the wall's own cone would make coincident faces the kernel cannot fuse.
    return [(re, t + h_corner - (re - rt)), (rt, t + h_corner), (rt, t + P.H_RIM), (re, t + P.H_RIM)]


def tab_profile() -> list[tuple[float, float]]:
    return _ramp(P.H_TAB)


def stop_profile() -> list[tuple[float, float]]:
    return _ramp(P.H_TAB - 4.4)


def _rounded_slot(half: float, y_end: float, z0: float, z1: float) -> cq.Workplane:
    rect = cq.Workplane("XY").box(2 * half, y_end - POCKET_Y0, z1 - z0, centered=False).translate(
        (-half, POCKET_Y0, z0))
    end = cq.Workplane("XY").circle(half).extrude(z1 - z0).translate((0, y_end, z0))
    return rect.union(end)


def _spout_end() -> float:
    return P.R_SI + P.SPOUT_D - P.SPOUT_W / 2


def _pocket(z0: float, z1: float) -> cq.Workplane:
    half, t = P.SPOUT_W / 2, P.T_FLOOR
    z_max = t + P.Z_WATER
    parts = []
    if z0 < z_max:
        parts.append(_rounded_slot(half, _spout_end() - P.MAX_STEP, z0, min(z1, z_max)))
    if z1 > z_max:
        parts.append(_rounded_slot(half, _spout_end(), max(z0, z_max), z1))
    out = parts[0]
    for p in parts[1:]:
        out = out.union(p)
    return out


def saucer_void(h_max: float) -> cq.Workplane:
    t = P.T_FLOOR
    cavity = cq.Workplane("XY").circle(P.R_SI).extrude(h_max).translate((0, 0, t))
    return cavity.union(_pocket(t, t + h_max))


def _rib(a: float) -> cq.Workplane:
    t, rt, re = P.T_FLOOR, P.r_tab(), P.R_SI + EMBED
    pts = [(rt, t - EMBED), (re, t - EMBED), (re, t + 18.0), (rt + 1.2, t + 18.0), (rt, t + 16.8)]
    rib = cq.Workplane("XZ").polyline(pts).close().extrude(1.0, both=True)
    return rib.rotate((0, 0, 0), (0, 0, 1), a)


def make_saucer() -> cq.Workplane:
    t = P.T_FLOOR
    body = revolve_profile(saucer_profile())
    # square-ended spout body, so the lid's rails run straight to the end
    half_out = P.SPOUT_W / 2 + P.SAUCER_WALL
    y_end = _spout_end() + P.SPOUT_W / 2 + P.SAUCER_WALL
    spout = cq.Workplane("XY").box(2 * half_out, y_end - POCKET_Y0, t + P.H_RIM, centered=False).translate(
        (-half_out, POCKET_Y0, 0.0))
    body = body.union(spout.cut(cq.Workplane("XY").circle(P.R_SI).extrude(40)))
    body = body.cut(_pocket(t, t + 40.0))
    from lid import spout_fittings

    body = body.union(spout_fittings())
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
