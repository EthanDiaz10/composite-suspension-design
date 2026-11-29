"""Command line: `susdesign basis`, `susdesign trade`."""
from __future__ import annotations

import argparse
from pathlib import Path

from . import basis, inputs, trade


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="susdesign", description="Suspension part design tools")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("basis", help="D1: design loads and stiffness targets for every link")
    b.add_argument("--out", default=str(inputs.REPO / "results"), help="output folder")
    t = sub.add_parser("trade", help="D1: size every link in every concept and compare")
    t.add_argument("--out", default=str(inputs.REPO / "results"), help="output folder")
    args = p.parse_args(argv)
    if args.cmd == "basis":
        out = Path(args.out)
        basis.run(out)
        print((out / "design_basis.md").read_text(encoding="utf-8"))
        print(f"Wrote {out / 'design_basis.json'} and design_basis.md")
    elif args.cmd == "trade":
        out = Path(args.out)
        trade.run(out)
        print((out / "trade_study.md").read_text(encoding="utf-8"))
        print(f"Wrote {out / 'trade_study.md'}, trade_study.json and trade_study.png")


if __name__ == "__main__":
    main()
