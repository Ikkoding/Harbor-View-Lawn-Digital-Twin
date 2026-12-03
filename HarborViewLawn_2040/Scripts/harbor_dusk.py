"""Switch physical light sources and material overrides together."""
import unreal
from pathlib import Path
import runpy

ROOT="/Game/HarborViewLawn_2040/Materials"
E=unreal.MaterialEditingLibrary

RIVER_NORMAL = """
float swell = P.x*.0013 + P.y*.0019 + T*.31;
float a = P.x*.006 + P.y*.003 + T*.68 + sin(P.y*.0014);
float b = P.y*.009 - P.x*.003 + T*.94 + sin(P.x*.0018);
float fine = P.x*.016 + P.y*.012 + T*1.25 + .45*sin(swell);
float crossRipple = P.x*.011 - P.y*.022 + T*1.52 + .6*sin(a);
float micro = P.x*.037 + P.y*.021 + T*1.87 + .4*sin(b);
float ripplePatch = .66 + .34*sin(P.x*.0011 - P.y*.0016 + T*.19)
                              * cos(P.y*.0025 + T*.13);
float2 slope = float2(.020,.029)*cos(swell);
slope += float2(.038,.019)*cos(a)/(1.+3.*fwidth(a));
slope += float2(.016,.030)*cos(b)/(1.+3.*fwidth(b));
slope += ripplePatch * (
    float2(.008,.006)*cos(fine)/(1.+5.*fwidth(fine)) +
    float2(.003,-.006)*cos(crossRipple)/(1.+5.*fwidth(crossRipple)) +
    float2(.004,.002)*cos(micro)/(1.+7.*fwidth(micro))
);
return normalize(float3(slope,1.));
"""

RIVER_WAKE = """
float4 boats[2] = {Boat0, Boat1};
for (int i = 0; i < 2; ++i)
{
    float speed = length(boats[i].zw);
    float2 heading = boats[i].zw / max(speed, .01);
    float2 side = float2(-heading.y, heading.x);
    float2 relative = P.xy - boats[i].xy;
    float stern = -dot(relative, heading) - 650.;
    float lateral = dot(relative, side);
    float wakeLength = lerp(1400., 9000., smoothstep(80., 900., speed));
    float fade = smoothstep(0., 500., stern)
                 * (1. - smoothstep(wakeLength*.4, wakeLength, stern))
                 * smoothstep(40., 650., speed);
    float edge = abs(lateral) - (380. + max(stern, 0.)*.25);
    float envelope = exp(-abs(edge)/440.);
    float phase = edge*.022 + stern*.006 - T*4.;
    slope += (side*sign(lateral) + heading*.28)
             * (.11*cos(phase)*fade*envelope / (1. + 3.*fwidth(phase)));
}
"""

RIVER_COLOR = """
struct FoamNoise
{
    float hashCell(float2 p)
    {
        return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453);
    }
    float field(float2 p)
    {
        float2 cell = floor(p);
        float2 f = frac(p);
        f = f*f*(3.-2.*f);
        return lerp(lerp(hashCell(cell), hashCell(cell + float2(1,0)), f.x),
                    lerp(hashCell(cell + float2(0,1)), hashCell(cell + 1.), f.x), f.y);
    }
};
FoamNoise noise;
float a = P.x*.006 + P.y*.003 + T*.68 + sin(P.y*.0014);
float b = P.y*.009 - P.x*.003 + T*.94 + sin(P.x*.0018);
float2 drift = P.xy + float2(91., 45.)*T;
float patch = noise.field(drift*.005);
float wisps = noise.field(drift*.018 + float2(.2*T, 7.));
float phase = a + .23*sin(b) + .65*(wisps-.5);
float crest = sin(phase);
float foam = smoothstep(.87, .999, crest) * smoothstep(.64, .86, patch + .18*(wisps-.5));
float grain = noise.field(drift*.075);
foam *= lerp(.45, 1., smoothstep(.22, .78, grain));
foam *= rcp(1. + 9.*fwidth(phase));
float3 water = float3(.012,.040,.048) * (1. + .12*crest);
return lerp(water, float3(.74,.81,.82), .75*foam);
"""

WATER_SHADING = unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER

RIVER_WAKE_FOAM = """
float4 boats[2] = {Boat0, Boat1};
float whitewash = 0.;
for (int i = 0; i < 2; ++i)
{
    float speed = length(boats[i].zw);
    float2 heading = boats[i].zw / max(speed, .01);
    float2 side = float2(-heading.y, heading.x);
    float2 relative = P.xy - boats[i].xy;
    float stern = -dot(relative, heading) - 650.;
    float lateral = dot(relative, side);
    float trailLength = lerp(1400., 9000., smoothstep(80., 900., speed));
    float fade = smoothstep(0., 350., stern)
                 * (1. - smoothstep(trailLength*.2, trailLength, stern))
                 * smoothstep(40., 650., speed);
    float2 flow = float2(stern - T*140., lateral);
    float warp = noise.field(flow*float2(.004,.010))-.5;
    float width = 200. + .05*max(stern, 0.);
    float plumeOffset = (lateral + 240.*warp)/width;
    float plume = exp(-plumeOffset*plumeOffset);
    float edge = abs(lateral) - (380. + max(stern, 0.)*.25);
    float spray = exp(-abs(edge + 160.*warp)/110.);
    float2 foamUV = flow*float2(.007,.019);
    float2 footprint = fwidth(foamUV);
    float filter = smoothstep(.20,.85,max(footprint.x,footprint.y));
    float coarse = noise.field(foamUV*.42);
    float detail = noise.field(foamUV);
    float breakup = lerp(coarse, detail, .55*(1.-filter));
    float coverage = smoothstep(.20,.79,breakup);
    float ripplePhase = stern*.033 + lateral*.014 - T*7.0 + 2.4*warp;
    float crossRipple = sin(ripplePhase)/(1. + 4.*fwidth(ripplePhase));
    coverage *= .83 + .17*crossRipple;
    whitewash = max(whitewash, fade*(.78*plume + .38*spray)
                               * coverage);
}
foam = max(foam, whitewash);
"""

