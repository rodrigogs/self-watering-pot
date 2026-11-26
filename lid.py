"""Sliding lid for the fill spout, and the rails, stops and frame it needs on the saucer.

All in the saucer's print frame, spout along +Y. The lid enters from the back end, slides toward
the pot along two 45-degree rails on the spout's side walls and stops against two blocks just
outside the pot's drip flange. A fin on top gives the thumb something to push and pull.
"""
import cadquery as cq

import params as P

CLEAR = 0.25            # lip and skirt to rail, per face
GAP_TOP = 0.2           # lid plate above the spout top
PLATE_T = 1.6
SKIRT_T = 1.6
RAIL_W = 1.0            # how far a rail stands out of the spout wall
RAIL_EMBED = 0.2
RAIL_DROP = 2.6         # rail height below the spout top
LID_Y0 = 35.6           # closed lid's front edge (the stop blocks end 0.2 before it)
LID_OVERHANG = 0.8      # lid runs past the spout's back end
FIN = (12.0, 1.6, 3.0)  # width, thickness, height


def spout_top() -> float:
    return P.T_FLOOR + P.H_RIM


def spout_half() -> float:
    return P.SPOUT_W / 2 + P.SAUCER_WALL


def spout_end_y() -> float:
    return P.R_SI + P.SPOUT_D + P.SAUCER_WALL


def _prism_x(points_yz, x0: float, x1: float) -> cq.Workplane:
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(points_yz).close().extrude(x1 - x0)


def _prism_y(points_xz, y0: float, y1: float) -> cq.Workplane:
    # XZ workplane extrudes toward -Y, so start at y1
    return cq.Workplane("XZ", origin=(0, y1, 0)).polyline(points_xz).close().extrude(y1 - y0)


def _mirror_x(wp: cq.Workplane) -> cq.Workplane:
    return wp.union(wp.mirror("YZ"))


def rail_profile() -> list[tuple[float, float]]:
    """Right rail, (x, z): a bead whose underside is 45 degrees."""
    w, top = spout_half(), spout_top()
    z_low = top - RAIL_DROP
    x_in = w - RAIL_EMBED
    return [(x_in, z_low - RAIL_EMBED), (w + RAIL_W, z_low + RAIL_W), (w + RAIL_W, top), (x_in, top)]


def spout_fittings() -> cq.Workplane:
    """Rails and stop blocks, to be unioned onto the saucer's spout."""
    rails = _mirror_x(_prism_y(rail_profile(), LID_Y0 - 0.2, spout_end_y()))
    w, top = spout_half(), spout_top()
    stop = (cq.Workplane("XY").box(w - P.SPOUT_W / 2, 0.8, PLATE_T + GAP_TOP + 0.2, centered=False)
            .translate((P.SPOUT_W / 2, LID_Y0 - 1.0, top - 0.2)))
    return rails.union(_mirror_x(stop))


def make_lid() -> cq.Workplane:
    """The lid in its closed position, in the saucer frame."""
    w, top = spout_half(), spout_top()
    y1 = spout_end_y() + LID_OVERHANG
    x_skirt = w + RAIL_W + CLEAR
    x_out = x_skirt + SKIRT_T
    z_plate = top + GAP_TOP
    z_low = top - RAIL_DROP
    z_bottom = z_low - 1.0
    plate = cq.Workplane("XY").box(2 * x_out, y1 - LID_Y0, PLATE_T, centered=False).translate((-x_out, LID_Y0, z_plate))
    skirt = _prism_y([(x_skirt, z_bottom), (x_out, z_bottom), (x_out, z_plate + 0.1), (x_skirt, z_plate + 0.1)],
                     LID_Y0, y1)
    # lip top runs parallel to the rail underside, CLEAR away from it (normal), so it hooks under the rail
    shift = CLEAR * 2 ** 0.5
    x_lip = w + CLEAR

    under = lambda x: z_low + (x - w)       # rail underside: z = z_low at the wall face, rising 45 degrees
    lip = _prism_y([(x_lip, z_bottom), (x_skirt + 0.1, z_bottom), (x_skirt + 0.1, under(x_skirt + 0.1) - shift),
                    (x_lip, under(x_lip) - shift)], LID_Y0, y1)
    fx, fy, fz = FIN
    fin = (cq.Workplane("XY").box(fx, fy, fz + 0.1, centered=False)
           .translate((-fx / 2, y1 - 3.0 - fy, z_plate + PLATE_T - 0.1)))
    return plate.union(_mirror_x(skirt.union(lip))).union(fin)


def lid_to_print(lid: cq.Workplane) -> cq.Workplane:
    """Upright, skirts on the bed; the plate bridges between them."""
    bb = lid.val().BoundingBox()
    return lid.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
