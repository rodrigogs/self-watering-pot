import json, re, zipfile
import make_project


def load(tmp_path, plates):
    path = tmp_path / "t.3mf"
    make_project.write_project(path, "test", plates)
    z = zipfile.ZipFile(path)
    return z, z.read("3D/3dmodel.model").decode(), z.read("Metadata/model_settings.config").decode()


def test_package_layout_and_counts(tmp_path):
    z, model, cfg = load(tmp_path, [["pot", "saucer"], ["key_blank"]])
    assert {"3D/3dmodel.model", "Metadata/model_settings.config", "Metadata/project_settings.config",
            "Metadata/slice_info.config", "_rels/.rels", "[Content_Types].xml"} <= set(z.namelist())
    assert len(re.findall(r"<object ", model)) == 3 and len(re.findall(r"<item ", model)) == 3
    assert len(re.findall(r"<plate>", cfg)) == 2
    for name in ("pot", "saucer", "key_blank"):
        assert f'value="{name}"' in cfg


def test_print_settings(tmp_path):
    z, _, _ = load(tmp_path, [["saucer"]])
    s = json.loads(z.read("Metadata/project_settings.config"))
    assert s["printer_settings_id"] == "Bambu Lab A1 0.4 nozzle"
    assert s["print_settings_id"] == "0.20mm Standard @BBL A1"
    assert s["filament_settings_id"] == ["Generic PLA @BBL A1"]
    assert (s["wall_loops"], s["top_shell_layers"], s["bottom_shell_layers"]) == ("5", "5", "8")
    assert (s["seam_position"], s["brim_type"], s["brim_width"]) == ("back", "outer_only", "5")
    assert s["enable_support"] == "0" and s["layer_height"] == "0.2"
    assert len(s) > 300
    process_diff = s["different_settings_to_system"][0].split(";")
    for key in ("wall_loops", "bottom_shell_layers", "seam_position", "brim_type"):
        assert key in process_diff, key   # without this Bambu Studio resets the value on open


def test_parts_on_a_plate_do_not_touch(tmp_path):
    layout = make_project.layout(["pot", "saucer"])
    (ax, ay, aw, ah), (bx, by, bw, bh) = layout["pot"], layout["saucer"]
    assert abs(ax - bx) >= aw + bw + 4 or abs(ay - by) >= ah + bh + 4
    for x, y, w, h in layout.values():
        assert 8 <= x - w and x + w <= 248 and 8 <= y - h and y + h <= 248
