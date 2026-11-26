import numpy as np
import params as P
import pot as pot_mod, saucer as saucer_mod
from assembly import free_water_ml, place_pot, soil_ml
from geo import has_material, overlap_mm3

SEATED = 0.02   # avoids coplanar faces in the boolean


def test_seated_and_locked_in_all_three_orientations(pot, saucer):
    for turn in (0, 120, 240):
        assert overlap_mm3(place_pot(pot, P.LOCK_DEG + turn, SEATED), saucer) < 0.01


def test_locked_pot_cannot_be_lifted(pot, saucer):
    assert overlap_mm3(place_pot(pot, P.LOCK_DEG, 0.8), saucer) > 1.0


def test_pot_lifts_out_at_the_entry_angle(pot, saucer):
    for lift in np.arange(SEATED, 32.0, 2.0):
        assert overlap_mm3(place_pot(pot, P.ENTRY_DEG, float(lift)), saucer) < 0.01, lift


def test_twist_meets_only_the_detent(pot, saucer):
    sweep = [overlap_mm3(place_pot(pot, float(d), SEATED), saucer) for d in np.arange(P.ENTRY_DEG, -0.01, -2.5)]
    assert sweep[0] < 0.01 and sweep[-1] < 0.01
    assert max(sweep) < 2.0
    mid = place_pot(pot, 15.0, 0.0)
    assert has_material(mid, 32.0, 57.7, 1.6 + 22.1) and has_material(saucer, 32.0, 57.7, 1.6 + 22.1)


def test_stop_blocks_over_rotation(pot, saucer):
    assert overlap_mm3(place_pot(pot, P.LOCK_DEG - 3.0, SEATED), saucer) > 0.5


def test_twist_is_free_without_detents(monkeypatch, pot):
    monkeypatch.setattr(P, "DETENT_BITE", 0.0)
    plain = saucer_mod.make_saucer()
    assert max(overlap_mm3(place_pot(pot, float(d), SEATED), plain) for d in np.arange(P.ENTRY_DEG, -0.01, -5.0)) < 0.01


def test_looser_clearances_still_assemble(monkeypatch):
    monkeypatch.setattr(P, "CLEAR_LUG", 0.45)
    monkeypatch.setattr(P, "CLEAR_AXIAL", 0.50)
    monkeypatch.setattr(P, "CLEAR_RADIAL", 0.35)
    p, s = pot_mod.make_pot(), saucer_mod.make_saucer()
    assert overlap_mm3(place_pot(p, P.LOCK_DEG, SEATED), s) < 0.01
    assert overlap_mm3(place_pot(p, P.LOCK_DEG, 1.0), s) > 1.0


def test_volumes(pot, saucer):
    assert 38.0 < free_water_ml(pot, saucer) < 47.0
    assert 170.0 < soil_ml() < 187.0
