import params as P
import saucer as saucer_mod
from geo import has_material, one_solid

AXISYMMETRIC = [(10.0, 15, 0.8, True), (33.5, 15, 15.0, True), (31.0, 15, 15.0, False),
                (33.5, 15, 29.0, True), (33.0, 15, 30.3, False), (34.2, 15, 30.6, True)]
TABS = [(31.5, 45, 26.6, True), (31.5, 45, 24.0, False), (31.5, 10, 26.6, False),
        (31.5, 165, 26.6, True), (31.5, 285, 26.6, True), (31.5, 120, 26.6, False)]
STOPS = [(31.5, 27.5, 23.6, True), (31.5, 35, 23.6, False), (31.5, 147.5, 23.6, True)]
DETENTS = [(32.1, 57.7, 12.0, True), (32.1, 53, 12.0, False), (31.7, 57.7, 12.0, False), (32.1, 177.7, 12.0, True)]
RIBS = [(31.5, 5, 11.6, True), (31.5, 10, 11.6, False), (31.5, 5, 21.6, False), (30.6, 5, 11.6, False),
        (31.5, 245, 11.6, True)]
SPOUT = [(39.0, 90, 10.0, False), (39.0, 90, 0.8, True), (44.6, 90, 10.0, True),
         (42.8, 90, 10.0, True),    # MAX ledge: material below the fill line
         (42.8, 90, 22.0, False),   # and open above it
         (39.19, 75.82, 10.0, True), (33.5, 90, 15.0, False)]


def check(part, probes):
    wrong = [p for p in probes if has_material(part, p[0], p[1], p[2]) != p[3]]
    assert not wrong, wrong


def test_saucer_is_one_valid_solid(saucer): assert one_solid(saucer)
def test_axisymmetric_body(saucer): check(saucer, AXISYMMETRIC)
def test_tabs(saucer): check(saucer, TABS)
def test_stops(saucer): check(saucer, STOPS)
def test_detents(saucer): check(saucer, DETENTS)
def test_centering_ribs(saucer): check(saucer, RIBS)
def test_spout_and_max_ledge(saucer): check(saucer, SPOUT)


def test_overfill_leaves_through_the_spout(saucer):
    assert not has_material(saucer, 44.6, 90, 1.6 + 26.5)
    assert has_material(saucer, 33.5, 15, 1.6 + 27.0)


def test_void_volume():
    assert 54.0 < saucer_mod.saucer_void(P.Z_WATER).val().Volume() / 1000 < 56.5


def test_no_detent_when_bite_is_zero(monkeypatch):
    monkeypatch.setattr(P, "DETENT_BITE", 0.0)
    assert not has_material(saucer_mod.make_saucer(), 32.1, 57.7, 12.0)


def test_tab_follows_the_radial_clearance(monkeypatch, saucer):
    assert has_material(saucer, 30.9, 45, 1.6 + 25.0)
    monkeypatch.setattr(P, "CLEAR_RADIAL", 0.5)
    assert not has_material(saucer_mod.make_saucer(), 30.9, 45, 1.6 + 25.0)
