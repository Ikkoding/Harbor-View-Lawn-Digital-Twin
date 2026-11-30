"""Switch physical light sources and material overrides together."""
import unreal

ROOT="/Game/HarborViewLawn_2040/Materials"
E=unreal.MaterialEditingLibrary

def surface(name, color, roughness, code, output):
    mat=unreal.load_asset(ROOT+"/"+name)
    if mat:
        edit = unreal.MaterialEditingLibrary
        node = edit.get_material_property_input_node(mat, output)
        if isinstance(node, unreal.MaterialExpressionCustom) and node.get_editor_property("code") != code:
            node.set_editor_property("code", code)
            edit.recompile_material(mat)
            unreal.EditorAssetLibrary.save_loaded_asset(mat)
        return mat
    mat=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT,unreal.Material,unreal.MaterialFactoryNew())
    vec=E.create_material_expression(mat,unreal.MaterialExpressionConstant3Vector)
    vec.set_editor_property("constant",unreal.LinearColor(*color,1))
    E.connect_material_property(vec,"",unreal.MaterialProperty.MP_BASE_COLOR)
    rough=E.create_material_expression(mat,unreal.MaterialExpressionConstant)
    rough.set_editor_property("r",roughness)
    E.connect_material_property(rough,"",unreal.MaterialProperty.MP_ROUGHNESS)
    shader=E.create_material_expression(mat,unreal.MaterialExpressionCustom)
    inputs=[]
    for pin in ("P","T"):
        item=unreal.CustomInput()
        item.set_editor_property("input_name",pin)
        inputs.append(item)
    shader.set_editor_property("inputs",inputs)
    shader.set_editor_property("output_type",unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    shader.set_editor_property("code",code)
    for pin,cls in (("P",unreal.MaterialExpressionWorldPosition),("T",unreal.MaterialExpressionTime)):
        node=E.create_material_expression(mat,cls)
        assert E.connect_material_expressions(node,"",shader,pin)
    assert E.connect_material_property(shader,"",output)
    E.recompile_material(mat)
    assert unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat

def apply_dusk(actors, preset, afterglow):
    active=preset=="Nighttime" or afterglow
    window=surface("M_WindowBands_AtDusk",(0.075,0.084,0.10),0.38,
        """float2 uv=float2((P.x+P.y)/310.,P.z/340.); float2 cell=floor(uv);
float seed=frac(sin(dot(cell,float2(23.1,37.7)))*29874.);
float2 f=abs(frac(uv)-0.5); float2 aa=max(fwidth(uv),0.01);
float2 m=1.-smoothstep(float2(.24,.29)-aa,float2(.24,.29)+aa,f);
return float3(1.,.62,.32)*m.x*m.y*step(.61,seed)*(1.+2.*seed);""",
        unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    bulb=surface("M_WarmString_On",(.85,.68,.41),.32,
        "return float3(11.,6.0,2.4)+0.*P+0.*T;",unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    water=surface("M_EastRiver_Ripple",(.025,.065,.075),.16,
        """float a=P.x*.006+P.y*.003+T*.68+sin(P.y*.0014); float b=P.y*.009-P.x*.003+T*.94+sin(P.x*.0018);
float damp=1./(1.+3.*max(fwidth(a),fwidth(b)));
return normalize(float3(damp*(.018*cos(a)+.008*cos(b)),damp*(.016*sin(b)+.007*cos(a)),1.));""",unreal.MaterialProperty.MP_NORMAL)
    for label in ("ManhattanSkyline","EastRiver","String_Lights"):
        actor=actors.get(label)
        if not actor: continue
        comp=actor.get_component_by_class(unreal.StaticMeshComponent)
        original=comp.get_editor_property("static_mesh").get_editor_property("static_materials")
        for i,slot in enumerate(comp.get_material_slot_names()):
            key=str(slot).lower()
            if "site | water" in key: comp.set_material(i,water)
            elif "muted massing" in key: comp.set_material(i,window if active else original[i].material_interface)
            elif "string light bulb" in key: comp.set_material(i,bulb if active else original[i].material_interface)
