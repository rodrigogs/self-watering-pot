"""Bambu Lab A1 profile and 3MF packaging.

Settings start from the real profiles Bambu Studio installs: resolve_profile() flattens the
`inherits` chain into the full set of keys. Only these are changed on top, for this pot:

  wall_loops 5             the 2.1 mm saucer wall is 5 lines: solid, no gaps for water to find
  top_shell_layers 5       solid tops on tabs, lugs and keys
  bottom_shell_layers 8    8 x 0.2 = the whole 1.6 saucer floor and 1.2 foot floor are solid
  seam_position back       seams go to the back (spout side), away from the name on the front
  brim outer_only 5 mm     the pot stands on six narrow skirt arcs and a ring, 92 mm tall
  enable_support 0         every part is designed to print without supports
  sparse_infill 15%        Bambu default kept explicit; the parts are almost all wall
"""
import json
import shutil
import uuid
import zipfile
from pathlib import Path

PROFILES = Path("/Applications/BambuStudio.app/Contents/Resources/profiles/BBL")
PRINTER = "Bambu Lab A1 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL A1"
FILAMENT = "Generic PLA @BBL A1"
STUDIO_VERSION = "02.09.01.70"


def resolve_profile(kind: str, name: str) -> dict:
    """Flattens the `inherits` chain of a Bambu profile."""
    p = PROFILES / kind / f"{name}.json"
    if not p.exists():
        return {}
    d = json.loads(p.read_text())
    base = resolve_profile(kind, d["inherits"]) if d.get("inherits") else {}
    base.update({k: v for k, v in d.items()
                 if k not in ("inherits", "from", "name", "instantiation")})
    return base


PROCESS_OVERRIDES = {
    "wall_loops": "5",
    "top_shell_layers": "5",
    "bottom_shell_layers": "8",
    "seam_position": "back",
    "enable_support": "0",
    "sparse_infill_density": "15%",
    "brim_type": "outer_only",
    "brim_width": "5",
}


FILAMENT_OVERRIDES = {              # owner's request, 2026-11-26: hotter bed for adhesion
    "textured_plate_temp": ["75"],
    "textured_plate_temp_initial_layer": ["75"],
}


def project_settings() -> dict:
    """Full A1 profile plus the changes this pot needs.

    Bambu Studio keeps a changed value only when its key is listed in
    `different_settings_to_system` ([process keys, filament keys, printer keys], each ';'-joined);
    anything not listed is reset to the system preset when the project is opened.
    """
    cfg = {}
    cfg.update(resolve_profile("machine", PRINTER))
    process = resolve_profile("process", PROCESS)
    cfg.update(process)
    cfg.update(resolve_profile("filament", FILAMENT))
    changed = sorted(k for k, v in PROCESS_OVERRIDES.items() if process.get(k) != v)
    cfg.update({
        "from": "project", "name": "project_settings", "version": STUDIO_VERSION,
        "printer_settings_id": PRINTER,
        "print_settings_id": PROCESS,
        "filament_settings_id": [FILAMENT],
        "printer_model": "Bambu Lab A1",
        "printer_variant": "0.4",
        "nozzle_diameter": ["0.4"],
        "filament_type": ["PLA"],
        "filament_ids": [cfg.get("filament_id", "GFL99")],
        "curr_bed_type": "Textured PEI Plate",
        "different_settings_to_system": [";".join(changed), ";".join(sorted(FILAMENT_OVERRIDES)), ""],
    })
    cfg.update(PROCESS_OVERRIDES)
    cfg.update(FILAMENT_OVERRIDES)
    return cfg


def mesh_xml(mesh, oid: int) -> str:
    v = "".join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>'
                for x, y, z in mesh.vertices)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>'
                for a, b, c in mesh.faces)
    return (f'<object id="{oid}" type="model"><mesh>'
            f'<vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>')


def write_3mf(path: Path, out_dir: Path, objects, items, obj_cfg,
              plate_cfg, slice_info, title: str):
    """Writes a 3MF with N plates from the XML blocks already assembled."""
    stage = out_dir / "_stage"
    if stage.exists():
        shutil.rmtree(stage)
    for d in ("3D", "Metadata", "_rels"):
        (stage / d).mkdir(parents=True, exist_ok=True)
    (stage / "3D" / "3dmodel.model").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06">\n'
        f'<metadata name="Application">BambuStudio-{STUDIO_VERSION}</metadata>\n'
        f'<metadata name="Title">{title}</metadata>\n'
        f'<resources>{"".join(objects)}</resources>\n'
        f'<build p:UUID="{uuid.uuid4()}">{"".join(items)}</build>\n</model>\n')
    (stage / "Metadata" / "model_settings.config").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'
        + "\n".join(obj_cfg) + "\n" + plate_cfg + "\n</config>\n")
    (stage / "Metadata" / "project_settings.config").write_text(
        json.dumps(project_settings(), indent=4))
    (stage / "Metadata" / "slice_info.config").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n  <header>\n'
        '    <header_item key="X-BBL-Client-Type" value="slicer"/>\n'
        '  </header>\n' + slice_info + '\n</config>\n')
    (stage / "_rels" / ".rels").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '<Relationship Target="/3D/3dmodel.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        '</Relationships>\n')
    (stage / "[Content_Types].xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        '</Types>\n')
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(stage.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(stage).as_posix())
    shutil.rmtree(stage)
