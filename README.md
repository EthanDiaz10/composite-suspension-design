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

> Status: **D1 done: carbon links chosen.** Renders and drawings go at the top of this
> page as each part is finished.

## The parts

| Part | Concept | Status |
|---|---|---|
| Wishbones (upper and lower A-arms, front and rear) | Carbon tubes with bonded titanium or aluminium end inserts | D1 to D3 |
| Tie rods / toe links and pushrods | Carbon tubes with bonded inserts | D1 to D3 |
| Uprights | Machined aluminium, pocketed | D4 |
| Rockers and chassis brackets | Machined aluminium | D4 |

## Why carbon (D1)

![D1 trade study](docs/images/d1_trade_study.png)

Every link was sized in steel, 7075 aluminium, Ti-6Al-4V and roll-wrapped carbon to the same
brief: the design loads from suspension-kinematics at a safety factor of 1.5, Euler buckling,
and **at least the axial stiffness of today's steel link**, so toe and camber don't move more
under load. ([full write-up](docs/d1-trade-study.md))

- **Stiffness sizes every link in every material.** Strength margins are 5 to over 100 on top of the
  1.5, and buckling is never critical.
- **Aluminium and titanium save nothing.** At equal stiffness all three metals weigh about the
  same (6.4 to 6.8 kg for the car), because their stiffness-to-weight ratios are nearly
  identical.
- **Carbon saves 3.35 kg, or 53%** (3.03 kg vs 6.38 kg), with a 0°-heavy layup
  [+45/-45/0x18/-45/+45] at about 114 GPa.
- **It's not free.** In a weighted matrix that also scores cost, manufacture, damage tolerance
  and inspection, carbon beats steel once mass carries more than 41% of the decision. That's
  true for a car built for lap time, and is why the rest of this repo designs carbon links.

## Phase plan

| Phase | What you get |
|---|---|
| **D1 Design basis and trade study** (done) | Loads and stiffness targets for every link; Granta Selector material charts; steel vs bonded carbon tube vs moulded carbon vs aluminium, on mass, stiffness, cost and how easy each is to make |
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
susdesign basis     # D1: loads and stiffness targets for every link
susdesign trade     # D1: size every link in every material and compare
pytest
```

The loads and hardpoints are copied into `inputs/` from suspension-kinematics; `inputs/SOURCE.md`
says which commit they came from and how to refresh them. Material values are in
`data/materials.json` and the design rules (safety factors, knockdowns, stiffness target) in
`data/requirements.json`. Both are starting points to be replaced with real supplier data.

## Licence

MIT