def surface(name, color, roughness, code, output):
    mat=unreal.load_asset(ROOT+"/"+name)
    if mat:
        edit = unreal.MaterialEditingLibrary
        node = edit.get_material_property_input_node(mat, output)
        if name == "M_EastRiver_Ripple" and isinstance(node, unreal.MaterialExpressionCustom):
            pins = {str(pin.get_editor_property("input_name")) for pin in node.get_editor_property("inputs")}
            if {"Boat0", "Boat1"} <= pins:
                code = code.replace("return normalize", RIVER_WAKE + "\nreturn normalize")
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

def river_surface():
    normal_property = unreal.MaterialProperty.MP_NORMAL
    color_property = unreal.MaterialProperty.MP_BASE_COLOR
    material = surface("M_EastRiver_Ripple", (.025,.065,.075), .16,
                       RIVER_NORMAL, normal_property)
    tint = E.get_material_property_input_node(material, color_property)
    if not isinstance(tint, unreal.MaterialExpressionCustom):
        tint = E.create_material_expression(material, unreal.MaterialExpressionCustom)
        inputs = []
        for pin in ("P", "T"):
            item = unreal.CustomInput()
            item.set_editor_property("input_name", pin)
            inputs.append(item)
        tint.set_editor_property("inputs", inputs)
        tint.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
        for pin, cls in (("P", unreal.MaterialExpressionWorldPosition), ("T", unreal.MaterialExpressionTime)):
            source = E.create_material_expression(material, cls)
            assert E.connect_material_expressions(source, "", tint, pin)
        assert E.connect_material_property(tint, "", color_property)
    pins = {str(pin.get_editor_property("input_name")) for pin in tint.get_editor_property("inputs")}
    color_code = RIVER_COLOR
    if {"Boat0", "Boat1"} <= pins:
        color_code = color_code.replace("return lerp(water", RIVER_WAKE_FOAM + "\nreturn lerp(water")
    changed = tint.get_editor_property("code") != color_code
    if changed:
        tint.set_editor_property("code", color_code)
    changed |= set_water_shading(material, (.00016, .00056, .00070),
                                 (.0030, .0012, .00085), .24, .12)
    if changed:
        E.recompile_material(material)
        assert unreal.EditorAssetLibrary.save_loaded_asset(material, False)
    return material


def set_water_shading(material, scattering, absorption, opacity, roughness):
    if material.get_editor_property("shading_model") == WATER_SHADING:
        return False
    water = E.create_material_expression(material, unreal.MaterialExpressionSingleLayerWaterMaterialOutput)
    for pin, color in (
        ("ScatteringCoefficients", scattering),
        ("AbsorptionCoefficients", absorption),
        ("ColorScaleBehindWater", (1., 1., 1.)),
    ):
        node = E.create_material_expression(material, unreal.MaterialExpressionConstant3Vector)
        node.set_editor_property("constant", unreal.LinearColor(*color, 1.))
        assert E.connect_material_expressions(node, "", water, pin), pin
    for prop, value in (
        (unreal.MaterialProperty.MP_OPACITY, opacity),
        (unreal.MaterialProperty.MP_ROUGHNESS, roughness),
    ):
        node = E.create_material_expression(material, unreal.MaterialExpressionConstant)
        node.set_editor_property("r", value)
        assert E.connect_material_property(node, "", prop)
    material.set_editor_property("shading_model", WATER_SHADING)
    E.layout_material_expressions(material)
    return True


def apply_dusk(actors, preset, afterglow):
    active=preset=="Nighttime" or afterglow
    window=unreal.load_asset(ROOT+"/MI_Manhattan_CurtainWall_Night")
    assert window, "Install the building facade materials before switching lighting"
    daylight = None
    if preset == "Daylight" and "ManhattanSkyline" in actors:
        daylight = unreal.load_asset(ROOT + "/M_Manhattan_CurtainWall_Daylight")
        if daylight is None:
            facade = runpy.run_path(str(Path(__file__).with_name("install_building_facades.py")))
            daylight = facade["make_daylight_skyline"]()
    bulb=surface("M_WarmString_On",(.85,.68,.41),.32,
        "return float3(11.,6.0,2.4)+0.*P+0.*T;",unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    water = river_surface()
    for label in ("ManhattanSkyline","EastRiver","String_Lights"):
        actor=actors.get(label)
        if not actor: continue
        comp=actor.get_component_by_class(unreal.StaticMeshComponent)
        original=comp.get_editor_property("static_mesh").get_editor_property("static_materials")
        for i,slot in enumerate(comp.get_material_slot_names()):
            key=str(slot).lower()
            if "site | water" in key: comp.set_material(i,water)
            elif label == "ManhattanSkyline" and "muted massing" in key:
                material = window if active else (daylight or original[i].material_interface)
                comp.set_material(i, material)
            elif "string light bulb" in key: comp.set_material(i,bulb if active else original[i].material_interface)
