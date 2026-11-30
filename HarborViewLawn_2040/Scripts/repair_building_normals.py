"""Orient the open OSM extrusions using each upward roof and its perimeter."""
import collections
import bpy

changed = collections.Counter()
for obj in bpy.context.scene.objects:
    if obj.type != "MESH" or not obj.visible_get():
        continue
    if not (obj.name.startswith("Manhattan mapped masses batch ") or
            any(c.name.startswith("01 Buildings") for c in obj.users_collection)):
        continue
    mesh = obj.data
    faces = list(mesh.polygons)
    # Imported OSM extrusions contain roof triangles followed by vertical quads.
    # Separately authored pavilions and detailed facade geometry use other topology.
    if not all((len(p.vertices) == 3 and abs(p.normal.z) > .99) or
               (len(p.vertices) == 4 and abs(p.normal.z) < .001) for p in faces):
        continue
    edges = set()
    last_was_wall = False
    votes = []
    pending = []
    def finish_walls():
        if pending:
            if not votes or len(set(votes)) != 1:
                raise ValueError((obj.name, "ambiguous wall orientation", votes))
            if votes[0]:
                for wall in pending:
                    wall.flip()
                    changed["walls"] += 1
        pending.clear()
        votes.clear()
    for face in faces:
        if len(face.vertices) == 3:
            if last_was_wall:
                finish_walls()
                edges.clear()
            last_was_wall = False
            if face.normal.z < 0:
                face.flip()
                changed["roofs"] += 1
            points = [tuple(mesh.vertices[i].co) for i in face.vertices]
            edges.update(zip(points, points[1:] + points[:1]))
        else:
            last_was_wall = True
            points = [tuple(mesh.vertices[i].co) for i in face.vertices]
            height = max(p[2] for p in points)
            for a,b in zip(points, points[1:] + points[:1]):
                if a[2] != height or b[2] != height: continue
                same, opposite = (a,b) in edges, (b,a) in edges
                if same != opposite:
                    votes.append(same)
                    if same:
                        face.flip()
                        changed["walls"] += 1
                else:
                    pending.append(face)
                break
    finish_walls()
    mesh.update()
    changed["objects_checked"] += 1
print("OSM repair", changed)
if changed["roofs"] or changed["walls"]:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
