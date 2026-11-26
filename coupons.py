"""Small test prints cut from the real parts: the twist lock rings and one rim socket."""
import cadquery as cq

import params as P
from geo import arc_solid

RING_H0 = 18.5     # cut height, as h (height above the saucer floor top)
SOCKET_Z0 = 77.0


def _tube(r0: float, r1: float, z0: float, z1: float) -> cq.Workplane:
    return cq.Workplane("XY").circle(r1).circle(r0).extrude(z1 - z0).translate((0, 0, z0))


def make_bayonet_coupons(pot: cq.Workplane, saucer: cq.Workplane) -> tuple[cq.Workplane, cq.Workplane]:
    ring = pot.intersect(_tube(27.0, 34.0, RING_H0, P.Z_SHOULDER)).translate((0, 0, -RING_H0))
    z0 = RING_H0 + P.T_FLOOR
    base = saucer.intersect(_tube(29.0, 36.0, z0, z0 + 20.0)).translate((0, 0, -z0))
    return ring, base


def make_socket_coupon(pot: cq.Workplane) -> cq.Workplane:
    wedge = arc_solid([(20.0, SOCKET_Z0), (45.0, SOCKET_Z0), (45.0, P.POT_H + 1), (20.0, P.POT_H + 1)], -30.0, 60.0)
    return pot.intersect(wedge).translate((0, 0, -SOCKET_Z0))
