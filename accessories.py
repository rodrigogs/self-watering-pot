"""Rim accessory interface: the dovetail socket cut into the rim band, and the key that fits it."""
import math

import params as P


def _half_width(v: float) -> float:
    v_back = P.r_band() - P.SOCKET_DEPTH
    slope = (P.SOCKET_BASE - P.SOCKET_MOUTH) / 2 / P.SOCKET_DEPTH
    return P.SOCKET_BASE / 2 - (v - v_back) * slope


def socket_outline() -> list[tuple[float, float]]:
    v_back, v_out = P.r_band() - P.SOCKET_DEPTH, P.r_band() + P.SOCKET_OVERSHOOT
    return [(-_half_width(v_back), v_back), (_half_width(v_back), v_back),
            (_half_width(v_out), v_out), (-_half_width(v_out), v_out)]


def key_outline() -> list[tuple[float, float]]:
    slope = (P.SOCKET_BASE - P.SOCKET_MOUTH) / 2 / P.SOCKET_DEPTH
    shift = P.ACC_CLEAR / math.cos(math.atan(slope))   # flank offset measured along u
    v_back, v_face = P.r_band() - P.SOCKET_DEPTH + P.ACC_CLEAR, P.r_band()
    return [(-(_half_width(v_back) - shift), v_back), (_half_width(v_back) - shift, v_back),
            (_half_width(v_face) - shift, v_face), (-(_half_width(v_face) - shift), v_face)]


# ---------------------------------------------------------------- starter accessories
# Built in the use frame: the pot's own frame with the socket at 0 degrees.

import cadquery as cq  # noqa: E402

from geo import prism_uv  # noqa: E402

FACE_V = 40.0          # flat faces in front of the band start here (band face is r 39.7)


def _key() -> cq.Workplane:
    key = prism_uv(key_outline(), P.POT_H - P.SOCKET_LEN + 0.4, P.POT_H, 0.0)
    half = key_outline()[2][0]
    neck = prism_uv([(-half, P.r_band() - 0.1), (half, P.r_band() - 0.1), (half, FACE_V + 0.1), (-half, FACE_V + 0.1)],
                    P.POT_H - P.SOCKET_LEN + 0.4, P.POT_H, 0.0)
    return key.union(neck)


def _front_plate(half_u: float, z0: float, z1: float) -> cq.Workplane:
    return prism_uv([(-half_u, FACE_V), (half_u, FACE_V), (half_u, FACE_V + 1.6), (-half_u, FACE_V + 1.6)], z0, z1, 0.0)


def _tube(v: float, r_in: float, r_out: float, z0: float, z1: float) -> cq.Workplane:
    return cq.Workplane("XY").circle(r_out).circle(r_in).extrude(z1 - z0).translate((v, 0, z0))


def _rim_plate_with_sleeve(v: float, r_in: float, r_out: float, z0: float) -> cq.Workplane:
    top = P.POT_H
    plate = prism_uv([(-6.0, v), (6.0, v), (6.0, P.r_band()), (-6.0, P.r_band())], top, top + 2.0, 0.0)
    plate = plate.union(cq.Workplane("XY").circle(r_out).extrude(2.0).translate((v, 0, top)))
    sleeve = _tube(v, r_in, r_out, z0, top + 2.0)
    bore = cq.Workplane("XY").circle(r_in).extrude(20.0).translate((v, 0, z0 - 5.0))
    key = prism_uv(key_outline(), P.POT_H - P.SOCKET_LEN + 0.4, P.POT_H + 0.1, 0.0)
    return plate.union(sleeve).union(key).cut(bore)


def make_key_blank() -> cq.Workplane:
    return _key().union(_front_plate(6.0, 82.0, 94.0))


def make_label_plate() -> cq.Workplane:
    return _key().union(_front_plate(20.0, 80.0, 102.0))


def make_stake_holder() -> cq.Workplane:
    return _rim_plate_with_sleeve(28.0, 3.2, 5.2, 84.0)


def make_tube_clip() -> cq.Workplane:
    clip = _rim_plate_with_sleeve(28.5, 3.1, 4.8, 86.0)
    slot = cq.Workplane("XY").box(10.0, 4.6, 12.0, centered=(False, True, False)).translate((28.5 - 10.0, 0, 85.0))
    return clip.cut(slot)


def at_socket(part: cq.Workplane, deg: float) -> cq.Workplane:
    return part.rotate((0, 0, 0), (0, 0, 1), deg)


def to_print(part: cq.Workplane, orientation: str) -> cq.Workplane:
    """'back': the outer face on the bed; 'flipped': the rim-top plate on the bed."""
    if orientation == "back":
        turned = part.rotate((0, 0, 0), (0, 1, 0), 90)
    elif orientation == "flipped":
        turned = part.rotate((0, 0, 0), (1, 0, 0), 180)
    else:
        raise ValueError(orientation)
    bb = turned.val().BoundingBox()
    return turned.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


ACCESSORIES = {
    "key_blank": (make_key_blank, "back"),
    "label_plate": (make_label_plate, "back"),
    "stake_holder": (make_stake_holder, "flipped"),
    "tube_clip": (make_tube_clip, "flipped"),
}
