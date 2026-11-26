import params as P
from accessories import ACCESSORIES, at_socket
from coupons import make_bayonet_coupons, make_socket_coupon
from geo import one_solid, overlap_mm3
from printcheck import overhang_area_mm2, to_mesh


def turned(part, deg, lift=0.0):
    return part.rotate((0, 0, 0), (0, 0, 1), deg).translate((0, 0, lift))


def test_lock_coupons_reproduce_the_lock(pot, saucer):
    ring, base = make_bayonet_coupons(pot, saucer)
    assert one_solid(ring) and one_solid(base)
    assert abs(to_mesh(ring).extents[2] - (P.Z_SHOULDER - 18.5)) < 0.01
    assert overlap_mm3(turned(ring, P.LOCK_DEG, 0.02), base) < 0.01
    assert overlap_mm3(turned(ring, P.LOCK_DEG, 0.8), base) > 1.0
    assert overlap_mm3(turned(ring, P.ENTRY_DEG, 10.0), base) < 0.01
    for part in (ring, base):
        mesh = to_mesh(part)
        assert abs(mesh.bounds[0][2]) < 0.01 and overhang_area_mm2(mesh) <= 1.0


def test_socket_coupon_takes_the_key(pot):
    coupon = make_socket_coupon(pot)
    assert one_solid(coupon) and overhang_area_mm2(to_mesh(coupon)) <= 1.0
    key = at_socket(ACCESSORIES["key_blank"][0](), 30).translate((0, 0, -77.0))
    assert overlap_mm3(coupon, key) < 0.01
    assert overlap_mm3(coupon, key.translate((0.866, 0.5, 0))) > 0.3
