import cadquery as cq
from build import parts
from printcheck import overhang_area_mm2, to_mesh


def test_cube_on_the_bed_has_no_overhang():
    assert overhang_area_mm2(to_mesh(cq.Workplane("XY").box(10, 10, 10, centered=(True, True, False)))) < 0.01


def test_mushroom_underside_is_counted():
    post = cq.Workplane("XY").box(2, 2, 5, centered=(True, True, False))
    cap = cq.Workplane("XY").workplane(offset=5).box(10, 10, 2, centered=(True, True, False))
    assert abs(overhang_area_mm2(to_mesh(post.union(cap))) - 96.0) < 0.5


def test_45_degree_cone_passes_and_30_degree_cone_fails():
    steep = cq.Workplane("XY").circle(5).workplane(offset=5).circle(10).loft()
    flat = cq.Workplane("XY").circle(5).workplane(offset=5).circle(13.66).loft()
    assert overhang_area_mm2(to_mesh(steep)) < 0.01
    assert overhang_area_mm2(to_mesh(flat)) > 100


def test_parts_print_without_supports():
    limits = {"pot": 45.0,          # ten 1.6 mm bridges over the foot slots
              "spout_lid": 330.0}   # the lid plate bridges between its skirts
    for name, part in parts().items():
        mesh = to_mesh(part)
        assert mesh.is_watertight and len(mesh.split()) == 1, name
        assert overhang_area_mm2(mesh) <= limits.get(name, 1.0), (name, overhang_area_mm2(mesh))
        assert mesh.bounds[0][2] > -0.01 and max(mesh.extents[:2]) < 250, name
