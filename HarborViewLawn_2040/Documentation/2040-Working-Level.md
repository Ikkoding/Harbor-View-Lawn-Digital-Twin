# Initial working level

For the current layout, separated characters and furniture, route previews, and updated lighting controls see the [2040 project guide](../README.md). The following describes the initial grouped import.

Open `HarborViewLawn/HarborViewLawn.uproject` in Unreal Engine 5.8. In the Content Browser, open `/Game/HarborViewLawn_2040/Maps/HarborViewLawn_2040`. The older map remains available in the repository. Run `git lfs pull` after checking out the feature branch.

## Source and organization

The team selected the checked-in Blender scene, including its USGS terrain, as the working source. The reference board is excluded. Blender retains the individual editable models and original hierarchy. UE has 14 independently selectable group meshes organized into Environment, Interventions, Characters and Lighting. Inside each mesh, parts share a single actor so use Blender for individual object edits and regenerate the affected group. Existing intervention transforms are kept and all grouped actors are placed at the common origin.

UE's live editor did not expose the USD Stage tools. The working level uses grouped FBX, with meter-to-centimeter conversion verified first in the geometry pilot. See the [export manifest](grouped-export-manifest.json) for the exact group membership counts. The scene retains the source river, coastline, terrain and approximate surrounding massing. The extended river plane remains illustrative. The terrain has residual source topology issues and some imported meshes reported smoothing/tangent warnings. Those surfaces need spot checks before rendering closeups.

## Editor controls

Enable the Python Editor Script Plugin. Run the scripts from **File → Execute Python Script** after setting the applicable variable in the editor Python console:

| Variable | Values | Script |
| --- | --- | --- |
| HARBOR_LIGHTING_PRESET | Daylight, Golden Hour, Nighttime | configure_unreal_cinematics.py |
| HARBOR_CREATE_CAMERAS | 1 to add missing cameras | configure_unreal_cinematics.py |
| HARBOR_SAVE_CINEMATICS | 1 to persist the selected preset and new cameras | configure_unreal_cinematics.py |
| HARBOR_VIEWPORT_QUALITY | Preview or Cinematic | set_unreal_viewport_quality.py |
| HARBOR_POPULATION_CONFIG | Absolute path to a reviewed JSON placement file | stage_unreal_population.py |

For example, enter `import os; os.environ["HARBOR_LIGHTING_PRESET"]="Golden Hour"` in the Python console and run the lighting script. All presets use the same map. The saved starting preset is Daylight. Preview uses medium scalability and disables hardware Lumen tracing and VSM for the session. The Cinematic option raises scalability and enables those features for review on a suitable GPU.

The 10 named Cine Camera Actors use the source site's intervention positions and starting focal lengths and focus distances. Their compositions, occlusions and nighttime exposure require shot review. The lights use initial artistic sun angles and three preview fixture lights. The fixture positions, season-specific solar alignment, string lights, window lighting and light spill need refinement before production.

## Materials and population

Five new PBR preview materials override recognized sections for the East River, asphalt, promenade concrete, quay concrete and marsh grass. They use world-space variation in base color and roughness. The river is an opaque preview with surface color variation. Animated waves, view-dependent reflections beyond the current renderer, and a final water shader remain production tasks.

The imported scene keeps the original people and bicycle proxies. The population script supports staging reviewed skeletal meshes at explicit site positions in centimeters, checks dog and goose zones, and can attach a matching looping animation. No new third-party meshes or animations were introduced. Supply licensed rigs and approved positions before using it for final visitors or wildlife. Example schema, with illustrative asset paths only:

```json
{
  "placements": [
    {
      "name": "POP_Goose_01",
      "group": "Geese",
      "zone": "Goose Habitat",
      "location_cm": [-3832, -2574, 304],
      "yaw": 0,
      "mesh": "/Game/ReviewedAssets/SK_Goose",
      "animation": "/Game/ReviewedAssets/A_Goose_Idle"
    }
  ]
}
```

## Rebuild

1. Run Blender with the approved `.blend`, passing `--python Scripts/export_blender_groups.py -- --output <scratch-folder>`.
2. Open UE 5.8. Set `HARBOR_GROUPED_EXPORT` to the absolute scratch folder and run `build_unreal_2040.py`. Its repeat run reuses existing group assets to protect local edits. Reimport a changed FBX through the relevant asset's reimport workflow, or use a separate test project for a clean build.
3. Apply the material overrides and lighting script. Review the resulting map and dependencies before committing. Use Git LFS for UE assets and Blender binaries. Do not stage the UE editor's `Saved`, `Intermediate` or build data.

[Blender source review still](Previews/HarborViewLawn-Blender-review.png) and [UE daylight viewport still](Previews/HarborViewLawn-UE-review.png). These are working previews. Production water, building facade detail, animated population, individual UE prop editability and all ten shot compositions still require review. No external asset packages were added by this update.
