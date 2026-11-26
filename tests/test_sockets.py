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
