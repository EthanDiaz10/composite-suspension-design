# D1: Which material for the suspension links?

![D1 trade study](images/d1_trade_study.png)

## The question

Each corner has six two-force links: four A-arm legs, a tie rod (toe link at the rear)
and a pushrod. Today they're 4130 steel tubes with welded threaded bungs. Before
designing carbon links, D1 asks whether carbon is actually the right answer, and by how much.

## The brief every concept has to meet

For each of the 12 links (`susdesign basis`, loads from suspension-kinematics):

1. **Strength:** design load (worst peak load x 1.5) below the allowable stress. Metals use
   yield. Carbon uses the fibre-direction strain limit of the 0° plies x 0.65 knockdown
   (hot/wet, barely visible impact damage, manufacturing scatter). D2 replaces this with Tsai-Wu.
2. **Buckling:** Euler load with pinned ends above the design compression.
3. **Stiffness:** axial stiffness EA/L at least equal to today's steel link, so the camber
   and toe compliance the kinematics were tuned with don't get worse.
4. **Gauge:** only catalogue metal tubes (1/2 to 1-1/4 in OD), and carbon tubes with at least
   two 0° plies inside a ±45° wrap.

Each concept is sized link by link to the lightest tube that passes all four checks. Two end
fittings are then added (placeholder masses until D3).

## What came out

| Concept | Link mass, whole car |
|---|---:|
| 4130 steel, today's tubes | 6.38 kg |
| 7075-T6, bonded inserts | 6.84 kg |
| Ti-6Al-4V, welded | 6.45 kg |
| **Roll-wrapped carbon, bonded Ti inserts** | **3.03 kg** |

- **Every link is sized by stiffness, in every material.** Strength margins are 5 to over 100 on top
  of the 1.5, and buckling is never critical. So the useful material property is specific
  stiffness, E/ρ.
- **Aluminium and titanium save nothing.** Steel, 7075 and Ti-6Al-4V all have almost the same
  E/ρ (about 25 GPa per g/cm³), so a link that's just as stiff weighs about the same in each.
  This is the classic Ashby result, and the Granta chart in [granta-guide.md](granta-guide.md)
  shows it in one picture.
- **Carbon saves 3.35 kg (53%).** A 0°-heavy layup reaches about 114 GPa at 1.55 g/cm³, so
  E/ρ is about 2.8 times steel's. Roughly half of each link's mass is unsprung, which makes
  the saving count for more.
- **The layup is 0°-dominated:** [+45/-45/0x18/-45/+45], about 3.3 mm wall. Because stiffness
  sets the *area*, the tube OD barely changes the mass. In D2, the OD will be chosen for
  insert size, buckling margin and damage tolerance instead.

### The decision matrix

| Criterion | Weight | Why it matters |
|---|---:|---|
| Mass | 35% | Calculated: 5 for the lightest, scaled down for heavier concepts |
| Cost | 15% | Tube, end fittings and consumables for one car |
| Manufacture | 20% | Steel and Ti need a welding jig and TIG skill (Ti also needs full inert gas shielding). Bonded Al and carbon need a bonding jig and careful surface prep, but no welding |
| Damage tolerance | 15% | Carbon can hide impact damage under an intact surface. Steel bends visibly before it breaks |
| Inspection | 15% | A weld can be inspected by eye and with dye penetrant. A bond line can't be inspected by eye |

The non-mass scores are engineering judgement, recorded in `data/trade_study.json`.

**With these weights, steel scores 3.88 and carbon 3.60.** Carbon overtakes steel once mass
carries **41%** of the decision (right-hand plot). The honest reading:
carbon is the right choice when lap time is the priority. Steel is the right choice when cost,
robustness and easy inspection matter more, which is why many first-year FSAE cars run steel.

### What the stiffness rule costs

Matching steel's axial stiffness is a conservative rule. The rod ends, brackets and chassis
are in series with each link and are usually softer than it. If the links only had to reach
75% or 50% of steel's stiffness:

| Concept | 100% | 75% | 50% |
|---|---:|---:|---:|
| Steel (today) | 6.38 | 6.38 | 6.38 |
| 7075-T6 | 6.84 | 4.96 | 3.57 |
| Ti-6Al-4V | 6.45 | 4.78 | 3.40 |
| Carbon | 3.03 | 2.63 | 2.20 |

Relaxing the rule helps every alternative, but carbon stays the lightest at every level.
A better rule would set a compliance target at the tyre (camber and toe change per kN),
covering the whole load path. That needs bracket and chassis stiffness, so it is left for
the monocoque project.

## Not scored

A **one-piece moulded carbon A-arm** (aerofoil section, co-cured inserts) is what an F1 car
uses. It's lighter still, but each of the eight different arms needs its own matched mould.
Tooling cost is an order of magnitude higher, so it isn't scored here. It is a good fit for
the composite-monocoque project.

## Re-run it

```
susdesign trade
```

Writes `results/trade_study.md`, `.json` and `.png`. Change weights, scores, tube sizes or
the stiffness fraction in `data/trade_study.json`.
