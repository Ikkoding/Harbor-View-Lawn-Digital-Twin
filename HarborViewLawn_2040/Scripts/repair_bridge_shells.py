"""Repair the bridge tower shells and close both ends of the road deck."""
import bmesh
import bpy

bridge = next(c for c in bpy.data.collections if c.name.startswith("19 Brooklyn Bridge"))
targets = [o for o in bridge.objects if "reconstructed arches" in o.name or o.name.startswith("Five-lane deck")]
assert len(targets) == 3
changed = False
for obj in targets:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.00001)
    boundary = [e for e in bm.edges if e.is_boundary]
    inconsistent = sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
    if not boundary and not inconsistent and bm.calc_volume(signed=True) > 0:
        bm.free()
        continue
    if boundary:
        assert obj.name.startswith("Five-lane deck") and len(boundary) == 8
        caps = bmesh.ops.holes_fill(bm, edges=boundary, sides=4)["faces"]
        assert len(caps) == 2
        for cap in caps:
            cap.material_index = next(f.material_index for e in cap.edges for f in e.link_faces if f != cap)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert bm.calc_volume(signed=True) > 0
    bm.to_mesh(obj.data)
    obj.data.update()
    bm.free()
    changed = True
    print(obj.name, "corrected", inconsistent, "inconsistent edges and", len(boundary), "boundary edges")
if changed:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
