"""Encode reproducible facade profiles per OSM footprint in UV channel 2."""
import bpy
import hashlib

collection = next(c for c in bpy.data.collections if c.name.startswith("01 Buildings"))
count = 0
for obj in collection.objects:
    if obj.type != "MESH" or not obj.visible_get() or "osm_id" not in obj:
        continue
    mesh = obj.data
    if not any(m and "generic" in m.name for m in mesh.materials):
        continue
    seed = int.from_bytes(hashlib.sha256(str(obj["osm_id"]).encode()).digest()[:2], "big") / 65535
    profile = 0
    if obj.name in {"Pierhouse", "1 Hotel Brooklyn Bridge"}:
        profile = 2
    elif obj.name in {"St. Ann's Warehouse", "Empire Stores", "Eagle Warehouse & Storage Company"}:
        profile = 1
    elif obj.name == "Jane's Carousel":
        profile = 3
    uv = mesh.uv_layers.get("Building profile") or mesh.uv_layers.new(name="Building profile")
    assert mesh.uv_layers[1].name == uv.name
    for loop in uv.data:
        loop.uv = ((profile + .5) / 4, 1 - seed)
    mesh.uv_layers.active_index = 0
    count += 1
print("Profiled footprints:", count)
assert count > 220
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
