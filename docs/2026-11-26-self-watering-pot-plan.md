# Self-Watering Pot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the parametric two-part self-watering pot (pot + twist-lock reservoir saucer), its rim accessories, fit coupons and Bambu Studio projects, ready to print on a Bambu Lab A1.

**Architecture:** One `params.py` holds every dimension. CadQuery modules build each part in its print frame from an (r, z) profile plus polar features. Tests pin the geometry with point probes ("material or air at r, angle, z") and with overlap volumes of the assembled parts. `build.py` exports STEP/STL, `make_project.py` writes Bambu 3MF projects, and the named variant is made in Bambu Studio itself so the text stays editable.

**Tech Stack:** Python 3.11, CadQuery 2.8.0, trimesh 5.0.0, numpy, matplotlib, pytest. Bambu Studio 2.9.1 (GUI, driven with computer use) for the live check.

**Spec:** `docs/2026-11-26-self-watering-pot-design.md` (same folder). Read it first: every number below comes from it.

## Global Constraints

- Project root: `~/cad/self-watering-pot`. Other folders in `~/cad` are read-only references.
- Interpreter: `PY=~/cad/kabum-mop/.venv/bin/python`. Install nothing, download nothing.
- The first `import cadquery` after the Mac has been idle can take 2 to 3 minutes (endpoint security scans the native libraries). Run the first command of a session with a 300 s timeout; later runs take seconds.
- Where a listed profile vertex and a parameter formula differ by rounding, the formula wins.
- Units: millimetres and degrees. Angles are counter-clockwise seen from above, 0 on +X. A point `(r, deg, z)` is `(r cos, r sin, z)`.
- Frames: every part is built in its print frame, z = 0 on the bed. In the assembly the pot sits at z = `T_FLOOR` in the saucer's frame. `h` means height above the saucer floor top (saucer z = h + 1.6, pot z = h).
- Every module does `import params as P` and reads `P.NAME` inside functions, never at import time, so a test can monkeypatch a parameter.
- No supports: no downward-facing face flatter than 44 degrees from horizontal, except bridges 1.6 wide.
- Code, comments, docs and commit messages in English. Commits carry no Co-Authored-By line and no AI attribution.
- Run only the test files a task touches while working on it; run the whole suite once at the end of each task.
- Bambu Studio: never touch, close or save the window that holds the owner's project `fast_flower_pot_70_mm_48min(2)`. Never send a print job. If any dialog asks to save or discard that project, stop and ask.

## Review Focus

- **A clearance is edited after the coupon print** (`CLEAR_AXIAL`, `CLEAR_LUG`, `CLEAR_RADIAL`, `DETENT_BITE`, `ACC_CLEAR`): every mating surface must follow, with no hard-coded copy left behind. Tests in Tasks 2, 4, 5 and 7.
- **The reservoir is nearly empty:** water must still reach the soil, so the foot slots must be open down to the bed. Test in Task 2.
- **The reservoir is overfilled:** water must leave through the spout before it reaches the gap under the flange. Test in Task 4.
- **The pot is locked in any of its three orientations, and a key goes in any of the six sockets:** all must fit, not only the one drawn first. Tests in Tasks 5 and 7.
- **The named project is reopened later to change the name:** the text must still be editable in Studio 2.9.1, or the README must say exactly how to re-add it. Live step in Task 10.

---

### Task 1: Scaffold, parameters and geometry helpers

**Files:**
- Create: `params.py`, `geo.py`, `pytest.ini`, `.gitignore`, `tests/conftest.py`, `tests/test_geo.py`

