import params as P
import pot as pot_mod
from geo import has_material, one_solid

AXISYMMETRIC = [  # at 12 degrees, clear of every polar feature
    (5.0, 12, 0.6, True), (12.2, 12, 10.0, True), (5.0, 12, 10.0, False), (20.0, 12, 10.0, False),
    (29.6, 12, 10.0, True), (20.0, 12, 27.5, True), (20.0, 12, 24.5, False), (20.0, 12, 31.0, False),
    (33.0, 12, 29.5, True), (33.0, 12, 27.5, False), (31.2, 12, 60.0, False), (32.6, 12, 60.0, True),
    (38.5, 12, 87.0, True), (30.0, 12, 87.0, False), (35.6, 12, 87.0, True),
    (30.3, 12, 0.2, False), (30.3, 12, 1.0, True),
]
FOOT_SLOTS = [(12.2, 0, 5.0, False), (12.2, 0, 0.3, False), (12.2, 18, 5.0, True),
              (12.2, 0, 15.5, True), (12.2, 324, 5.0, False)]
WINDOWS = [(29.6, 30, 5.0, False), (29.6, 30, 16.5, False), (29.6, 30, 19.0, True),
           (29.6, 60, 5.0, True), (29.6, 37, 16.0, True), (29.6, 330, 5.0, False)]
VENTS = [(24.0, 0, 32.4, False), (24.0, 30, 32.4, True), (24.0, 300, 32.4, False)]
LUGS = [(31.6, 42.5, 22.1, True), (31.6, 42.5, 20.6, False), (31.6, 42.5, 23.5, False),
        (31.6, 29, 22.1, False), (31.6, 56, 22.1, False), (31.6, 162.5, 22.1, True),
        (31.6, 282.5, 22.1, True), (31.6, 102.5, 22.1, False)]


def check(part, probes):
    wrong = [p for p in probes if has_material(part, p[0], p[1], p[2]) != p[3]]
    assert not wrong, wrong


def test_profile_junctions():
    pts = pot_mod.pot_profile()
    for expected in [(29.871, 38.106), (30.142, 41.074), (11.3, 18.619)]:
        assert any(abs(r - expected[0]) < 0.01 and abs(z - expected[1]) < 0.01 for r, z in pts), expected


def test_pot_is_one_valid_solid(pot):
    assert one_solid(pot)
    assert 49.0 < pot.val().Volume() / 1000 < 125.0


def test_axisymmetric_body(pot): check(pot, AXISYMMETRIC)
def test_foot_slots_reach_the_bed(pot): check(pot, FOOT_SLOTS)


def test_skirt_windows_vent_above_the_water_line(pot):
    check(pot, WINDOWS)
    assert 16.5 > P.Z_WATER


def test_funnel_vents(pot): check(pot, VENTS)
def test_lugs(pot): check(pot, LUGS)


def test_lug_follows_the_axial_clearance(monkeypatch, pot):
    assert has_material(pot, 31.6, 42.5, 22.7)
    monkeypatch.setattr(P, "CLEAR_AXIAL", 0.55)
    assert not has_material(pot_mod.make_pot(), 31.6, 42.5, 22.7)



def test_fill_bore_is_hidden_in_a_corner(pot):
    from geo import overlap_mm3, revolve_profile
    for z in (91.0, 70.0, 50.0, 40.0, 34.0):
        r, ang = pot_mod.fill_path(z)
        assert not has_material(pot, r, ang, z), z                 # the bore is open from rim to reservoir
    r, ang = pot_mod.fill_path(70.0)
    assert has_material(pot, r, ang + 45.0, 70.0)                  # other corners are solid
    pts = pot_mod.pot_profile()
    soil = revolve_profile([(0.0, P.FOOT_FLOOR), pts[-2], pts[-3], pts[-4], (P.r_in(P.POT_H), P.POT_H), (0.0, P.POT_H)])
    walls = pot.union(soil)                                        # pot with its soil space filled in
    probe = revolve_profile([(0.0, 42.0), (P.r_in(42.0) - 0.2, 42.0), (P.r_in(91.0) - 0.2, 91.0), (0.0, 91.0)])
    assert abs(overlap_mm3(walls, probe) - probe.val().Volume()) < 1.0   # the bore never breaks into the soil space
