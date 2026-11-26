"""Writes the Bambu Studio projects: the pot (one plate per print) and the fit coupons."""
from pathlib import Path

import bambu as B
from build import OUT, parts
from printcheck import to_mesh

BED = 256.0
MARGIN = 8.0
GAP = 4.0
PLATE_STRIDE = BED * 1.2      # measured in real multi-plate Bambu projects (see ~/cad/snap-wall)
PLATE_COLS = 2

_MESHES: dict = {}


def _meshes():
    if not _MESHES:
        for name, wp in parts().items():
            m = to_mesh(wp)
            c = (m.bounds[0] + m.bounds[1]) / 2
            m.apply_translation([-c[0], -c[1], -m.bounds[0][2]])
            _MESHES[name] = m
    return _MESHES


def layout(names: list[str]) -> dict[str, tuple[float, float, float, float]]:
    """Bed-local positions: name -> (x, y, half_x, half_y), packed in rows from the front-left corner."""
    meshes = _meshes()
    out, x, y, row_h = {}, MARGIN, MARGIN, 0.0
    for name in names:
        hx, hy = (meshes[name].extents[:2] / 2).tolist()
        if x + 2 * hx > BED - MARGIN:
            x, y, row_h = MARGIN, y + row_h + GAP, 0.0
        out[name] = (x + hx, y + hy, hx, hy)
        x += 2 * hx + GAP
        row_h = max(row_h, 2 * hy)
    # centre the whole group on the bed
    xs = [v[0] - v[2] for v in out.values()] + [v[0] + v[2] for v in out.values()]
    ys = [v[1] - v[3] for v in out.values()] + [v[1] + v[3] for v in out.values()]
    dx, dy = BED / 2 - (min(xs) + max(xs)) / 2, BED / 2 - (min(ys) + max(ys)) / 2
    return {n: (cx + dx, cy + dy, hx, hy) for n, (cx, cy, hx, hy) in out.items()}


def write_project(path: Path, title: str, plates: list[list[str]]) -> None:
    meshes = _meshes()
    objs, items, cfgs, pls, sis = [], [], [], [], []
    oid = 2
    for pno, names in enumerate(plates, start=1):
        i = pno - 1
        ox, oy = (i % PLATE_COLS) * PLATE_STRIDE, -(i // PLATE_COLS) * PLATE_STRIDE
        instances, slice_objs = [], []
        for name, (x, y, _, _) in layout(names).items():
            m = meshes[name]
            objs.append(B.mesh_xml(m, oid))
            items.append(f'<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 '
                         f'{ox + x:.4f} {oy + y:.4f} 0" printable="1"/>')
            cfgs.append(f'  <object id="{oid}">\n'
                        f'    <metadata key="name" value="{name}"/>\n'
                        f'    <metadata key="extruder" value="1"/>\n'
                        f'    <part id="1" subtype="normal_part">\n'
                        f'      <metadata key="name" value="{name}"/>\n'
                        f'      <mesh_stat face_count="{len(m.faces)}" edges_fixed="0" '
                        f'degenerate_facets="0" facets_removed="0" facets_reversed="0" '
                        f'backwards_edges="0"/>\n    </part>\n  </object>')
            instances.append(f'    <model_instance>\n'
                             f'      <metadata key="object_id" value="{oid}"/>\n'
                             f'      <metadata key="instance_id" value="0"/>\n'
                             f'      <metadata key="identify_id" value="{oid * 8}"/>\n'
                             f'    </model_instance>')
            slice_objs.append(f'    <object identify_id="{oid * 8}" name="{name}" skipped="false"/>')
            oid += 1
        label = names[0] if len(names) == 1 else f"{len(names)} parts"
        pls.append(f'  <plate>\n'
                   f'    <metadata key="plater_id" value="{pno}"/>\n'
                   f'    <metadata key="plater_name" value="{label}"/>\n'
                   f'    <metadata key="locked" value="false"/>\n'
                   f'    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
                   f'    <metadata key="filament_maps" value="1"/>\n'
                   + "\n".join(instances) + '\n  </plate>')
        sis.append(f'  <plate>\n'
                   f'    <metadata key="index" value="{pno}"/>\n'
                   f'    <metadata key="printer_model_id" value="N2S"/>\n'
                   f'    <metadata key="nozzle_diameter" value="0.4"/>\n'
                   + "\n".join(slice_objs) + '\n  </plate>')
    path.parent.mkdir(exist_ok=True)
    B.write_3mf(path, path.parent, objs, items, cfgs, "\n".join(pls), "\n".join(sis), title)


def main() -> None:
    write_project(OUT / "self-watering-pot.3mf", "Self-watering pot",
                  [["pot"], ["saucer"], ["fill_cap", "key_blank", "label_plate", "stake_holder", "tube_clip"]])
    write_project(OUT / "self-watering-pot-one-plate.3mf", "Self-watering pot (one plate)",
                  [["pot", "saucer", "fill_cap", "key_blank", "label_plate", "stake_holder", "tube_clip"]])
    write_project(OUT / "fit-coupons.3mf", "Self-watering pot: fit coupons",
                  [["coupon_pot_ring", "coupon_saucer_ring", "coupon_socket", "key_blank"]])
    print("written:", OUT / "self-watering-pot.3mf", OUT / "fit-coupons.3mf")


if __name__ == "__main__":
    main()
