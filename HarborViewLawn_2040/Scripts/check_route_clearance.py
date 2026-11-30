"""Sample path headroom against visible hard scenery and document review limits."""
import json, os
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

path=Path(os.environ["HARBOR_ROUTES"])
routes=json.loads(path.read_text())
deps=bpy.context.evaluated_depsgraph_get()
for group,row in routes.items():
    if group in ("Birds","Squirrels"): continue
    points=[Vector(v) for v in row["points"]]
    tests=[]
    height,radius={"People":(1.7,.30),"Cyclists":(1.8,.4),"Dogs":(.55,.22),"Geese":(.55,.20)}[group]
    for a,b in zip(points,points[1:]):
        tangent=b-a
        side=Vector((-tangent.y,tangent.x,0)).normalized()*radius
        n=max(1,int(tangent.length/.25)+1)
        for i in range(n+1):
            p=a.lerp(b,i/n)
            for d in (-1,0,1):
                low=p+side*d+Vector((0,0,.09))
                tests.append(low)
    hits=[]
    for obj in bpy.context.scene.objects:
        if obj.type!="MESH" or not obj.visible_get() or obj.name==row["source"]: continue
        if not any(k in obj.name.lower() for k in ("fence","gate","bench","chair","wall","railing","post","stand body","feeder","bowl","sign panel","table top")):continue
        corners=[obj.matrix_world@Vector(c) for c in obj.bound_box]
        x0,x1=min(p.x for p in corners),max(p.x for p in corners)
        y0,y1=min(p.y for p in corners),max(p.y for p in corners)
        near=[p for p in tests if x0<=p.x<=x1 and y0<=p.y<=y1]
        if not near:continue
        inv=obj.matrix_world.inverted_safe()
        tree=BVHTree.FromObject(obj,deps)
        for p in near:
            start=inv@p
            delta=inv@(p+Vector((0,0,height)))-start
            if tree.ray_cast(start,delta.normalized(),delta.length)[0] is not None:
                hits.append(obj.name)
                break
    row["sampled_fixture_hits"]=hits
    row["sampled_vertical_rays"]=len(tests)
    print(group, len(tests),hits)
path.write_text(json.dumps(routes,indent=2))
