"""Install facade shaders on the imported mesh slots and the working level."""
import unreal

ROOT = "/Game/HarborViewLawn_2040/Materials"
E = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
BROOKLYN = """
float seed=saturate(Profile.y);
float kind=floor(Profile.x*4.);
float2 metres=float2(UV.x,1.-UV.y);
float bay=kind==1.?2.7:kind>=2.?1.9:lerp(2.3,3.1,seed);
float2 tile=metres/float2(bay,kind==1.?3.9:3.25);
float2 edge=abs(frac(tile)-.5);
float2 opening=kind>=2.?float2(.46,.43):float2(.27,.32);
if(kind==1.) opening.y-=.13*pow(saturate(edge.x/.27),2.);
float2 aa=max(fwidth(tile),.002);
float2 win=1.-smoothstep(opening-aa,opening+aa,edge);
float pane=win.x*win.y;
float3 brick=lerp(float3(.13,.048,.027),float3(.29,.145,.088),seed);
float2 course=metres/float2(.22,.075);
course.x+=.5*fmod(abs(floor(course.y)),2.);
float2 mortar=abs(frac(course)-.5);
float joint=saturate(max(mortar.x-.455,mortar.y-.44)*20.)*
             saturate(1.-max(fwidth(course.x),fwidth(course.y)));
float3 wall=kind==2.?float3(.27,.25,.21):kind==3.?float3(.19,.20,.20):
            lerp(brick,float3(.30,.25,.20),joint*.48);
float3 glass=lerp(float3(.037,.056,.063),float3(.080,.104,.112),seed);
return float4(lerp(wall,glass,pane),lerp(.82,.24,pane));
"""
SKYLINE = """
float2 axis=normalize(float2(N.y,-N.x)+float2(.00001,0));
float2 uv=float2(dot(P.xy,axis)/205.,P.z/345.);
float2 f=abs(frac(uv)-.5);
float2 aa=clamp(fwidth(uv),.003,.4);
float2 mask=1.-smoothstep(float2(.46,.43)-aa,float2(.46,.43)+aa,f);
float pane=mask.x*mask.y*(1.-smoothstep(.35,.75,abs(N.z)));
float3 frame=float3(.098,.105,.108);
return float4(lerp(frame,float3(.057,.082,.096),pane),lerp(.73,.31,pane));
"""
LIGHT = """
float2 axis=normalize(float2(N.y,-N.x)+float2(.00001,0));
float2 cell=floor(float2(dot(P.xy,axis)/205.,P.z/345.));
float seed=frac(sin(dot(fmod(cell,997.),float2(17.17,71.31)))*4375.31);
float pane=saturate((.73-Surface.a)/.42);
return pane*Night*step(.63,seed)*lerp(float3(.9,.55,.31),float3(.76,.79,.68),seed*seed)*(1.+seed);
"""

DAYLIGHT_SHADOW = """
float shade = 1. - smoothstep(0., 4500., P.z);
return float3(0.74, 0.86, 0.98) * Surface.rgb * shade + Surface.rgb * (1. - shade);
"""

def custom(material, code, kind, pins):
    node=E.create_material_expression(material,unreal.MaterialExpressionCustom)
    items=[]
    for name in pins:
        item=unreal.CustomInput()
        item.set_editor_property("input_name",name)
        items.append(item)
    node.set_editor_property("inputs",items)
    node.set_editor_property("output_type",kind)
    node.set_editor_property("code",code)
    for name,source in pins.items():
        assert E.connect_material_expressions(source,"",node,name)
    return node

def make(name, skyline=False, roof=False, daylight_shadow=False):
    material=unreal.load_asset(ROOT+"/"+name)
    if material:
        E.delete_all_material_expressions(material)
    else:
        material=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT,unreal.Material,unreal.MaterialFactoryNew())
    def node(cls):
        return E.create_material_expression(material,cls)
    if skyline:
        pins={"P":node(unreal.MaterialExpressionWorldPosition),"N":node(unreal.MaterialExpressionVertexNormalWS)}
    else:
        profile=node(unreal.MaterialExpressionTextureCoordinate)
        profile.coordinate_index=1
        pins={"UV":node(unreal.MaterialExpressionTextureCoordinate),"Profile":profile}
    code = SKYLINE if skyline else BROOKLYN
    if roof:
        code = "float seed=saturate(Profile.y); float shade=lerp(.17,.57,seed); return float4(shade*float3(1.,.98,.94),.85);"
    surface=custom(material,code,unreal.CustomMaterialOutputType.CMOT_FLOAT4,pins)
    for channels,prop in (("rgb",MP.MP_BASE_COLOR),("a",MP.MP_ROUGHNESS)):
        mask=node(unreal.MaterialExpressionComponentMask)
        for c in "rgba":
            mask.set_editor_property(c,c in channels)
        assert E.connect_material_expressions(surface,"",mask,"")
        assert E.connect_material_property(mask,"",prop)
    if daylight_shadow:
        tint = custom(material, DAYLIGHT_SHADOW, unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                      {"P": pins["P"], "Surface": surface})
        assert E.connect_material_property(tint, "", MP.MP_BASE_COLOR)
    if skyline:
        night=node(unreal.MaterialExpressionScalarParameter)
        night.set_editor_property("parameter_name","Night")
        night.set_editor_property("default_value",0.)
        glow=custom(material,LIGHT,unreal.CustomMaterialOutputType.CMOT_FLOAT3,dict(pins,Surface=surface,Night=night))
        assert E.connect_material_property(glow,"",MP.MP_EMISSIVE_COLOR)
    E.layout_material_expressions(material)
    E.recompile_material(material)
    assert unreal.EditorAssetLibrary.save_loaded_asset(material,False)
    return material


def make_daylight_skyline():
    return make("M_Manhattan_CurtainWall_Daylight", skyline=True, daylight_shadow=True)


def install():
    brooklyn=make("M_Pier1_BuildingFacade")
    roof=make("M_Pier1_MineralRoof",roof=True)
    day=make("M_Manhattan_CurtainWall",True)
    name="MI_Manhattan_CurtainWall_Night"
    night=unreal.load_asset(ROOT+"/"+name)
    if not night:
        night=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    E.set_material_instance_parent(night,day)
    E.set_material_instance_scalar_parameter_value(night,"Night",1.)
    E.update_material_instance(night)
    assert unreal.EditorAssetLibrary.save_loaded_asset(night,False)
    actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    for actor in actors:
        label=actor.get_actor_label()
        if label not in ("BuiltContext","ManhattanSkyline"):continue
        comp=actor.static_mesh_component
        mesh=comp.static_mesh
        for i,slot in enumerate(comp.get_material_slot_names()):
            key=str(slot)
            current=comp.get_material(i)
            if key.startswith("Detail | generic"): mat=brooklyn
            elif key=="Detail | flat mineral roof": mat=roof
            elif key=="v05 | facade planting": mat=unreal.load_asset(ROOT+"/M_Canopy_Natural")
            elif key.startswith("Skyline | muted massing"): mat=day
            else: continue
            assert mat
            mesh.set_material(i,mat)
            active=current and current.get_name() in ("M_WindowBands_AtDusk",name)
            comp.modify()
            comp.set_material(i,night if mat==day and active else mat)
        assert unreal.EditorAssetLibrary.save_loaded_asset(mesh,False)
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()

if __name__=="__main__":
    install()



