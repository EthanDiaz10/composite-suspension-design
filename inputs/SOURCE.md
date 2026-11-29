# Where these inputs come from

Everything in this folder is copied from
[suspension-kinematics](https://github.com/EthanDiaz10/suspension-kinematics)
at commit `7df2a7a` (main, 2026-11-24). This repo designs parts; that repo decides
where the joints are and what loads they carry.

| File | Made by | What it holds |
|---|---|---|
| `optimized_front.json`, `optimized_rear.json` | `data/` in suspension-kinematics | Final hardpoints (mm, SAE axes, front-left / rear-left corner) |
| `link_margins.csv` | `suspkin loads data/optimized_front.json data/optimized_rear.json` | Every link: length, worst tension and compression and which case causes it |
| `link_forces.csv` | same | Force in every link for every load case |
| `rocker_loads.csv` | same | Pushrod, damper, ARB link and pivot loads on each rocker |
| `upright_loads.json` | same | Forces at every upright hardpoint, ready for FEA |

If the hardpoints or loads change in suspension-kinematics, re-run `suspkin loads`
there and copy the new files here, then update the commit above.
