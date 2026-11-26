import math
import params as P
from geo import (arc_solid, has_material, one_solid, overlap_mm3, prism_uv, prism_uz,
                 radial_box, revolve_profile)

RING = [(10, 0), (12, 0), (12, 5), (10, 5)]


def test_derived_parameters():
    assert abs(P.taper_k() - 0.09146) < 1e-4
    assert P.r_band() == 39.7 and P.r_so() == 34.5
    assert P.r_tab() == 30.75 and abs(P.r_lug() - 32.1) < 1e-9
    assert P.r_out(10) == 30.5 and abs(P.r_out(92) - 36.5) < 1e-9
    assert abs(P.r_in(60) - (P.r_out(60) - 1.7)) < 1e-9


def test_revolve_profile_makes_a_full_ring():
    ring = revolve_profile(RING)
    assert has_material(ring, 11, 0, 2.5) and has_material(ring, 11, 200, 2.5)
    assert not has_material(ring, 9, 0, 2.5) and not has_material(ring, 11, 0, 6)
    assert abs(ring.val().Volume() - math.pi * 44 * 5) < 0.5
    assert one_solid(ring)


def test_arc_solid_runs_counter_clockwise_from_start():
    arc = arc_solid(RING, start_deg=30, sweep_deg=40)
    assert has_material(arc, 11, 31, 2.5) and has_material(arc, 11, 69, 2.5)
    assert not has_material(arc, 11, 29, 2.5) and not has_material(arc, 11, 71, 2.5)
    assert not has_material(arc, 11, -50, 2.5)


def test_radial_box_is_centred_on_its_angle():
    box = radial_box(r0=10, r1=14, width=2, z0=0, z1=3, deg=90)
    assert has_material(box, 12, 90, 1.5)
    assert not has_material(box, 12, 0, 1.5) and not has_material(box, 12, 96, 1.5)


def test_prisms_put_u_counter_clockwise():
    uv = prism_uv([(-1, 10), (3, 10), (3, 12), (-1, 12)], z0=0, z1=2, deg=0)
    assert has_material(uv, 11.18, 10.3, 1.0) and not has_material(uv, 11.18, -10.3, 1.0)
    uz = prism_uz([(-1, 0), (3, 0), (3, 2), (-1, 2)], r0=10, r1=12, deg=0)
    assert has_material(uz, 11.18, 10.3, 1.0) and not has_material(uz, 11.18, -10.3, 1.0)


def test_overlap_volume():
    a = radial_box(0, 10, 10, 0, 10, 0)
    b = radial_box(5, 15, 10, 0, 10, 0)
    assert abs(overlap_mm3(a, b) - 500) < 0.5
    assert overlap_mm3(a, radial_box(20, 30, 10, 0, 10, 0)) == 0.0
