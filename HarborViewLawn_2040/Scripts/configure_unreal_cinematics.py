"""Create initial Cine Cameras and apply a lighting preset to the single 2040 map."""
import math
import os

import unreal


LEVEL = "/Game/HarborViewLawn_2040/Maps/HarborViewLawn_2040"
PRESETS = {
    "Daylight": (48, 228, 75000, 5800, 0.8, 0),
    "Golden Hour": (10, 266, 9500, 4650, 0.85, 0),
    "Nighttime": (22, 146, 0.3, 8200, 0.12, 1600),
}

# Initial viewpoints and targets in the Blender project's site coordinates, in meters.
SHOTS = {
    "CAM_01_Establishing_Aerial": ((-380, -390, 470), (-60, -45, 3), 28),
    "CAM_02_Arrival_Discovery": ((-26, -19, 9.4), (-33, -28.58, 8.6), 32),
    "CAM_03_Picnic_Rental": ((-51, -40, 9.0), (-44, -35, 7.9), 40),
    "CAM_04_Landmark_Wayfinding": ((-48, -52, 8.5), (-58, -57, 6.6), 35),
    "CAM_05_Nighttime_Experience": ((-110, -80, 7.0), (-123, -63, 4.1), 28),
    "CAM_06_Dog_Park": ((-57, 8, 6.2), (-48.22, 12.54, 4.1), 35),
    "CAM_07_Wildlife_Coexistence": ((-55, 14, 6.3), (-38.32, 25.74, 3.4), 65),
    "CAM_08_Food_Social_Activity": ((-127, -80, 5.1), (-122.12, -71.16, 4.3), 35),
    "CAM_09_Flexible_Waterfront_Seating": ((-123, -53, 5.3), (-118, -62, 4.4), 32),
    "CAM_10_Everyone_Belongs": ((-66, -58, 10.4), (-42, -36, 6.6), 35),
}


def site_vector(point):
    x, y, z = point
    return unreal.Vector(x * 100, -y * 100, z * 100)


