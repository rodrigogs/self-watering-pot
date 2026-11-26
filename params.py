"""Every dimension of the self-watering pot, in millimetres and degrees.

See docs/2026-11-26-self-watering-pot-design.md for what each value means and why.
Derived values are functions, so a test can monkeypatch a base value and every
mating surface follows.
"""

# Pot
WALL = 1.7
R_SKIRT = 30.5
Z_SHOULDER = 26.4
R_RIM = 36.5
POT_H = 92.0
FLANGE_R = 34.7
FLANGE_LIP = 0.8
BAND_T = 3.2
BAND_H = 10.0
R_FOOT = 13.0
Z_FUNNEL0 = 18.0
FUNNEL_DEG = 50.0
FOOT_FLOOR = 1.2
EDGE_CHAMFER = 0.6
SOIL_MARGIN = 8.0

# Decorative flutes on the outer wall (FLUTES = 0 turns them off). Each flute is a rod lying on the
# tapered wall, buried in the flange roof below and in the band chamfer above, so neither end overhangs.
FLUTES = 0
FLUTE_R = 1.2
FLUTE_PROUD = 0.9
FLUTE_Z0 = 34.0
FLUTE_Z1 = 80.0
FLUTE_START = 5.0

# Faceted, twisted outside shared by pot and saucer ("gem"). Heights are assembly z (saucer frame).
FACETS = 8
FACET_A0 = 35.0          # apothem at the bottom of the saucer
FACET_A1 = 39.7          # apothem at the pot rim (equals the rim band radius, so sockets sit on flat faces)
FACET_TWIST = 60.0       # degrees of rotation from bottom to rim
FACET_PHASE = 30.0       # puts face centres on the socket angles at the rim
SKIN = 1.3               # thickness of the faceted outer skin of the pot
R_REVOLVE_OUT = 44.0     # round stock radius before it is trimmed to the facets
FACET_Z_STRAIGHT = 75.6  # above this assembly height the faces stop twisting, so sockets sit on flat faces
WAIST_R = 34.9           # crest of the saucer rim: the round waist between the two faceted bodies

# Fill channel hidden inside one corner of the faceted body (the corner that ends at FILL_CORNER_DEG at the rim)
FILL_R = 2.25            # bore radius
FILL_FACE_WALL = 1.05    # plastic left between the bore and the two faces of the corner
FILL_CORNER = 0          # which corner
FILL_Z_BEND = 46.0       # below this pot height the bore leaves the corner and heads for the reservoir
FILL_EXIT = (27.0, 33.0) # (radius, pot z) where it ends, under the funnel
MAX_BEAD = 0.6           # bead inside the saucer that marks the maximum water level

# Saucer
T_FLOOR = 1.6
R_SI = 32.4
SAUCER_WALL = 2.1
Z_WATER = 16.0
SPOUT_W = 18.0
SPOUT_D = 11.0
MAX_STEP = 1.2

# Twist lock
LUG_ARC = 24.0
TAB_ARC = 40.0
STOP_ARC = 5.0
TAB_START = 25.0
H_TAB = 24.0
H_RIM = 26.0
LUG_TIP = 0.6
LUG_EMBED = 0.2
CLEAR_RADIAL = 0.25
CLEAR_LUG = 0.30
CLEAR_AXIAL = 0.35
DETENT_BITE = 0.2

# Rim accessory sockets
N_SOCKETS = 4
SOCKET_MOUTH = 5.0
SOCKET_BASE = 8.0
SOCKET_DEPTH = 2.6
SOCKET_LEN = 9.0
SOCKET_OVERSHOOT = 0.5
ACC_CLEAR = 0.20

# Angles (counter-clockwise from +X, seen from above)
FOOT_SLOT_ANGLES = [36.0 * k for k in range(10)]
WINDOW_ANGLES = [30.0 + 60.0 * k for k in range(6)]
VENT_ANGLES = [60.0 * k for k in range(6)]
SOCKET_ANGLES = [90.0 * k for k in range(4)]
LUG_STARTS = [30.5, 150.5, 270.5]
TAB_STARTS = [25.0, 145.0, 265.0]
DETENT_CENTERS = [57.7, 177.7, 297.7]
RIB_ANGLES = [5.0 + 60.0 * k for k in range(6)]
SPOUT_DEG = 90.0
NAME_DEG = 270.0
LOCK_DEG = 0.0
ENTRY_DEG = 62.5


def taper_k() -> float:
    return (R_RIM - R_SKIRT) / (POT_H - Z_SHOULDER)


def r_band() -> float:
    return R_RIM + BAND_T


def r_so() -> float:
    return R_SI + SAUCER_WALL


def r_tab() -> float:
    return R_SKIRT + CLEAR_RADIAL


def r_lug() -> float:
    return R_SI - CLEAR_LUG


def r_out(z: float) -> float:
    return R_SKIRT if z <= Z_SHOULDER else R_SKIRT + taper_k() * (z - Z_SHOULDER)


def r_in(z: float) -> float:
    return r_out(z) - WALL
