# composite-suspension-design

**Carbon-fibre wishbones and machined suspension parts for an FSAE-style car,
designed as if they were going to be made.**

This is the second of three linked projects:

1. [suspension-kinematics](https://github.com/EthanDiaz10/suspension-kinematics): the analysis.
   It decides where every joint goes and what load every link carries.
2. **composite-suspension-design** (this repo): the parts. It turns those hardpoints and loads into
   carbon wishbones with bonded inserts and machined uprights, rockers and brackets, with
   ply books, drawings, a BOM, cost and weight.
3. composite-monocoque (coming later): a carbon chassis that carries these parts.

> Status: **D1, design basis.** The parts come in the phases below. Renders and
> drawings go at the top of this page as each part is finished.

## The parts

| Part | Concept | Status |
|---|---|---|
| Wishbones (upper and lower A-arms, front and rear) | Carbon tubes with bonded titanium or aluminium end inserts | D1 to D3 |
| Tie rods / toe links and pushrods | Carbon tubes with bonded inserts | D1 to D3 |
| Uprights | Machined aluminium, pocketed | D4 |
| Rockers and chassis brackets | Machined aluminium | D4 |

## What the links have to do (D1)

From the loads in suspension-kinematics at a safety factor of 1.5 (full table:
`susdesign basis`, written to `results/design_basis.md`):

- The highest design loads are about **7.8 kN** in the front lower A-arm legs (combined braking and
  cornering) and **4.6 kN** compression in the rear pushrod (3 g bump).
- **Buckling isn't the problem.** Even the pushrods only need about a quarter of the steel tubes'
  bending stiffness. What matters is **axial stiffness**: a carbon link has to be at least as
  stiff in tension and compression as the steel link it replaces, or the toe and camber move
  under load.
- That means the laminate is driven by stiffness, so it will be mostly 0 degree fibres, with
  +/-45 degree plies for torsion and handling damage and a 90 degree ply against crushing at the inserts.
- The number to beat: the steel link tubes weigh **5.5 kg** for the whole car, before rod ends.

## Phase plan

| Phase | What you get |
|---|---|
| **D1 Design basis and trade study** | Loads and stiffness targets for every link; Granta Selector material charts; steel vs bonded carbon tube vs moulded carbon vs aluminium, on mass, stiffness, cost and how easy each is to make |
| **D2 Carbon tube laminate** | Layup chosen with classical lamination theory in Python, then modelled in Ansys ACP (Pre) and checked in Mechanical for Tsai-Wu failure and buckling; ply book exported from ACP |
| **D3 Bonded inserts** | Titanium vs aluminium, adhesive choice, bond length sizing (hand calc, then an Ansys model of the bonded joint), thermal mismatch, insert STEP models for SolidWorks |
| **D4 Machined parts** | Uprights, rockers and brackets with DFM, bearing fits and lightening pockets |
| **D5 Drawings and numbers** | GD&T drawings, BOM, cost estimate, weight budget, before/after against steel |
| **D6 Test plan** | Bond pull tests and coupon tests that would prove the design, plus final renders |

## Tools

- **CAD: SolidWorks.** Every part is defined by a parameter table (JSON) and exported as STEP,
  so the geometry opens in SolidWorks (or any other CAD tool).
- **Composites: Ansys Mechanical with ACP (Pre).** ACP holds the real layup: fabrics,
  stackups, ply orientations and drop-offs, and the ply book. The model is then solved in
  Static Structural, where Mechanical runs the composite failure checks (Tsai-Wu, Tsai-Hill,
  max stress). Granta Selector supplies the material charts for the trade study.
  The workflow is: STEP from SolidWorks → ACP (Pre) → Static Structural.
- **Python (this repo)** does the fast hand calcs that choose the layup before it goes into Ansys
  (classical lamination theory, buckling, bond length). Ansys then checks it, and the two
  results have to agree.

## Run it

```
pip install -e ".[dev]"
susdesign basis
pytest
```

The loads and hardpoints are copied into `inputs/` from suspension-kinematics; `inputs/SOURCE.md`
says which commit they came from and how to refresh them. Material values are in
`data/materials.json` and the design rules (safety factors, knockdowns, stiffness target) in
`data/requirements.json`. Both are starting points to be replaced with real supplier data.

## Licence

MIT