def configure(preset):
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    if world.get_path_name().partition(".")[0] != LEVEL:
        raise RuntimeError("Open the HarborViewLawn_2040 working map first")
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    existing = {a.get_actor_label(): a for a in actors.get_all_level_actors()}

    def ensure(name, cls, folder, position=unreal.Vector()):
        actor = existing.get(name)
        if actor is None:
            actor = actors.spawn_actor_from_class(cls, position, unreal.Rotator())
            if actor is None:
                raise RuntimeError(f"Could not create {name}")
            actor.set_actor_label(name)
            actor.set_folder_path(folder)
        elif not isinstance(actor, cls):
            raise RuntimeError(f"{name} already belongs to another actor class")
        return actor

    elevation, azimuth, lux, kelvin, sky_intensity, fixtures = PRESETS[preset]
    afterglow = preset == "Golden Hour" and os.environ.get("HARBOR_SUNSET_PHASE") == "Afterglow"
    if afterglow:
        elevation, azimuth, lux, kelvin, sky_intensity, fixtures = -3, 272, 900, 4200, 0.38, 1150
    folder = "HarborViewLawn_2040/Lighting/Daylight"
    sun = ensure("HV_Sun", unreal.DirectionalLight, folder)
    # Angles are initial art-direction settings pending site north/solar validation.
    sun.set_actor_rotation(unreal.Rotator(pitch=-elevation, yaw=azimuth, roll=0), False)
    sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property("intensity", lux)
    sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property("use_temperature", True)
    sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property("temperature", kelvin)
    sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property("light_source_angle", 1.1)
    sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property("contact_shadow_length", 0.04)
    sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property("atmosphere_sun_light", True)
    ensure("HV_SkyAtmosphere", unreal.SkyAtmosphere, folder)
    sky = ensure("HV_SkyLight", unreal.SkyLight, folder)
    sky.get_component_by_class(unreal.SkyLightComponent).set_editor_property("real_time_capture", True)
    sky.get_component_by_class(unreal.SkyLightComponent).set_editor_property("intensity", sky_intensity)

    for i, position in enumerate(((-120, -64, 6.5), (-81, -55, 8), (-47, -76, 9)), 1):
        light = ensure(f"HV_WaterfrontPreview_{i:02}", unreal.PointLight, "Lighting/FixturePreview", site_vector(position))
        component = light.get_component_by_class(unreal.PointLightComponent)
        component.set_editor_property("use_temperature", True)
        component.set_editor_property("temperature", 2850)
        component.set_editor_property("attenuation_radius", 1300)
        component.set_editor_property("intensity", fixtures)

    import json
    from pathlib import Path
    samples = Path(__file__).resolve().parents[1] / "Documentation" / "string-light-samples.json"
    for i, point in enumerate(json.loads(samples.read_text()), 1):
        light = ensure(f"HV_StringPool_{i:02}", unreal.PointLight, "HarborViewLawn_2040/Lighting/Nighttime", site_vector(point))
        component = light.get_component_by_class(unreal.PointLightComponent)
        component.set_editor_property("use_temperature", True)
        component.set_editor_property("temperature", 2700)
        component.set_editor_property("cast_shadows", False)
        component.set_editor_property("attenuation_radius", 460)
        component.set_editor_property("source_radius", 7)
        component.set_editor_property("intensity", 110 if afterglow or preset == "Nighttime" else 0)

    reflections = ensure("HV_RiverReflectionQuality", unreal.PostProcessVolume, "HarborViewLawn_2040/Environment/East River")
    reflections.set_editor_property("unbound", True)
    settings = reflections.get_editor_property("settings")
    settings.set_editor_property("override_screen_space_reflection_quality", True)
    settings.set_editor_property("screen_space_reflection_quality", 75)
    settings.set_editor_property("override_screen_space_reflection_intensity", True)
    settings.set_editor_property("screen_space_reflection_intensity", 85)
    ev = 5.5 if afterglow else {"Daylight": 14.8, "Golden Hour": 12.8, "Nighttime": 5.0}[preset]
    for prop in ("auto_exposure_min_brightness", "auto_exposure_max_brightness"):
        settings.set_editor_property("override_" + prop, afterglow)
        settings.set_editor_property(prop, ev)
    settings.set_editor_property("override_auto_exposure_bias", True)
    bias = -1.0 if afterglow else (-1.65 if preset == "Golden Hour" else -0.4)
    settings.set_editor_property("auto_exposure_bias", bias)
    reflections.set_editor_property("settings", settings)
    fill = ensure("HV_TwilightFill", unreal.DirectionalLight, "HarborViewLawn_2040/Lighting/Golden Hour")
    fill.set_actor_rotation(unreal.Rotator(pitch=-28, yaw=110, roll=0), False)
    fill_component = fill.get_component_by_class(unreal.DirectionalLightComponent)
    fill_component.set_editor_property("atmosphere_sun_light", False)
    fill_component.set_editor_property("use_temperature", True)
    fill_component.set_editor_property("temperature", 9200)
    fill_component.set_editor_property("specular_scale", 0.15)
    fill_component.set_editor_property("light_source_angle", 8.0)
    fill_component.set_editor_property("intensity", 180 if afterglow else (260 if preset == "Golden Hour" else 0))
    if os.environ.get("HARBOR_CREATE_CAMERAS") == "1":
        for name, (position, target, focal_length) in SHOTS.items():
            if name in existing:
                continue
            location, focus = site_vector(position), site_vector(target)
            camera = ensure(name, unreal.CineCameraActor, "Cinematics/Camera Actors", location)
            rotation = unreal.MathLibrary.find_look_at_rotation(location, focus)
            camera.set_actor_rotation(rotation, False)
            component = camera.get_cine_camera_component()
            component.set_editor_property("current_focal_length", focal_length)
            component.set_editor_property("current_aperture", 5.6)
            settings = component.get_editor_property("focus_settings")
            settings.set_editor_property("manual_focus_distance", math.dist(position, target) * 100)
            component.set_editor_property("focus_settings", settings)

    from pathlib import Path
    import runpy
    dusk = runpy.run_path(str(Path(__file__).with_name("harbor_dusk.py")))
    dusk["apply_dusk"](existing, preset, afterglow)
    population = runpy.run_path(str(Path(__file__).with_name("harbor_population.py")))
    population["apply_population"](existing, preset)
    print(f"Applied {preset}, afterglow={afterglow}")
    if os.environ.get("HARBOR_SAVE_CINEMATICS") == "1":
        levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        if not levels.save_current_level():
            raise RuntimeError("Could not save the working map")


configure(os.environ.get("HARBOR_LIGHTING_PRESET", "Daylight"))
