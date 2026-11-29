"""D1 concept trade study: size every link in every concept, then compare.

Each concept (steel, aluminium, titanium, carbon) has to meet the same brief from
`basis.py` for every link:
  1. strength:  design load / area <= allowable stress
  2. buckling:  Euler load (pinned ends) >= design compression
  3. stiffness: E A / L >= stiffness_fraction x the steel link's E A / L
  4. a minimum gauge, so the tube survives handling and stone strikes.
The lightest tube that passes all four is picked, two end fittings are added, and
the whole-car mass goes into a weighted decision matrix with the judgement scores.
"""
from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

from . import basis, clt, inputs


# The stiffness targets are rounded to 1 N/mm, so allow 0.5% slack on every check.
PASS = 0.995


@dataclass
class Sized:
    link: str
    concept: str
    od_mm: float
    wall_mm: float
    layup: str
    modulus_gpa: float
    tube_g: float
    link_g: float               # tube + two end fittings
    stiffness_ratio: float      # E A / L divided by the steel link's
    strength_sf: float          # allowable / design stress (>= 1 passes)
    buckling_sf: float          # Euler load / design compression (>= 1 passes)
    governed_by: str


def tube_props(od: float, wall: float) -> tuple[float, float]:
    ri = od / 2 - wall
    area = math.pi * ((od / 2) ** 2 - ri**2)
    inertia = math.pi / 4 * ((od / 2) ** 4 - ri**4)
    return area, inertia


def _check(b: basis.LinkBrief, e: float, allow: float, area: float, inertia: float,
           frac: float, k: float) -> tuple[float, float, float]:
    """Return (stiffness ratio, strength SF, buckling SF) for one tube."""
    stiff = e * area / b.length_mm / b.target_axial_stiffness_n_per_mm
    worst = max(b.design_tension_n, b.design_compression_n)
    strength = allow * area / worst if worst > 0 else math.inf
    p_euler = math.pi**2 * e * inertia / (k * b.length_mm) ** 2
    buckling = p_euler / b.design_compression_n if b.design_compression_n > 0 else math.inf
    return stiff / frac, strength, buckling


def _governing(stiff: float, strength: float, buckling: float) -> str:
    return min((stiff, "stiffness"), (strength, "strength"), (buckling, "buckling"))[1]


def as_built(b: basis.LinkBrief, link: inputs.Link, name: str, concept: dict, mat: dict,
             cfg: dict, req: dict) -> Sized:
    """Today's steel tube, unchanged: the baseline every other concept is compared with."""
    e = mat["e_gpa"] * 1e3
    area, inertia = tube_props(link.od_mm, link.wall_mm)
    st, sf, bk = _check(b, e, mat["yield_mpa"], area, inertia, 1.0, req["buckling_length_factor"])
    tube_g = area * b.length_mm * mat["density_kg_m3"] * 1e-6
    return Sized(b.name, name, link.od_mm, link.wall_mm, "-", e / 1e3, round(tube_g, 1),
                 round(tube_g + 2 * concept["end_fitting_g"], 1), round(st, 2), round(sf, 2),
                 round(bk, 2), "today's size")


def size_metal(b: basis.LinkBrief, name: str, concept: dict, mat: dict, cfg: dict,
               req: dict) -> Sized:
    e = mat["e_gpa"] * 1e3
    best = None
    for od in cfg["metal_tube_sizes"]["od_mm"]:
        for wall in cfg["metal_tube_sizes"]["wall_mm"]:
            if wall >= od / 2:
                continue
            area, inertia = tube_props(od, wall)
            st, sf, bk = _check(b, e, mat["yield_mpa"], area, inertia,
                                cfg["stiffness_fraction"], req["buckling_length_factor"])
            if min(st, sf, bk) < PASS:
                continue
            tube_g = area * b.length_mm * mat["density_kg_m3"] * 1e-6
            if best is None or tube_g < best.tube_g:
                best = Sized(b.name, name, od, wall, "-", e / 1e3, round(tube_g, 1),
                             round(tube_g + 2 * concept["end_fitting_g"], 1),
                             round(st * cfg["stiffness_fraction"], 2), round(sf, 2),
                             round(bk, 2), _governing(st, sf, bk))
    if best is None:
        raise ValueError(f"no {name} tube in the size list passes for {b.name}")
    return best


def cfrp_allowable(mat: dict, req: dict, e_lam: float) -> float:
    """Laminate design stress (MPa) from a fibre-direction strain limit.

    The 0 degree plies fail first. Their failure strain is the smaller of Xt/E1 and Xc/E1
    (compression for T700-class), times the knockdown for hot/wet, impact and defects.
    The laminate stress at that strain is Ex x strain. D2 replaces this with Tsai-Wu.
    """
    e1 = mat["e1_gpa"] * 1e3
    strain = req["composite_knockdown"] * min(mat["xt_mpa"], mat["xc_mpa"]) / e1
    return e_lam * strain


