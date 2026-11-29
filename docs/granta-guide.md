# Making the D1 material chart in Granta Selector

This is the chart that explains the trade study: Young's modulus against density on log
axes, with a line of constant E/ρ. Materials on the same line give the same mass for the
same axial stiffness. Menu names can differ a little between versions.

1. Open **Granta Selector** (Start menu, or from the Workbench Toolbox).
2. Choose the main materials database (MaterialUniverse, or Level 3 in EduPack). If it
   asks for a subset, pick **All bulk materials**.
3. Click **Chart/Select**, then **Graph** (or **New Stage**, then **Graph stage**).
4. Set the **X axis** to **Density** and the **Y axis** to **Young's modulus**. Leave both on
   **log scale**, then click **OK**. You'll see the material families as coloured bubbles.
5. Add a **selection line** (the line tool on the chart toolbar) with **slope 1**. On these
   axes, slope 1 is a line of constant E/ρ. Drag it through steel.
6. Use **Search** to find and **label** these materials (right-click, Label):
   - Low alloy steel, AISI 4130, normalised
   - Aluminium, 7075, T6
   - Titanium, alpha-beta alloy, Ti-6Al-4V
   - CFRP, epoxy matrix (isotropic), and if listed, a unidirectional CFRP
7. Note that steel, 7075 and Ti-6Al-4V sit on almost the same slope-1 line, while
   CFRP sits well above it. That one picture is the whole D1 result.
8. Save the chart as an image (right-click, **Copy**, or **File → Export**) as
   `granta_E_vs_density.png` and send it to me. It goes in `docs/images/` and the README.

Optional second chart: **yield strength / tensile strength against density**, with a
slope-1 line. It shows why strength never drives the design here: every material passes
strength by a wide margin.
