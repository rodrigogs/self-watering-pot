"""Small CadQuery helpers in cylindrical terms: (r, angle, z) about the Z axis.

(u, v) polygons are drawn in a frame turned to an angle: v is the distance from the
axis along that angle, u is tangential, positive counter-clockwise.
"""
import math

import cadquery as cq

ORIGIN = (0, 0, 0)
Z_AXIS = (0, 0, 1)


def cyl(r: float, deg: float, z: float) -> cq.Vector:
    a = math.radians(deg)
    return cq.Vector(r * math.cos(a), r * math.sin(a), z)


def _turn(wp: cq.Workplane, deg: float) -> cq.Workplane:
    return wp.rotate(ORIGIN, Z_AXIS, deg) if deg else wp


def revolve_profile(points) -> cq.Workplane:
    return arc_solid(points, 0.0, 360.0)


def arc_solid(points, start_deg: float, sweep_deg: float) -> cq.Workplane:
    body = cq.Workplane("XZ").polyline(list(points)).close().revolve(sweep_deg, (0, 0, 0), (0, 1, 0))
    return _turn(body, start_deg)


def radial_box(r0, r1, width, z0, z1, deg) -> cq.Workplane:
    box = cq.Workplane("XY").box(r1 - r0, width, z1 - z0, centered=False).translate((r0, -width / 2, z0))
    return _turn(box, deg)


def prism_uv(points_uv, z0, z1, deg) -> cq.Workplane:
    pts = [(v, u) for u, v in points_uv]
    body = cq.Workplane("XY", origin=(0, 0, z0)).polyline(pts).close().extrude(z1 - z0)
    return _turn(body, deg)


def prism_uz(points_uz, r0, r1, deg) -> cq.Workplane:
    body = cq.Workplane("YZ", origin=(r0, 0, 0)).polyline(list(points_uz)).close().extrude(r1 - r0)
    return _turn(body, deg)


def _solids(wp: cq.Workplane):
    return [s for v in wp.vals() if isinstance(v, cq.Shape) for s in v.Solids()]


def has_material(wp: cq.Workplane, r: float, deg: float, z: float) -> bool:
    p = cyl(r, deg, z)
    return any(s.isInside(p) for s in _solids(wp))


def overlap_mm3(a: cq.Workplane, b: cq.Workplane) -> float:
    try:
        inter = a.intersect(b)
    except Exception:
        return 0.0
    return sum(s.Volume() for s in _solids(inter))


def one_solid(wp: cq.Workplane) -> bool:
    solids = _solids(wp)
    return len(solids) == 1 and solids[0].isValid()