def size_cfrp(b: basis.LinkBrief, name: str, concept: dict, mat: dict, cfg: dict,
              req: dict) -> Sized:
    tube = cfg["cfrp_tube"]
    outer = tube["outer_plies"]
    best = None
    for od in tube["od_mm"]:
        for n0 in range(tube["min_zero_plies"], tube["max_zero_plies"] + 1):
            angles = outer + [0] * n0 + outer[::-1]
            wall = clt.thickness(mat, angles)
            e = clt.axial_modulus(mat, angles)
            area, inertia = tube_props(od, wall)
            st, sf, bk = _check(b, e, cfrp_allowable(mat, req, e), area, inertia,
                                cfg["stiffness_fraction"], req["buckling_length_factor"])
            if min(st, sf, bk) < PASS:
                continue
            tube_g = area * b.length_mm * mat["density_kg_m3"] * 1e-6
            if best is None or tube_g < best.tube_g:
                layup = f"[+45/-45/0x{n0}/-45/+45] ({len(angles)} plies)"
                best = Sized(b.name, name, od, round(wall, 2), layup, round(e / 1e3, 1),
                             round(tube_g, 1), round(tube_g + 2 * concept["end_fitting_g"], 1),
                             round(st * cfg["stiffness_fraction"], 2), round(sf, 2),
                             round(bk, 2), _governing(st, sf, bk))
            break  # more 0 plies on this OD only adds mass
    if best is None:
        raise ValueError(f"no carbon tube passes for {b.name}")
    return best


def size_all(cfg: dict, mats: dict, req: dict) -> dict[str, list[Sized]]:
    links = inputs.links()
    briefs = [basis.brief(l, mats["steel_4130"], req) for l in links]
    sized: dict[str, list[Sized]] = {}
    for name, concept in cfg["concepts"].items():
        mat = mats[concept["material"]]
        if concept["tube"] == "as_built":
            sized[name] = [as_built(b, l, name, concept, mat, cfg, req)
                           for b, l in zip(briefs, links)]
        else:
            fn = size_cfrp if concept["tube"] == "cfrp" else size_metal
            sized[name] = [fn(b, name, concept, mat, cfg, req) for b in briefs]
    return sized


def car_mass_kg(sized: dict[str, list[Sized]]) -> dict[str, float]:
    """Both sides of the car."""
    return {n: 2 * sum(s.link_g for s in rows) / 1000 for n, rows in sized.items()}


def weighted_scores(cfg: dict, car_mass: dict[str, float], mass_weight: float | None = None
                    ) -> dict[str, float]:
    """Weighted decision-matrix score per concept (out of 5).

    With mass_weight given, the mass weight is set to it and the other weights are
    scaled so they still add up to 1 (used for the sensitivity plot).
    """
    w = {k: v for k, v in cfg["weights"].items() if not k.startswith("_")}
    if mass_weight is not None:
        rest = sum(v for k, v in w.items() if k != "mass")
        w = {k: (mass_weight if k == "mass" else v * (1 - mass_weight) / rest)
             for k, v in w.items()}
    lightest = min(car_mass.values())
    out = {}
    for n, concept in cfg["concepts"].items():
        scores = dict(concept["scores"], mass=5 * lightest / car_mass[n])
        out[n] = sum(w[k] * scores[k] for k in w)
    return out


def break_even_mass_weight(cfg: dict, car_mass: dict[str, float], a: str, b: str
                           ) -> float | None:
    """Smallest mass weight (0..1) at which concept a scores at least as well as b."""
    for i in range(0, 1001):
        mw = i / 1000
        s = weighted_scores(cfg, car_mass, mw)
        if s[a] >= s[b]:
            return mw
    return None


