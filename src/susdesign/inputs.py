"""Read the shared inputs (loads, hardpoints) and this repo's data files."""
from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
INPUTS = REPO / "inputs"
DATA = REPO / "data"


def load_json(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def materials(path: Path = DATA / "materials.json") -> dict:
    return load_json(path)


def requirements(path: Path = DATA / "requirements.json") -> dict:
    return load_json(path)


@dataclass
class Link:
    """One two-force member (an A-arm leg, tie rod or pushrod) as it is today in steel."""

    axle: str            # "front" or "rear"
    member: str          # e.g. "lower_rear"
    od_mm: float
    wall_mm: float
    length_mm: float     # joint centre to joint centre
    max_tension_n: float
    tension_case: str
    max_compression_n: float
    compression_case: str

    @property
    def name(self) -> str:
        return f"{self.axle} {self.member}"

    @property
    def area_mm2(self) -> float:
        ri = self.od_mm / 2 - self.wall_mm
        return math.pi * ((self.od_mm / 2) ** 2 - ri**2)

    @property
    def second_moment_mm4(self) -> float:
        ri = self.od_mm / 2 - self.wall_mm
        return math.pi / 4 * ((self.od_mm / 2) ** 4 - ri**4)


def links(path: Path = INPUTS / "link_margins.csv") -> list[Link]:
    """The worst tension and compression in every link, from `suspkin loads`."""
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out.append(Link(
                axle=row["axle"], member=row["member"],
                od_mm=float(row["od_mm"]), wall_mm=float(row["wall_mm"]),
                length_mm=float(row["length_mm"]),
                max_tension_n=float(row["max_tension_n"]), tension_case=row["tension_case"],
                max_compression_n=float(row["max_compression_n"]),
                compression_case=row["compression_case"],
            ))
    return out
