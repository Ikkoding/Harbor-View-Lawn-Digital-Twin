# Harbor View Lawn 2040 — Phase 1 audit and geometry pilot

## Repository and asset inventory

Baseline: `7537b4c` (Import Harbor View Lawn Blender scene into Unreal Engine). The checkout was clean before the feature branch was created. The production map in the repository is `HarborViewLawn/Content/HarborViewLawn.umap`. The map currently open in the separately downloaded UE 5.8 copy is `/Game/HarborViewLawnImport/HarborViewLawn`; those two maps are different. The live copy's asset registry lists one static mesh, 194 materials, two textures, one world and no registered Blueprint assets. Its Open World template contains 64 landscape proxies and 64 HLOD actors. The single combined mesh in the live copy is the previous full-scene import.

The Blender inventory in `blender-audit.json` covers collections, cameras, lights, proposed objects, materials, image paths, modifiers and sampled evaluated meshes. Blender 5.2.5 opened the Git LFS source. It contains 5,656 mesh objects, 383 curves, 33 text objects, 18 cameras, 142 lights, 209 materials and four images. No unpacked file images were reported missing in the checkout. There are 889 Geometry Nodes modifier instances, so keep the editable scene and check evaluated meshes and instances during exports.

The source includes named groups for picnic rentals, food stand, gated dog park, goose area, movable tables and picnic blankets, as well as entrance signs and proposed lawn lampposts. Preserve their existing transforms. Verify the central landmark, drinking fountain and waterfront string lights through scene review before creating anything. An object-name match alone does not validate an intervention.

The original checkout tracked 2,567 entries under `Saved` and 10 under `Intermediate`. Flag these for a coordinated cleanup with the team. This branch adds no generated UE caches, pilot binaries or render output. The existing Git LFS rules cover Blender, Unreal packages, maps and FBX.

## Geometry findings and pilot repairs

- The older FBX logged an invalid edge on a mesh named `v14 Final unified terrain - exact road and material edges_v2`. The checked-in source contains a different terrain mesh, `USGS terrain | 3m display mesh | NAVD88`. Confirm the team's authoritative terrain revision before replacing the full environment.
- The source terrain has 99,360 faces including 1,609 faces below the pilot area tolerance. The evaluated export copy drops those faces and exports 97,751 triangles. It still has one edge shared by more than two faces and 235 inconsistently wound manifold edges. Inspect these locally before doing winding repair, since shore boundaries and separate surface sections can be intentional.
- The extended East River display mesh has four degenerate side faces. The pilot drops those faces and triangulates the two coincident sheets. This is enough for the import pilot. For production, inspect which sheet should remain and apply a single water material surface to avoid z-fighting. The extent is illustrative and should never be interpreted as bathymetry.
- The quay is an open 11-quad surface, with no degenerate faces detected. The pilot triangulates it to 22 triangles and preserves its position. It has no UV layer. Assign UVs or use a world-aligned concrete material after checking the visible front face.
- The aerial display board was confirmed as `2024 aerial reference | z45 display sheet` and removed from the editable branch source. The unmodified source remains in the baseline Git revision.
- The first FBX import exposed a 100× unit mismatch. After changing Blender FBX unit mode to `FBX_SCALE_NONE` and enabling Unreal scene unit conversion, UE 5.8.4 imported all three samples with matching XY dimensions in centimeters. Terrain: 72,348.16 × 73,314.90. Quay: 23,193.64 × 24,105.50. East River: 1,040,000 × 1,040,000. This is an import and bounds check. A visual check of materials, backfaces and projected coordinate alignment is still outstanding.

## Reproduce the pilot

Run from the repository root. Substitute your Blender executable if it is outside PATH.

```powershell
blender -b 'Pier1_Brooklyn Bridge Park_FinalDesign.blend' --python-exit-code 1 --python Scripts/prepare_blender_pilot.py -- --working-copy 'C:/Temp/HarborViewLawn_Working.blend' --pilot-dir 'C:/Temp/HarborPilot'
```

Enable the Python Editor Script Plugin in UE 5.8, then set `os.environ["HARBOR_PILOT_DIR"]` to the pilot directory in its Python console and run `Scripts/import_unreal_geometry_pilot.py` from **File → Execute Python Script**. The script imports only into `/Game/HarborViewLawn_2040/GeometryPilot` and leaves the test assets unsaved. The pilot uses the legacy FBX static mesh factory, no generated collision or lightmap UVs, preserves the source world transforms, and skips UE material and texture creation to isolate geometry verification. Do not save test assets over production packages.

## Production work after pilot review

1. Confirm the authoritative terrain, then compare USD stage import for grouped environment/interventions with FBX for independently editable static meshes. Verify representative material assignments, UVs, instance evaluation, coordinate origin and section alignment before a full export. Do not use the single combined mesh as the editable production asset.
2. Create one 2040 map with Environment, Interventions, Characters, Lighting and Cinematics actor folders. Keep three switchable lighting configurations in the same map. Keep Materials, Blueprints, Scripts and Documentation in their corresponding project locations. Use the team's screenshot for the park subgroups.
3. Review sources and licenses for terrain, orthophotography, park geometry, character and wildlife assets before redistribution. Separate mapped geometry from approximated skyline and waterfront context. Keep an asset register with paths and required plugins.
4. Improve the terrain and water PBR materials, then place approved human and wildlife assets and check accessibility routes. Validate Lumen, VSM and Nanite on the production groups before configuring preview and cinematic quality presets. The previous combined mesh produced a VSM queue overflow warning in the viewport.
5. Create and review the ten requested Cine Camera Actors after environment placement. Deliver still previews after lighting and material validation. The pilot branch has no final videos, sequences, or Existing Conditions map.

## Team workflow

Use the feature branch for review and verify `git status` before editing. Coordinate Unreal binary edits with teammates and add only intended assets. Use `git lfs pull` for large binaries after cloning. Keep caches and generated files out of staged changes. Once geometry and materials have passed review, stage source, UE packages and the dependency register in small commits and open a pull request without force-pushing or merging unreviewed changes into main.

