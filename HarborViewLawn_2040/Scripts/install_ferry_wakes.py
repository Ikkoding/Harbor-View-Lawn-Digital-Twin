"""Bake the ferry motion into water-material parameters for Sequencer playback."""
import math
from pathlib import Path
import runpy

import unreal


ROOT = "/Game/HarborViewLawn_2040"
SEQUENCE = ROOT + "/Cinematics/FutureSequences/LS_Pier1_FerryTraffic"
COLLECTION = ROOT + "/Materials/MPC_FerryWakes"
FERRIES = ("Pier 1 - passing river shuttle", "Fulton Landing - arriving harbor catamaran")
PARAMETERS = ("Boat0", "Boat1")
EDIT = unreal.MaterialEditingLibrary


def ferry_samples(sequence, name):
    binding = next(binding for binding in sequence.get_bindings() if binding.get_name() == name)
    track = binding.find_tracks_by_type(unreal.MovieScene3DTransformTrack)[0]
    section = track.get_sections()[0]
    channels = {str(channel.get_editor_property("channel_name")): channel for channel in section.get_all_channels()}
    rate = sequence.get_display_rate()
    start = max(sequence.get_playback_start(), section.get_start_frame())
    end = min(sequence.get_playback_end(), section.get_end_frame())
    frame_range = sequence.make_range(start, end - start)
    x = channels["Location.X"].evaluate_keys(frame_range, rate)
    y = channels["Location.Y"].evaluate_keys(frame_range, rate)
    assert len(x) == len(y) and len(x) > 1, name
    return start, x, y


def install():
    sequence = unreal.load_asset(SEQUENCE)
    samples = [ferry_samples(sequence, name) for name in FERRIES]
    rate = sequence.get_display_rate()
    ticks = sequence.get_tick_resolution()
    fps = rate.numerator / rate.denominator
    ticks_per_frame = ticks.numerator / ticks.denominator / fps

    collection = unreal.load_asset(COLLECTION)
    if collection is None:
        collection = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "MPC_FerryWakes", ROOT + "/Materials", unreal.MaterialParameterCollection,
            unreal.MaterialParameterCollectionFactoryNew(),
        )
        vectors = []
        for name in PARAMETERS:
            parameter = unreal.CollectionVectorParameter()
            parameter.set_editor_property("parameter_name", name)
            parameter.set_editor_property("default_value", unreal.LinearColor(0., 0., 0., 0.))
            vectors.append(parameter)
        collection.set_editor_property("vector_parameters", vectors)
        assert unreal.EditorAssetLibrary.save_loaded_asset(collection, False)

    connect_wake_material(collection)

    previous = [track for track in sequence.find_tracks_by_type(unreal.MovieSceneMaterialParameterCollectionTrack)
                if track.get_editor_property("mpc") == collection]
    track = sequence.add_track(unreal.MovieSceneMaterialParameterCollectionTrack)
    track.set_editor_property("mpc", collection)
    section = track.add_section()
    section.set_range(sequence.get_playback_start(), sequence.get_playback_end())
    section.set_completion_mode(unreal.MovieSceneCompletionMode.RESTORE_STATE)
    for name, (start, x, y) in zip(PARAMETERS, samples):
        for index, (px, py) in enumerate(zip(x, y)):
            before = max(index - 1, 0)
            after = min(index + 1, len(x) - 1)
            scale = fps / (after - before)
            vx = (x[after] - x[before]) * scale
            vy = (y[after] - y[before]) * scale
            if index in (0, len(x) - 1):
                vx = vy = 0.
            section.add_color_parameter_key(
                name, unreal.FrameNumber(round((start + index) * ticks_per_frame)),
                unreal.LinearColor(px, py, vx, vy), unreal.MovieSceneKeyInterpolation.LINEAR,
            )
        print(f"Wake {name}: {len(x)} samples, path length {sum(math.hypot(b-a, d-c) for a,b,c,d in zip(x, x[1:], y, y[1:])):.0f} cm")
    for old_track in previous:
        sequence.remove_track(old_track)
    assert unreal.EditorAssetLibrary.save_loaded_asset(sequence, False)
    print("Ferry wakes saved")


def connect_wake_material(collection):
    material = unreal.load_asset(ROOT + "/Materials/M_EastRiver_Ripple")
    for prop in (unreal.MaterialProperty.MP_NORMAL, unreal.MaterialProperty.MP_BASE_COLOR):
        expression = EDIT.get_material_property_input_node(material, prop)
        inputs = list(expression.get_editor_property("inputs"))
        existing = {str(pin.get_editor_property("input_name")) for pin in inputs}
        missing = [name for name in PARAMETERS if name not in existing]
        for name in missing:
            pin = unreal.CustomInput()
            pin.set_editor_property("input_name", name)
            inputs.append(pin)
        if missing:
            expression.set_editor_property("inputs", inputs)
        for name in missing:
            node = EDIT.create_material_expression(material, unreal.MaterialExpressionCollectionParameter)
            node.set_editor_property("collection", collection)
            node.set_editor_property("parameter_name", name)
            assert EDIT.connect_material_expressions(node, "", expression, name), name
    dusk = runpy.run_path(str(Path(__file__).with_name("harbor_dusk.py")))
    dusk["river_surface"]()
    assert unreal.EditorAssetLibrary.save_loaded_asset(material, False)
    print("Ferry wake material saved")


if __name__ == "__main__":
    install()