**Interfaces:**
- Produces, in `params.py`: every name in the spec's parameter table with its value, plus `H_TAB = 24.0`, `H_RIM = 26.0`, `LUG_TIP = 0.6`, `LUG_EMBED = 0.2`, `SOCKET_OVERSHOOT = 0.5`, and these angle lists and constants: `FOOT_SLOT_ANGLES` (36k, 10 values), `WINDOW_ANGLES` (30 + 60k), `VENT_ANGLES` (60k), `SOCKET_ANGLES` (30 + 60k), `LUG_STARTS = [30.5, 150.5, 270.5]`, `TAB_STARTS = [25.0, 145.0, 265.0]`, `DETENT_CENTERS = [57.7, 177.7, 297.7]`, `RIB_ANGLES` (5 + 60k), `SPOUT_DEG = 90.0`, `NAME_DEG = 270.0`, `LOCK_DEG = 0.0`, `ENTRY_DEG = 62.5`. Derived values are functions so they follow a monkeypatch: `taper_k()`, `r_band()`, `r_so()`, `r_tab()`, `r_lug()`, `r_out(z)`, `r_in(z)`.
- Produces, in `geo.py`:
  - `cyl(r: float, deg: float, z: float) -> cq.Vector`
  - `revolve_profile(points: list[tuple[float, float]]) -> cq.Workplane`: full revolve about Z of a closed (r, z) polygon
  - `arc_solid(points, start_deg: float, sweep_deg: float) -> cq.Workplane`: the same revolve limited to `[start_deg, start_deg + sweep_deg]`
  - `radial_box(r0, r1, width, z0, z1, deg) -> cq.Workplane`: box from radius `r0` to `r1`, `width` across, centred on `deg`
  - `prism_uv(points_uv, z0, z1, deg) -> cq.Workplane`: extrusion in z of a polygon given as (u, v), `v` the distance from the axis along `deg`, `u` tangential counter-clockwise
  - `prism_uz(points_uz, r0, r1, deg) -> cq.Workplane`: extrusion along the radius, from `r0` to `r1`, of a polygon given as (u, z)
  - `has_material(wp: cq.Workplane, r: float, deg: float, z: float) -> bool`
  - `overlap_mm3(a: cq.Workplane, b: cq.Workplane) -> float`: volume of the intersection, 0.0 if none
  - `one_solid(wp: cq.Workplane) -> bool`: exactly one solid, and it is valid
- Produces, in `tests/conftest.py`: session-scoped fixtures `pot` and `saucer` that call `pot.make_pot()` and `saucer.make_saucer()` once. They import those modules inside the fixture body, because the modules only exist from Tasks 2 and 4 on.

- [ ] **Step 1: Create the repo and config.** `git init` in the project root. `pytest.ini` sets `pythonpath = .` and `testpaths = tests`. `.gitignore` lists `out/`, `__pycache__/`, `.pytest_cache/`.

- [ ] **Step 2: Write the failing tests** in `tests/test_geo.py`:

```python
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
```

- [ ] **Step 3: Run and see them fail.** `$PY -m pytest tests/test_geo.py -q` (300 s timeout). Expected: import errors.

- [ ] **Step 4: Implement `params.py` and `geo.py`** to the interfaces above. `has_material` uses the solid's `isInside`. The revolve uses the XZ workplane with the local Y axis as the axis of revolution; the arc test decides the sweep direction.

- [ ] **Step 5: Run and see them pass.** `$PY -m pytest tests/test_geo.py -q`. Expected: 6 passed.

- [ ] **Step 6: Commit.** `git add -A && git commit -m "Add parameters and geometry helpers"`

---

### Task 2: Pot body with foot, funnel, skirt, lugs and rim band

**Files:**
- Create: `pot.py`, `tests/test_pot.py`

