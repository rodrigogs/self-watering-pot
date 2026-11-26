"""Rim accessory interface: the dovetail socket cut into the rim band, and the key that fits it."""
import math

import params as P


def _half_width(v: float) -> float:
    v_back = P.r_band() - P.SOCKET_DEPTH
    slope = (P.SOCKET_BASE - P.SOCKET_MOUTH) / 2 / P.SOCKET_DEPTH
    return P.SOCKET_BASE / 2 - (v - v_back) * slope


def socket_outline() -> list[tuple[float, float]]:
    v_back, v_out = P.r_band() - P.SOCKET_DEPTH, P.r_band() + P.SOCKET_OVERSHOOT
    return [(-_half_width(v_back), v_back), (_half_width(v_back), v_back),
            (_half_width(v_out), v_out), (-_half_width(v_out), v_out)]


def key_outline() -> list[tuple[float, float]]:
    slope = (P.SOCKET_BASE - P.SOCKET_MOUTH) / 2 / P.SOCKET_DEPTH
    shift = P.ACC_CLEAR / math.cos(math.atan(slope))   # flank offset measured along u
    v_back, v_face = P.r_band() - P.SOCKET_DEPTH + P.ACC_CLEAR, P.r_band()
    return [(-(_half_width(v_back) - shift), v_back), (_half_width(v_back) - shift, v_back),
            (_half_width(v_face) - shift, v_face), (-(_half_width(v_face) - shift), v_face)]
