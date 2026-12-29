---
name: mof-blender
description: Analyze MOF/COF CIF topology with AuToGraFS, optimize molecules with RDKit, and render Blender structure figures, graphene layers, node polyhedra, camera views and pore-diffusion, interface-reaction or idealized hinged-pore gate-opening schematic animations. Use for molecular and periodic structure modeling and rendering.
---

Start from the requested artifact and reuse valid analyses, structures or scenes. Choose the
shortest route that answers the scientific question. For a camera edit, call `set_view` on
the existing scene and check `geometry_unchanged`. For analysis alone, return the evidence.

Use registered `mof-blender` MCP tools or `mof-blender call OPERATION --args-file request.json`.
From source use `.venv/bin/python scripts/run.py` (Windows `.venv/Scripts/python.exe`).
`tools` lists names and aliases, `environment_status` / `doctor` diagnoses setup.
Consult [integration](references/integration.md) for installation and tested versions.

## Choose inputs and evidence

- CIF: inspect the selected block and occupancy. Preserve the source, guests and alternate
  sites. Resolve disorder with an explicit ordered model. Use `analyze_framework` for
  AuToGraFS candidates, match tier and periodic translations. Keep all candidates.
  Use `create_framework_scene` for display. Contract ditopic linkers and prune caps only
  in the display graph. Use connection directions to distinguish planar and tetrahedral
  nodes. Show infinite rods atomically.
- Molecules: `create_molecule_scene` accepts SMILES, MOL/SDF/PDB or XYZ. For SMILES retain
  the selected RDKit local minimum, convergence and SDF/XYZ sidecars (up to eight ETKDG
  conformers, MMFF94s with UFF fallback). Use `optimize=false` for coordinate-only XYZ
  or supply bond orders. For ideal graphene or h-BN, use `create_layer_scene` with layers,
  AA/AB stacking and `repeat=[nx,ny,1]`. Keep model lattice parameters and layer colors.
- Motion: choose `create_diffusion_animation` for a rigid path, `create_reaction_animation`
  for atom-conserving snapshots or `create_gate_open_animation` for an ideal hinged pore.
  Label authored motion schematic. [Animation recipes](references/animations.md) cover
  composition, methane optimization, fixed bar lengths, gate angles, camera and timing.

## Inspect the result

Honor requested colors, dimensions, transparency and camera. Choose ball-stick, sticks,
spacefill, net, polyhedra or hybrid and a paper, porcelain or midnight preset. Interpret
`[uvw]` as a direct axis and `(hkl)` as a reciprocal normal. Direction runs from target to
camera. Infer pore axes from geometry. Translate ambiguous view language to explicit
`kind` and `direction` when possible.

Write revisions to fresh paths. Use `render_figure` for PNG and editable `.blend`
(64 preview samples, usually 128+ final), `animate=true` for GIF and frames. Check the
manifest, rendered images and key frames. Keep source provenance and label generated
geometry. For galleries, `scripts/create_examples.py --render --animations` builds 16 examples.
