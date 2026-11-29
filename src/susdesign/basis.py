"""D1 design basis: what every carbon link has to do, measured against today's steel.

For each link this works out
  * the design loads (worst peak load x safety factor),
  * the bending stiffness it needs so it doesn't buckle (Euler, pinned ends),
  * the axial stiffness of the steel link it replaces (the stiffness target),
  * the mass of the steel tube (the number to beat).
Those four numbers are the brief for D2 (laminate) and D3 (bonded inserts).
"""
from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

from . import inputs


@dataclass
class LinkBrief:
    name: str
    length_mm: float
    design_tension_n: float
    tension_case: str
    design_compression_n: float
    compression_case: str
    required_ei_nmm2: float      # to carry the design compression without buckling
    steel_ei_nmm2: float
    target_axial_stiffness_n_per_mm: float  # = steel EA / L
    steel_tube_mass_g: float


def brief(link: inputs.Link, steel: dict, req: dict) -> LinkBrief:
    sf = req["safety_factor"]
    k = req["buckling_length_factor"]
    e = steel["e_gpa"] * 1e3  # N/mm^2
    p_comp = sf * link.max_compression_n
    # Euler: P = pi^2 EI / (K L)^2  ->  EI needed = P (K L)^2 / pi^2
    ei_needed = p_comp * (k * link.length_mm) ** 2 / math.pi**2
    mass_g = link.area_mm2 * link.length_mm * steel["density_kg_m3"] * 1e-6
    return LinkBrief(
        name=link.name,
        length_mm=link.length_mm,
        design_tension_n=round(sf * link.max_tension_n, 1),
        tension_case=link.tension_case,
        design_compression_n=round(p_comp, 1),
        compression_case=link.compression_case,
        required_ei_nmm2=round(ei_needed, -3),
        steel_ei_nmm2=round(e * link.second_moment_mm4, -3),
        target_axial_stiffness_n_per_mm=round(e * link.area_mm2 / link.length_mm, 0),
        steel_tube_mass_g=round(mass_g, 1),
    )


def run(out_dir: Path) -> list[LinkBrief]:
    mats = inputs.materials()
    req = inputs.requirements()
    briefs = [brief(l, mats["steel_4130"], req) for l in inputs.links()]
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "design_basis.json").write_text(
        json.dumps({"requirements": req, "links": [asdict(b) for b in briefs]}, indent=2),
        encoding="utf-8")
    (out_dir / "design_basis.md").write_text(markdown(briefs, req), encoding="utf-8")
    return briefs


def markdown(briefs: list[LinkBrief], req: dict) -> str:
    lines = [
        "# Design basis: suspension links",
        "",
        f"Design load = worst peak load x {req['safety_factor']}. "
        "Required EI = bending stiffness needed so the link doesn't buckle at the design "
        "compression (Euler, pinned ends). The axial stiffness target is the steel link's EA/L.",
        "",
        "| Link | Length mm | Design tension N | Design compression N | EI needed / steel EI | "
        "Axial stiffness target N/mm | Steel tube g |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for b in briefs:
        lines.append(
            f"| {b.name} | {b.length_mm:.0f} | {b.design_tension_n:.0f} ({b.tension_case}) | "
            f"{b.design_compression_n:.0f} ({b.compression_case}) | "
            f"{b.required_ei_nmm2 / b.steel_ei_nmm2:.0%} | "
            f"{b.target_axial_stiffness_n_per_mm:,.0f} | {b.steel_tube_mass_g:.0f} |")
    total = 2 * sum(b.steel_tube_mass_g for b in briefs)
    lines += ["", f"Steel link tubes, whole car (both sides): **{total / 1000:.2f} kg** "
              "(tube only, no rod ends or inserts). This is the number the carbon links have to beat."]
    return "\n".join(lines) + "\n"
