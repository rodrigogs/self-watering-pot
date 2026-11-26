import params as P
from assembly import place_pot
from geo import one_solid, overlap_mm3
from lid import lid_to_print, make_lid
from printcheck import overhang_area_mm2, to_mesh


def test_closed_lid_fits_and_is_held(saucer):
    lid = make_lid()
    assert one_solid(lid)
    assert overlap_mm3(lid, saucer) < 0.01
    assert overlap_mm3(lid.translate((0, 0, 0.8)), saucer) > 0.5      # the rails hold it down
    assert overlap_mm3(lid.translate((0, -0.6, 0)), saucer) > 0.1      # the stop blocks it


def test_lid_slides_out_backwards(saucer):
    lid = make_lid()
    for dy in (3.0, 6.0, 9.0, 12.0):
        assert overlap_mm3(lid.translate((0, dy, 0)), saucer) < 0.01, dy


def test_closed_lid_clears_the_locked_pot(pot):
    assert overlap_mm3(make_lid(), place_pot(pot, P.LOCK_DEG, 0.02)) < 0.01


def test_lid_prints_upright():
    mesh = to_mesh(lid_to_print(make_lid()))
    assert mesh.is_watertight and abs(mesh.bounds[0][2]) < 0.01
    assert overhang_area_mm2(mesh) < 330.0      # only the plate, bridging between the two skirts
