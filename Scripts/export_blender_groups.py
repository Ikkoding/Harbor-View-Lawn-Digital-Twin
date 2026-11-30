"""Export the approved editable Blender scene to category FBX files for UE 5.8."""
import argparse
import json
from pathlib import Path
import sys

import bpy


GROUPS = (
    ("Environment/Terrain", ("13 ", "31 ")),
    ("Environment/PathsAndShoreline", ("03 ", "04 ", "06 ", "14 ", "18A ", "18B ", "20B ", "20C Connections", "22A ", "22B ", "23A ", "23B ", "23C ", "24 ")),
    ("Environment/Vegetation/Trees", ("05 ", "17 ")),
    ("Environment/Vegetation/Understory", ("20A ",)),
    ("Environment/EastRiver", ("07 ",)),
    ("Environment/ManhattanSkyline", ("21 ",)),
    ("Environment/BuiltContext", ("01 ", "19 ", "20E ")),
    ("Interventions/PicnicRental", ("30E ",)),
    ("Interventions/FoodAndMovableFurniture", ("30C ",)),
    ("Interventions/WayfindingAndLandmark", ("30B1 ", "Harbor_View_Art_Fountain")),
    ("Interventions/DogParkAndWildlifeHabitat", ("30D ",)),
    ("Interventions/PlaygroundAndRailings", ("30F ", "30G ")),
    ("Lighting/Fixtures", ("20F Lighting", "30A ")),
    ("Characters/ExistingProxies", ("20D ",)),
)

parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
args.output.mkdir(parents=True, exist_ok=True)
if any(o.name.startswith("2024 aerial reference |") for o in bpy.context.scene.objects):
    raise RuntimeError("Use the clean working Blender file from the feature branch")
eligible = {o for o in bpy.context.scene.objects if o.type in {"MESH", "CURVE", "FONT"} and o.visible_get()}
assigned = set()
inventory = {}
for group, prefixes in GROUPS:
    candidates = {
        o for o in eligible
        if any(c.name.startswith(prefixes) for c in o.users_collection)
    }
    members = sorted(candidates - assigned, key=lambda o: o.name)
    if not members:
        raise RuntimeError(f"No visible objects in {group}")
    assigned.update(members)
    bpy.ops.object.select_all(action="DESELECT")
    for o in members:
        o.select_set(True)
    bpy.context.view_layer.objects.active = members[0]
    name = group.replace("/", "_")
    filepath = args.output / f"{name}.fbx"
    result = bpy.ops.export_scene.fbx(
        filepath=str(filepath), use_selection=True, object_types={"MESH", "OTHER"},
        use_mesh_modifiers=True, use_triangles=True, bake_anim=False,
        axis_forward="-Z", axis_up="Y", apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_NONE",
    )
    if "FINISHED" not in result or not filepath.is_file():
        raise RuntimeError(f"Export failed for {group}")
    inventory[group] = {"file": filepath.name, "objects": len(members)}

unassigned = sorted(o.name for o in eligible - assigned)
(args.output / "manifest.json").write_text(
    json.dumps({"groups": inventory, "unassigned_visible_objects": unassigned}, indent=2),
    encoding="utf-8",
)
print(f"Exported {len(inventory)} groups and recorded {len(unassigned)} unassigned objects")
