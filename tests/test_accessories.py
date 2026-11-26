import math
import params as P
from accessories import ACCESSORIES, at_socket, to_print
from geo import has_material, one_solid, overlap_mm3
from printcheck import overhang_area_mm2, to_mesh


def moved(part, deg, radial=0.0, lift=0.0):
    a = math.radians(deg)
    return at_socket(part, deg).translate((radial * math.cos(a), radial * math.sin(a), lift))


def test_each_accessory_fits_every_socket_and_is_held(pot):
    for name, (make, _) in ACCESSORIES.items():
        part = make()
        assert one_solid(part), name
        for a in P.SOCKET_ANGLES:
            if a == P.FILL_DEG and name in ("stake_holder", "tube_clip"):
                continue        # the fill channel occupies the inside of the back socket
            assert overlap_mm3(pot, moved(part, a, lift=0.02)) < 0.01, (name, a)
        assert overlap_mm3(pot, moved(part, 0, radial=1.0)) > 0.3, name
        assert overlap_mm3(pot, moved(part, 0, lift=12.0)) < 0.01, name


def test_each_accessory_prints_without_supports():
    for name, (make, orientation) in ACCESSORIES.items():
        mesh = to_mesh(to_print(make(), orientation))
        assert mesh.is_watertight and abs(mesh.bounds[0][2]) < 0.01, name
        assert overhang_area_mm2(mesh) <= 1.0, (name, overhang_area_mm2(mesh))


def test_key_sits_in_the_socket():
    key = at_socket(ACCESSORIES["key_blank"][0](), 0)
    assert has_material(key, 38.4, 0, 87.0) and not has_material(key, 38.4, 0, 83.2)


def test_stake_and_tube_openings():
    stake = at_socket(ACCESSORIES["stake_holder"][0](), 0)
    assert not has_material(stake, 28.0, 0, 88.0) and has_material(stake, 32.2, 0, 88.0)
    assert has_material(stake, 35.0, 0, 93.0)
    tube = at_socket(ACCESSORIES["tube_clip"][0](), 0)
    assert not has_material(tube, 28.5, 0, 89.0)
    assert not has_material(tube, 24.5, 0, 89.0)
    assert not has_material(tube, 24.5, 0, 93.0)
    assert has_material(tube, 32.4, 0, 89.0)


def test_key_follows_the_accessory_clearance(monkeypatch, pot):
    monkeypatch.setattr(P, "ACC_CLEAR", -0.1)
    assert overlap_mm3(pot, at_socket(ACCESSORIES["key_blank"][0](), 0)) > 0.3