**Interfaces:**
- Consumes: `params`, `geo` (Task 1).
- Produces: `pot_profile() -> list[tuple[float, float]]` (the spec's pot polygon with the two bottom chamfers, 23 points), `lug_profile() -> list[tuple[float, float]]`, `make_pot() -> cq.Workplane` (one solid, print frame; rim sockets are added in Task 3).

- [ ] **Step 1: Write the failing tests** in `tests/test_pot.py`. Probes are `(r, deg, z, material)`:

```python
import params as P
import pot as pot_mod
from geo import has_material, one_solid

AXISYMMETRIC = [  # at 12 degrees, clear of every polar feature
    (5.0, 12, 0.6, True), (12.2, 12, 10.0, True), (5.0, 12, 10.0, False), (20.0, 12, 10.0, False),
    (29.6, 12, 10.0, True), (20.0, 12, 27.5, True), (20.0, 12, 24.5, False), (20.0, 12, 31.0, False),
    (33.0, 12, 29.5, True), (33.0, 12, 27.5, False), (31.2, 12, 60.0, False), (32.6, 12, 60.0, True),
    (38.5, 12, 87.0, True), (38.5, 12, 80.0, False), (30.0, 12, 87.0, False), (35.6, 12, 87.0, True),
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
    for expected in [(29.871, 38.106), (31.372, 35.928), (35.171, 77.471), (30.142, 41.074), (11.3, 18.619)]:
        assert any(abs(r - expected[0]) < 0.01 and abs(z - expected[1]) < 0.01 for r, z in pts), expected

def test_pot_is_one_valid_solid(pot):
    assert one_solid(pot)
    assert 49.0 < pot.val().Volume() / 1000 < 56.5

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
```

- [ ] **Step 2: Run and see them fail.** `$PY -m pytest tests/test_pot.py -q`

- [ ] **Step 3: Implement `pot.py`.** `pot_profile()` solves the five starred junctions from the parameters (line and line intersections; no hard-coded junction numbers). `make_pot()` revolves the profile, cuts the foot slots (`radial_box`, r 11.0 to 15.0, z 0 to 14.0, width 1.6), the windows (`prism_uz` with the pentagon (-5, 0) (5, 0) (5, 13) (0, 18) (-5, 13), r 27 to 32), the vents (`radial_box`, r 22 to 26, width 1.5, z 20 to 45), then unions the three lugs (`arc_solid(lug_profile(), start, P.LUG_ARC)`).

- [ ] **Step 4: Run and see them pass.** `$PY -m pytest tests/test_pot.py -q`. Expected: 8 passed.

- [ ] **Step 5: Commit.** `git commit -am "Add pot body"` (after `git add`).

---

### Task 3: Rim accessory sockets

**Files:**
- Modify: `pot.py`
- Create: `accessories.py` (socket and key outlines only), `tests/test_sockets.py`

**Interfaces:**
- Produces, in `accessories.py`: `socket_outline() -> list[tuple[float, float]]` (the spec's socket polygon in (u, v), extended to `v = r_band() + SOCKET_OVERSHOOT`), `key_outline() -> list[tuple[float, float]]` (the spec's key polygon, derived from `socket_outline` and `ACC_CLEAR`).
- Changes: `make_pot()` now cuts `socket_outline()` at every angle in `P.SOCKET_ANGLES`, from z = `POT_H - SOCKET_LEN` to above the rim.

- [ ] **Step 1: Write the failing tests** in `tests/test_sockets.py`:

```python
import params as P
from accessories import key_outline, socket_outline
from geo import has_material, one_solid

SOCKETS = [(38.4, 30, 87.0, False), (38.4, 60, 87.0, True), (38.4, 30, 82.5, True), (36.0, 30, 87.0, True),
           (37.64, 34.88, 87.0, False),   # dovetail undercut: air
           (39.43, 34.66, 87.0, True)]    # dovetail lip: material

def test_outlines():
    s, k = socket_outline(), key_outline()
    assert [round(u, 2) for u, v in s] == [-4.0, 4.0, 2.21, -2.21]
    assert [round(v, 2) for u, v in s] == [37.1, 37.1, 40.2, 40.2]
    assert [round(u, 2) for u, v in k] == [-3.65, 3.65, 2.27, -2.27]
    assert [round(v, 2) for u, v in k] == [37.3, 37.3, 39.7, 39.7]

def test_every_socket_is_cut(pot):
    assert one_solid(pot)
    for a in P.SOCKET_ANGLES:
        shift = a - 30
        wrong = [p for p in SOCKETS if has_material(pot, p[0], p[1] + shift, p[2]) != p[3]]
        assert not wrong, (a, wrong)
```

- [ ] **Step 2: Run and see them fail.** `$PY -m pytest tests/test_sockets.py -q`
- [ ] **Step 3: Implement** the two outlines and the socket cuts (`prism_uv`).
- [ ] **Step 4: Run and see them pass,** then the whole suite: `$PY -m pytest -q`.
- [ ] **Step 5: Commit.** `git add -A && git commit -m "Add rim accessory sockets"`

---

### Task 4: Saucer with tabs, stops, detents, centering ribs and fill spout

**Files:**
- Create: `saucer.py`, `tests/test_saucer.py`

**Interfaces:**
- Produces: `saucer_profile() -> list[tuple[float, float]]`, `tab_profile()`, `stop_profile()` (both as (r, z) in the saucer print frame), `saucer_void(h_max: float) -> cq.Workplane` (the space inside the saucer from the floor top up to `h_max`: the `R_SI` cylinder plus the spout pocket with its MAX ledge, ignoring ribs), `make_saucer() -> cq.Workplane`.

- [ ] **Step 1: Write the failing tests** in `tests/test_saucer.py` (z values are saucer print frame, so h + 1.6):

```python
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
    # 0.5 above the spout top there is no spout wall, while the main wall still stands
    assert not has_material(saucer, 44.6, 90, 1.6 + 26.5)
    assert has_material(saucer, 33.5, 15, 1.6 + 27.0)

def test_void_volume():
    assert 54.0 < saucer_mod.saucer_void(P.Z_WATER).val().Volume() / 1000 < 56.5

def test_no_detent_when_height_is_zero(monkeypatch):
    monkeypatch.setattr(P, "DETENT_BITE", 0.0)
    assert not has_material(saucer_mod.make_saucer(), 32.1, 57.7, 12.0)

def test_tab_follows_the_radial_clearance(monkeypatch, saucer):
    assert has_material(saucer, 30.9, 45, 1.6 + 25.0)
    monkeypatch.setattr(P, "CLEAR_RADIAL", 0.5)
    assert not has_material(saucer_mod.make_saucer(), 30.9, 45, 1.6 + 25.0)
```

- [ ] **Step 2: Run and see them fail.** `$PY -m pytest tests/test_saucer.py -q`

- [ ] **Step 3: Implement `saucer.py`** in this order: revolve the base; union the spout body (outer outline, z 0 to 1.6 + 26.0); cut `saucer_void` (tall enough to clear the spout top) so the pocket opens into the saucer; then union tabs, stops, detent ribs (`prism_uv` triangle, wall embed 0.2, apex at `r_lug() - DETENT_BITE`, h 0 to `H_TAB - (R_SI - r_tab())`, skipped when `DETENT_BITE <= 0`) and centering ribs (`radial_box`, r `r_tab()` to `R_SI + 0.2`, h 0 to 18.0, 1.2 chamfer on the top inner edge). The spout outlines are drawn in XY along +Y: pocket half-width 9, straight from y 28.0 to the centre of its end semicircle at y `R_SI + SPOUT_D - 9` (below the ledge that centre is `MAX_STEP` nearer the axis), outer outline the same shape grown by `SAUCER_WALL`.

- [ ] **Step 4: Run and see them pass.** Expected: 11 passed. Then `$PY -m pytest -q`.
- [ ] **Step 5: Commit.** `git add -A && git commit -m "Add reservoir saucer"`

---

### Task 5: Assembly behaviour: lock, path, volumes

**Files:**
- Create: `assembly.py`, `tests/test_assembly.py`

**Interfaces:**
- Consumes: `make_pot`, `make_saucer`, `saucer_void`, `overlap_mm3`.
- Produces: `place_pot(pot, deg: float | None = None, lift: float = 0.0) -> cq.Workplane` (`None` means `P.LOCK_DEG`, read inside the function) (rotate about Z by `deg`, then raise by `T_FLOOR + lift`), `free_water_ml(pot, saucer, h: float | None = None) -> float` (`saucer_void(h)` minus the saucer, minus the placed pot, minus the soil core inside the foot; `h` defaults to `Z_WATER`), `soil_ml() -> float` (revolve of the soil cavity up to `POT_H - SOIL_MARGIN`).

- [ ] **Step 1: Write the failing tests** in `tests/test_assembly.py`:

```python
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
    assert max(sweep) < 2.0          # nothing but the detent sliver (about 0.25 mm3, from 27.5 to 2.5 degrees) is in the way
    # halfway through the twist a lug tip and a detent rib occupy the same point: the 0.2 interference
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
```

- [ ] **Step 2: Run and see them fail.** `$PY -m pytest tests/test_assembly.py -q`
- [ ] **Step 3: Implement `assembly.py`.**
- [ ] **Step 4: Run and see them pass.** Expected: 8 passed. A failure here usually means a sign or angle error in Task 2 or 4, not in `assembly.py`: fix it where it lives and keep those tasks' tests green. Then `$PY -m pytest -q`.
- [ ] **Step 5: Commit.** `git add -A && git commit -m "Add assembly checks for the twist lock and reservoir"`

---

### Task 6: Printability checks, export and section drawing

**Files:**
- Create: `printcheck.py`, `build.py`, `tests/test_printcheck.py`

**Interfaces:**
- Produces, in `printcheck.py`: `to_mesh(wp: cq.Workplane) -> trimesh.Trimesh` (tessellate with linear tolerance 0.01 and angular tolerance 0.1), `overhang_area_mm2(mesh, min_deg: float = 44.0, bed_eps: float = 0.05) -> float` (total area of faces whose normal points down more steeply than `min_deg` allows, that is `normal_z < -cos(min_deg)`, ignoring faces whose centroid is within `bed_eps` of the lowest z).
- Produces, in `build.py`: `parts() -> dict[str, cq.Workplane]`, every printable part in print orientation (for now `pot` and `saucer`; Tasks 7 and 8 add theirs), and a `main()` that writes `out/<name>.step`, `out/<name>.stl` and `docs/section.png`.

- [ ] **Step 1: Write the failing tests** in `tests/test_printcheck.py`:

```python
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
    limits = {"pot": 45.0}          # ten 1.6 mm bridges over the foot slots
    for name, part in parts().items():
        mesh = to_mesh(part)
        assert mesh.is_watertight and len(mesh.split()) == 1, name
        assert overhang_area_mm2(mesh) <= limits.get(name, 1.0), name
        assert mesh.bounds[0][2] > -0.01 and max(mesh.extents[:2]) < 250, name
```

- [ ] **Step 2: Run and see them fail.** `$PY -m pytest tests/test_printcheck.py -q`
- [ ] **Step 3: Implement `printcheck.py` and `build.py`.** `to_mesh` merges duplicate vertices, otherwise a tessellated solid does not report as watertight. The section drawing cuts the assembled meshes (pot placed with `place_pot`) with the plane x = 0, which passes through the spout and the front, and draws both outlines with matplotlib, with a line at `Z_WATER`.
- [ ] **Step 4: Run and see them pass,** then `$PY build.py` and `$PY -m pytest -q`.
- [ ] **Step 5: Look at the drawing.** Read `docs/section.png` and check by eye: the foot stands on the saucer floor, the lug sits under a tab, the flange covers the saucer rim, the spout pocket opens into the reservoir. Anything that looks wrong is a bug to fix before going on.
- [ ] **Step 6: Commit.** `git add -A && git commit -m "Add printability checks, export and section drawing"`

---

### Task 7: Starter accessories

**Files:**
- Modify: `accessories.py`, `build.py`
- Create: `tests/test_accessories.py`

**Interfaces:**
- Consumes: `key_outline()` (Task 3).
- Produces: `make_key_blank()`, `make_label_plate()`, `make_stake_holder()`, `make_tube_clip()`, each `-> cq.Workplane` in the **use frame**: the pot's frame with the socket at 0 degrees, so the key spans z `POT_H - SOCKET_LEN + 0.4` to `POT_H`. Also `at_socket(part, deg: float) -> cq.Workplane` (rotate about Z), `to_print(part, orientation: str) -> cq.Workplane` with `orientation` `"back"` (outer face on the bed) or `"flipped"` (rim-top plate on the bed), and `ACCESSORIES: dict[str, tuple[Callable, str]]` mapping the four names to maker and orientation. `build.parts()` adds the four, in print orientation.
- Dimensions (use frame, `v` radial): key as `key_outline()`; a neck of the key's mouth width joins it to anything in front of the band at `v >= 40.0`. `key_blank`: tab `u` -6 to 6, `v` 40.0 to 41.6, z 82 to 94. `label_plate`: sign `u` -20 to 20, `v` 40.0 to 41.6, z 80 to 102. `stake_holder`: plate 12 wide, 2.0 thick on the rim top (z 92 to 94) from the sleeve to `v` 39.7; sleeve centred at `v` 28.0, inner diameter 6.4, outer 10.4, z 84 to 94, hole through the plate. `tube_clip`: as `stake_holder` with the sleeve at `v` 28.5, inner 6.2, outer 9.6, z 86 to 94, and a 4.6 wide slot through the sleeve wall and the plate on the side facing the pot axis, so a tube snaps in sideways. Both sleeves must stay clear of the pot's inner wall, which is at radius 34.07 at z 84.

- [ ] **Step 1: Write the failing tests** in `tests/test_accessories.py`:

```python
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
            assert overlap_mm3(pot, moved(part, a, lift=0.02)) < 0.01, (name, a)   # 0.02 avoids coplanar faces
        assert overlap_mm3(pot, moved(part, 30, radial=1.0)) > 0.3, name   # dovetail holds it
        assert overlap_mm3(pot, moved(part, 30, lift=12.0)) < 0.01, name   # slides out upward

def test_each_accessory_prints_without_supports():
    for name, (make, orientation) in ACCESSORIES.items():
        mesh = to_mesh(to_print(make(), orientation))
        assert mesh.is_watertight and abs(mesh.bounds[0][2]) < 0.01, name
        assert overhang_area_mm2(mesh) <= 1.0, name

def test_key_sits_in_the_socket():
    key = at_socket(ACCESSORIES["key_blank"][0](), 30)
    assert has_material(key, 38.4, 30, 87.0) and not has_material(key, 38.4, 30, 83.2)

def test_stake_and_tube_openings():
    stake = at_socket(ACCESSORIES["stake_holder"][0](), 30)
    assert not has_material(stake, 28.0, 30, 88.0) and has_material(stake, 32.2, 30, 88.0)
    assert has_material(stake, 35.0, 30, 93.0)
    tube = at_socket(ACCESSORIES["tube_clip"][0](), 30)
    assert not has_material(tube, 28.5, 30, 89.0)      # bore
    assert not has_material(tube, 24.5, 30, 89.0)      # snap-in slot through the sleeve wall
    assert not has_material(tube, 24.5, 30, 93.0)      # and through the plate
    assert has_material(tube, 32.4, 30, 89.0)          # sleeve wall on the outer side

def test_key_follows_the_accessory_clearance(monkeypatch, pot):
    monkeypatch.setattr(P, "ACC_CLEAR", -0.1)   # an oversized key must collide
    assert overlap_mm3(pot, at_socket(ACCESSORIES["key_blank"][0](), 30)) > 0.3
```

- [ ] **Step 2: Run and see them fail.** `$PY -m pytest tests/test_accessories.py -q`
- [ ] **Step 3: Implement** the four makers on a shared private helper that builds key plus neck, then `at_socket`, `to_print`, `ACCESSORIES`, and extend `build.parts()`.
- [ ] **Step 4: Run and see them pass.** Expected: 5 passed. Then `$PY -m pytest -q` (the printability test now covers the accessories too).
- [ ] **Step 5: Commit.** `git add -A && git commit -m "Add starter rim accessories"`

---

### Task 8: Fit coupons

**Files:**
- Create: `coupons.py`, `tests/test_coupons.py`
- Modify: `build.py`

**Interfaces:**
- Produces: `make_bayonet_coupons(pot, saucer) -> tuple[cq.Workplane, cq.Workplane]`: the pot's skirt ring (r 27 to 34, h 18.5 to `Z_SHOULDER`) and the saucer's ring (r 29 to 36, h 18.5 to the top, that is saucer z from `18.5 + T_FLOOR`), each moved down so its cut face is at z = 0 and nothing else changed, so that two rings standing on a table reproduce the assembly. `make_socket_coupon(pot) -> cq.Workplane`: the pot's rim between 0 and 60 degrees from z 77.0 up, moved down by 77.0. `build.parts()` adds `coupon_pot_ring`, `coupon_saucer_ring`, `coupon_socket`.

- [ ] **Step 1: Write the failing tests** in `tests/test_coupons.py`:

```python
import params as P
from accessories import ACCESSORIES, at_socket
from coupons import make_bayonet_coupons, make_socket_coupon
from geo import one_solid, overlap_mm3
from printcheck import overhang_area_mm2, to_mesh

def turned(part, deg, lift=0.0):
    return part.rotate((0, 0, 0), (0, 0, 1), deg).translate((0, 0, lift))

def test_lock_coupons_reproduce_the_lock(pot, saucer):
    ring, base = make_bayonet_coupons(pot, saucer)
    assert one_solid(ring) and one_solid(base)
    assert abs(to_mesh(ring).extents[2] - (P.Z_SHOULDER - 18.5)) < 0.01
    assert overlap_mm3(turned(ring, P.LOCK_DEG, 0.02), base) < 0.01
    assert overlap_mm3(turned(ring, P.LOCK_DEG, 0.8), base) > 1.0
    assert overlap_mm3(turned(ring, P.ENTRY_DEG, 10.0), base) < 0.01
    for part in (ring, base):
        mesh = to_mesh(part)
        assert abs(mesh.bounds[0][2]) < 0.01 and overhang_area_mm2(mesh) <= 1.0

def test_socket_coupon_takes_the_key(pot):
    coupon = make_socket_coupon(pot)
    assert one_solid(coupon) and overhang_area_mm2(to_mesh(coupon)) <= 1.0
    key = at_socket(ACCESSORIES["key_blank"][0](), 30).translate((0, 0, -77.0))
    assert overlap_mm3(coupon, key) < 0.01
    assert overlap_mm3(coupon, key.translate((0.866, 0.5, 0))) > 0.3
```

- [ ] **Step 2: Run and see them fail.** `$PY -m pytest tests/test_coupons.py -q`
- [ ] **Step 3: Implement `coupons.py`** by intersecting the finished parts with a tube or a wedge, and extend `build.parts()`.
- [ ] **Step 4: Run and see them pass,** then `$PY -m pytest -q` and `$PY build.py`.
- [ ] **Step 5: Commit.** `git add -A && git commit -m "Add fit coupons for the lock and the rim socket"`

---

### Task 9: Bambu Studio projects

**Files:**
- Create: `bambu.py`, `make_project.py`, `tests/test_project.py`

**Interfaces:**
- Consumes: `build.parts()`, `printcheck.to_mesh`.
- Produces, in `bambu.py`: `resolve_profile(kind, name) -> dict`, `project_settings() -> dict`, `mesh_xml(mesh, oid) -> str`, `write_3mf(...)`: start from a copy of `~/cad/mini-retifica/bambu.py`, keep its three helpers, and rewrite `project_settings()` and the module docstring for this project.
- Produces, in `make_project.py`: `write_project(path: Path, title: str, plates: list[list[str]]) -> None` (each inner list names parts from `build.parts()` laid out on one plate) and a `main()` that writes `out/self-watering-pot.3mf` with three plates, one per print: `[["pot"], ["saucer"], ["key_blank", "label_plate", "stake_holder", "tube_clip"]]` (the owner asked for separate plates) and `out/fit-coupons.3mf` with `[["coupon_pot_ring", "coupon_saucer_ring", "coupon_socket", "key_blank"]]`.
- Settings: printer `Bambu Lab A1 0.4 nozzle`, process `0.20mm Standard @BBL A1`, filament `Generic PLA @BBL A1`, flattened with `resolve_profile`, then only these overrides: `wall_loops` "5", `top_shell_layers` "5", `bottom_shell_layers` "5", `enable_support` "0", `sparse_infill_density` "15%", `brim_type` "auto_brim", `curr_bed_type` "Textured PEI Plate", plus the identity keys the reference file sets (`from`, `name`, `version`, the three `*_settings_id`, `printer_model`, `printer_variant`, `nozzle_diameter`, `filament_type`). `version` and the model's `Application` metadata name the installed Studio, `02.09.01.70`. Do not carry over the reference project's bed, nozzle, fan or speed overrides, its title, or its `filament_ids` (take that from the flattened Generic PLA profile). Unlike the reference, object names are the bare part names (`pot`, not `pot.stl`), a plate holds several objects, and `layout()` works in bed-local coordinates with the plate offset added when the items are written.

- [ ] **Step 1: Read the references.** `~/cad/mini-retifica/bambu.py` (whole file), `~/cad/mini-retifica/build_parts.py` lines 85 to 130 (how the object, item, object-config, plate and slice-info blocks are assembled and passed to `write_3mf`), and the multi-plate stride note at the top of `~/cad/snap-wall/make_project.py`.

- [ ] **Step 2: Write the failing tests** in `tests/test_project.py`:

```python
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
    assert (s["wall_loops"], s["top_shell_layers"], s["bottom_shell_layers"]) == ("5", "5", "5")
    assert s["enable_support"] == "0" and s["layer_height"] == "0.2"
    assert len(s) > 300   # the flattened profile chain, not just the overrides

def test_parts_on_a_plate_do_not_touch(tmp_path):
    layout = make_project.layout(["pot", "saucer"])   # name -> (x, y, half_x, half_y) on the bed
    (ax, ay, aw, ah), (bx, by, bw, bh) = layout["pot"], layout["saucer"]
    assert abs(ax - bx) >= aw + bw + 4 or abs(ay - by) >= ah + bh + 4
    for x, y, w, h in layout.values():
        assert 8 <= x - w and x + w <= 248 and 8 <= y - h and y + h <= 248
```

`layout(names: list[str]) -> dict[str, tuple[float, float, float, float]]` is part of `make_project.py`'s interface.

- [ ] **Step 3: Run and see them fail.** `$PY -m pytest tests/test_project.py -q`
- [ ] **Step 4: Implement `bambu.py` and `make_project.py`.**
- [ ] **Step 5: Run and see them pass,** then `$PY build.py && $PY make_project.py` and `$PY -m pytest -q`.
- [ ] **Step 6: Commit.** `git add -A && git commit -m "Add Bambu Studio project export"`

---

### Task 10: Live check in Bambu Studio, named variant, README

**Files:**
- Create: `README.md`, `out/self-watering-pot-named.3mf` (saved by Bambu Studio)

This task has no unit tests: its checks are what Bambu Studio shows. Load the `computer-use` skill first. Take a screenshot after every step that changes the window.

- [ ] **Step 1: Open the project in a new instance.** `open -n -a BambuStudio ~/cad/self-watering-pot/out/self-watering-pot.3mf`. Confirm from a screenshot that a second window opened with this project and three plates (pot, saucer, accessories), and that the owner's window is untouched. If Bambu Studio reuses the owner's window or asks about their project, stop and ask.
- [ ] **Step 2: Slice all three plates** ("Fatiar todas" in the slice button's menu). Pass means: no error, no warning about supports or floating regions, and the previews show the pot's funnel, lugs and rim band (plate 1) and the saucer's tabs (plate 2) printed without support material. Note time and grams for each plate.
- [ ] **Step 3: Add the name.** Back in "Preparar", select the saucer, open the Text tool (the "T" in the top toolbar), type `NOME`, and set: operation Part (embossed), size 9, thickness 0.8, embedded depth 0.2, a bold sans font, the mode that wraps the surface. Place it on the saucer's front (the side facing -Y, opposite the spout), centred in height. Slice plate 2 again and check that the letters print and nothing else changed.
- [ ] **Step 4: Save as the named variant** with File, "Salvar projeto como", to `~/cad/self-watering-pot/out/self-watering-pot-named.3mf` (in the file dialog, Cmd+Shift+G accepts a typed path). Close this instance's window only.
- [ ] **Step 5: Check the name is still editable.** Open the named file the same way as Step 1, select the text in the object list, open the Text tool, change `NOME` to `TESTE`, confirm the model updates, then close without saving. Record the result. If the text is no longer editable, the README's "Changing the name" section gives the Step 3 settings as the way to re-add it, and says so plainly.
- [ ] **Step 6: Open and slice `out/fit-coupons.3mf`** the same way. Pass as in Step 2. Note the time.
- [ ] **Step 7: Write `README.md`** with these sections: what it is and how the wicking works (three sentences, pointing to the design doc); files in `out/`; print settings and the measured time and grams; "Print the coupons first", with this table of what to change in `params.py` and the rebuild command (`$PY build.py && $PY make_project.py`):

| Symptom on the coupon | Change |
|---|---|
| Ring does not drop in, or will not turn | raise `CLEAR_LUG` and `CLEAR_RADIAL` by 0.05 |
| Turns but there is no click | raise `DETENT_BITE` by 0.05 |
| Click needs too much force | lower `DETENT_BITE` by 0.05 |
| Locked ring rattles up and down | lower `CLEAR_AXIAL` by 0.05 |
| Key does not enter the socket | raise `ACC_CLEAR` by 0.05 |
| Key falls out | lower `ACC_CLEAR` by 0.05 |

  then: assembling (drop in, twist clockwise seen from above until the click), filling (through the spout up to the step), a 24 hour water test of the saucer before use, PETG as the option for long-term wet use, "Changing the name" (the result of Step 5), the accessory interface (the key outline and the hook rule from the design doc), and how to run the tests.
- [ ] **Step 8: Final gate.** `$PY -m pytest -q`: every test passes. `git status` is clean apart from `out/`.
- [ ] **Step 9: Commit.** `git add -A && git commit -m "Add README with print, calibration and naming instructions"`
- [ ] **Step 10: Report** to the owner, in Portuguese: what was built, the paths of the three 3MF files, slice time and grams, the result of the name re-edit check, and that the next step is theirs: print `fit-coupons.3mf` and say how the lock and the key feel.
