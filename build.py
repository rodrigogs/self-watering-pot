"""Exports every printable part to out/ (STEP and STL) and draws docs/section.png."""
from pathlib import Path

import cadquery as cq

import params as P
from assembly import place_pot
from pot import make_pot
from printcheck import to_mesh
from saucer import make_saucer

OUT = Path(__file__).parent / "out"
DOCS = Path(__file__).parent / "docs"


def parts() -> dict[str, cq.Workplane]:
    """Every printable part, in print orientation."""
    from accessories import ACCESSORIES, to_print

    built = {"pot": make_pot(), "saucer": make_saucer()}
    for name, (make, orientation) in ACCESSORIES.items():
        built[name] = to_print(make(), orientation)
    from pot import make_fill_cap

    built["fill_cap"] = to_print(make_fill_cap(), "flipped")
    from coupons import make_bayonet_coupons, make_socket_coupon

    built["coupon_pot_ring"], built["coupon_saucer_ring"] = make_bayonet_coupons(built["pot"], built["saucer"])
    built["coupon_socket"] = make_socket_coupon(built["pot"])
    return built


def draw_section(pot: cq.Workplane, saucer: cq.Workplane, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 8))
    for wp, colour in ((saucer, "#3b7dd8"), (place_pot(pot), "#b5562f")):
        section = to_mesh(wp).section(plane_origin=(0, 0, 0), plane_normal=(1, 0, 0))
        for line in section.discrete:
            ax.fill(line[:, 1], line[:, 2], color=colour, alpha=0.85, lw=0.3)
    ax.axhline(P.T_FLOOR + P.Z_WATER, color="#2a9d8f", ls="--", lw=1)
    ax.text(-44, P.T_FLOOR + P.Z_WATER + 0.8, "max water", color="#2a9d8f", fontsize=8)
    ax.set_aspect("equal")
    ax.set_xlabel("y (mm)  front <- -> back (fill hole side)")
    ax.set_ylabel("z (mm)")
    ax.set_title("Section x = 0: pot locked in the saucer")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    built = parts()
    for name, wp in built.items():
        cq.exporters.export(wp, str(OUT / f"{name}.step"))
        to_mesh(wp).export(OUT / f"{name}.stl")
        print(f"{name}: {wp.val().Volume() / 1000:.1f} cm3")
    draw_section(built["pot"], built["saucer"], DOCS / "section.png")


if __name__ == "__main__":
    main()
