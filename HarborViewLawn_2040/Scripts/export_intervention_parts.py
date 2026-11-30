"""Split intervention exports by source parent and record world-space interaction anchors."""
from collections import defaultdict
import json
import os
from pathlib import Path
import re
import bpy
from mathutils import Vector

out = Path(os.environ["HARBOR_SPLIT_DIR"])
out.mkdir(exist_ok=True, parents=True)
groups = defaultdict(list)
anchors = {}
for obj in bpy.context.scene.objects:
    coll = [c.name[:3] for c in obj.users_collection]
    if obj.type == "EMPTY" and obj.name.startswith(("PROPOSED |", "ENTRANCE SIGN", "Harbor_View_Art")):
        anchors[obj.name] = list(obj.matrix_world.translation)
    if obj.type not in {"MESH","CURVE","FONT"} or not obj.visible_get():
        continue
    if "30C" in coll:
        match = re.search(r"movable table set (\d+)", obj.parent.name if obj.parent else "")
        if match:
            group = "Furniture_Set_" + match[1]
        elif "spare chair" in obj.name:
            group = obj.name.replace("PROPOSED spare chair ", "Furniture_Spare_")
        elif "string lights" in obj.name:
            group = "String_Lights"
        else:
            group = "Food_Stand"
    elif "30D" in coll:
        match = re.fullmatch(r"PROPOSED (dog|goose) (\d+)", obj.name)
        group = (match[1].title() + "_" + match[2]) if match else "Habitat_Design"
    else:
        continue
    groups[group].append(obj)

def center(obj):
    return sum((obj.matrix_world @ Vector(v) for v in obj.bound_box), Vector()) / 8

manifest = {}
for group, objects in sorted(groups.items()):
    bpy.ops.object.select_all(action="DESELECT")
    copies = []
    pivot = center(objects[0]) if group.startswith(("Dog_", "Goose_", "Furniture_")) else Vector()
    for original in objects:
        obj = original.copy()
        matrix = original.matrix_world.copy()
        obj.parent = None
        bpy.context.scene.collection.objects.link(obj)
        matrix.translation -= pivot
        obj.matrix_world = matrix
        obj.select_set(True)
        copies.append(obj)
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.export_scene.fbx(filepath=str(out/(group+".fbx")), use_selection=True, object_types={"MESH","OTHER"}, use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE", bake_anim=False, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_NONE")
    for obj in copies:
        bpy.data.objects.remove(obj,do_unlink=True)
    manifest[group] = {"pivot":list(pivot), "members":[o.name for o in objects]}
(out/"split.json").write_text(json.dumps({"groups":manifest,"anchors":anchors},indent=2))
