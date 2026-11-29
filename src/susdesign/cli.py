"""Command line: `susdesign basis`."""
from __future__ import annotations

import argparse
from pathlib import Path

from . import basis, inputs


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="susdesign", description="Suspension part design tools")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("basis", help="D1: design loads and stiffness targets for every link")
    b.add_argument("--out", default=str(inputs.REPO / "results"), help="output folder")
    args = p.parse_args(argv)
    if args.cmd == "basis":
        out = Path(args.out)
        basis.run(out)
        print((out / "design_basis.md").read_text(encoding="utf-8"))
        print(f"Wrote {out / 'design_basis.json'} and design_basis.md")


if __name__ == "__main__":
    main()
