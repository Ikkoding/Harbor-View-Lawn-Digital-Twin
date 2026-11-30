"""Extract short review routes on the team's source geometry in Blender meters."""
import bpy
from mathutils import Vector
from collections import defaultdict
import json, os
from pathlib import Path

def path_strip(obj, target):
    mesh=obj.data
    mesh.calc_loop_triangles()
    pts=[obj.matrix_world @ v.co for v in mesh.vertices]
    faces=[tuple(t.vertices) for t in mesh.loop_triangles if t.area>1e-6 and t.normal.z>.45]
    if not faces: return None
    centers=[sum((pts[i] for i in face),Vector())/3 for face in faces]
    start=min(range(len(faces)),key=lambda i:(centers[i]-target).length)
    edges=defaultdict(list)
    for i,(a,b,c) in enumerate(faces):
        for edge in ((a,b),(b,c),(c,a)): edges[tuple(sorted(edge))].append(i)
    route=[centers[start]]
    visited={start}
    current=start
    for _ in range(12):
        a,b,c=faces[current]
        options=[(j,edge) for edge in ((a,b),(b,c),(c,a)) for j in edges[tuple(sorted(edge))] if j not in visited]
        if not options:break
        current,edge=max(options,key=lambda item:(centers[item[0]]-route[0]).length)
        visited.add(current)
        route.extend([(pts[edge[0]]+pts[edge[1]])/2,centers[current]])
    if len(route)<3:return None
    return (route[0]-target).length,route

scene=bpy.context.scene
target=Vector((-33,-28.58,7.73))
paths=[o for o in scene.objects if o.type=="MESH" and o.visible_get() and any(c.name.startswith("03 ") for c in o.users_collection) and "stair" not in o.name.lower()]
candidates=[]
for o in paths:
    result=path_strip(o,target)
    if result:candidates.append((result[0],o.name,result[1]))
_,name,points=min(candidates,key=lambda row:row[0])
routes={"People":{"source":name,"points":[list(p) for p in points],"actions":["walk","pause","read signage","turn"]}}
dog=scene.objects["PROPOSED dog park surface"]
result=path_strip(dog,scene.objects["PROPOSED | Dog park (select to move)"].matrix_world.translation)
if result: routes["Dogs"]={"source":dog.name,"points":[list(p) for p in result[1]],"actions":["walk","sniff","pause"]}
def ground_center(o):
    corners=[o.matrix_world @ Vector(v) for v in o.bound_box]
    center=sum(corners,Vector())/8
    center.z=min(v.z for v in corners)
    return center
geese=[ground_center(scene.objects["PROPOSED goose "+str(i)]) for i in range(1,9)]
a,b=min(((p,q) for i,p in enumerate(geese) for q in geese[i+1:]),key=lambda pair:(pair[0]-pair[1]).length)
routes["Geese"]={"source":"Closest pair of original goose placements","points":[list(a),list((a+b)/2),list(b)],"actions":["waddle","graze","rest"]}
greenways = [o for o in paths if "Greenway" in o.name]
options = [(result[0],o.name,result[1]) for o in greenways if (result:=path_strip(o,target))]
if options:
    _, name, points = min(options,key=lambda row:row[0])
    routes["Cyclists"]={"source":name,"points":[list(p) for p in points],"actions":["cycle","coast","stop"]}
trees = [o for o in scene.objects if o.type=="MESH" and o.visible_get() and any(c.name.startswith("05 ") for c in o.users_collection)]
tree = min(trees,key=lambda o:(ground_center(o)-geese[0]).length)
bottom = ground_center(tree)
canopy = [tree.matrix_world @ v.co for v in tree.data.vertices]
top = max(canopy,key=lambda v:v.z)
mid = bottom.lerp(top,.48)
routes["Squirrels"]={"source":tree.name,"points":[list(bottom),list(mid)],"actions":["approach trunk","climb","pause"],"review":"Preview axis; validate trunk contact after rig selection"}
routes["Birds"]={"source":tree.name,"points":[list(top+Vector((1.2,-1.4,.8))),list(top+Vector((.35,-.4,.3))),list(top)],"actions":["short flight","land","perch"],"review":"Canopy vertex target; select a weight-bearing branch for the final perch"}
Path(os.environ["HARBOR_ROUTES"]).write_text(json.dumps(routes,indent=2))
print([(name,len(row["points"]),row["source"]) for name,row in routes.items()])