def run(out_dir: Path, cfg_path: Path = inputs.DATA / "trade_study.json") -> dict:
    cfg = inputs.load_json(cfg_path)
    mats = inputs.materials()
    req = inputs.requirements()

    sized = size_all(cfg, mats, req)
    car_mass = car_mass_kg(sized)
    totals = weighted_scores(cfg, car_mass)

    sens = {}
    for frac in cfg["sensitivity"]["stiffness_fractions"]:
        sens[str(frac)] = {n: round(m, 2) for n, m in
                           car_mass_kg(size_all(dict(cfg, stiffness_fraction=frac),
                                                mats, req)).items()}

    result = {
        "car_link_mass_kg": {n: round(m, 2) for n, m in car_mass.items()},
        "weighted_score": {n: round(t, 2) for n, t in totals.items()},
        "winner": max(totals, key=totals.get),
        "carbon_beats_steel_at_mass_weight": break_even_mass_weight(
            cfg, car_mass, "cfrp_tube", "steel"),
        "car_link_mass_kg_vs_stiffness_fraction": sens,
        "links": {n: [asdict(s) for s in rows] for n, rows in sized.items()},
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "trade_study.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    (out_dir / "trade_study.md").write_text(markdown(cfg, result, sized), encoding="utf-8")
    plot(out_dir / "trade_study.png", cfg, result, car_mass)
    return result


def markdown(cfg: dict, result: dict, sized: dict[str, list[Sized]]) -> str:
    c = cfg["concepts"]
    w = cfg["weights"]
    keys = [k for k in w if not k.startswith("_")]
    lines = ["# D1 trade study: link concepts", "",
             "## Whole-car link mass and decision matrix", "",
             "| Concept | Link mass, car (kg) | " + " | ".join(
                 f"{k.replace('_', ' ')} ({w[k]:.0%})" for k in keys) + " | Weighted |",
             "|---|---:|" + "---:|" * len(keys) + "---:|"]
    lightest = min(result["car_link_mass_kg"].values())
    for n in c:
        m = result["car_link_mass_kg"][n]
        sc = dict(c[n]["scores"], mass=5 * lightest / m)
        lines.append(f"| {c[n]['label']} | {m:.2f} | " + " | ".join(
            f"{sc[k]:.1f}" for k in keys) + f" | **{result['weighted_score'][n]:.2f}** |")
    be = result["carbon_beats_steel_at_mass_weight"]
    lines += ["", f"Highest score with these weights: **{c[result['winner']]['label']}**.",
              "", f"Carbon overtakes steel once mass carries **{be:.0%}** of the weight "
              "(the other weights scaled down to match)." if be is not None else
              "Carbon never overtakes steel, whatever the mass weight.", "",
              "## What the stiffness rule costs", "",
              "Whole-car link mass (kg) when each link only has to reach this fraction of the "
              "steel link's axial stiffness:", "",
              "| Concept | " + " | ".join(f"{float(f):.0%}" for f in
                                         result["car_link_mass_kg_vs_stiffness_fraction"]) + " |",
              "|---|" + "---:|" * len(result["car_link_mass_kg_vs_stiffness_fraction"])]
    for n in c:
        lines.append(f"| {c[n]['label']} | " + " | ".join(
            f"{v[n]:.2f}" for v in result["car_link_mass_kg_vs_stiffness_fraction"].values()) + " |")
    lines += ["", "(Today's steel tubes stay the same size in every column: they're the baseline.)", "",
              "Mass includes two end fittings per link (placeholder masses, sized in D3) but "
              "not the rod ends, which are the same for every concept.", ""]
    for n, rows in sized.items():
        lines += [f"## {c[n]['label']}", "",
                  "| Link | OD x wall mm | Layup | E GPa | Link g | Stiffness vs steel | "
                  "Strength SF | Buckling SF | Sized by |",
                  "|---|---|---|---:|---:|---:|---:|---:|---|"]
        for s in rows:
            bk = "inf" if math.isinf(s.buckling_sf) else f"{s.buckling_sf:.1f}"
            lines.append(f"| {s.link} | {s.od_mm:g} x {s.wall_mm:g} | {s.layup} | "
                         f"{s.modulus_gpa:.0f} | {s.link_g:.0f} | {s.stiffness_ratio:.2f} | "
                         f"{s.strength_sf:.1f} | {bk} | {s.governed_by} |")
        lines.append("")
    lines.append("SFs here are on top of the 1.5 already in the design loads.")
    return "\n".join(lines) + "\n"


def plot(path: Path, cfg: dict, result: dict, car_mass: dict[str, float]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(cfg["concepts"])
    labels = [cfg["concepts"][n]["label"].split(",")[0] for n in names]
    colors = {"steel": "#6b7280", "aluminium": "#2a9d8f", "titanium": "#b08d2a",
              "cfrp_tube": "#1f3b73"}
    mass = [result["car_link_mass_kg"][n] for n in names]

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4), constrained_layout=True)
    a1.barh(labels, mass, color=[colors.get(n, "#888") for n in names])
    a1.set_xlabel("Link mass, whole car (kg)")
    a1.set_title("Same brief: strength, buckling, steel axial stiffness", fontsize=10)
    a1.invert_yaxis()
    for i, m in enumerate(mass):
        a1.text(m, i, f" {m:.2f}", va="center", fontsize=9)
    a1.set_xlim(0, max(mass) * 1.18)

    mw = [i / 100 for i in range(0, 81)]
    curves = {n: [] for n in names}
    for w in mw:
        for n, v in weighted_scores(cfg, car_mass, w).items():
            curves[n].append(v)
    for n, lab in zip(names, labels):
        a2.plot(mw, curves[n], color=colors.get(n, "#888"), lw=2, label=lab)
    base = cfg["weights"]["mass"]
    a2.axvline(base, color="#999", ls=":", lw=1)
    a2.text(base, 1.05, f" chosen weight {base:.0%}", fontsize=8, color="#555")
    be = result["carbon_beats_steel_at_mass_weight"]
    if be is not None:
        a2.axvline(be, color=colors["cfrp_tube"], ls="--", lw=1)
        a2.text(be, 4.85, f" carbon > steel above {be:.0%}", fontsize=8,
                color=colors["cfrp_tube"])
    a2.set_xlabel("Weight given to mass in the decision matrix")
    a2.set_ylabel("Weighted score (out of 5)")
    a2.set_ylim(1, 5)
    a2.set_title("How the decision depends on how much mass matters", fontsize=10)
    a2.legend(fontsize=8, frameon=False, loc="lower left")
    for a in (a1, a2):
        a.spines[["top", "right"]].set_visible(False)
    fig.savefig(path, dpi=150)
    plt.close(fig)
