"""Apply the wildlife visibility budget for an editor lighting review."""
import os


def apply_population(actors, preset):
    density = max(0., min(1., float(os.environ.get("HARBOR_DENSITY", "1"))))
    limits = {"Daylight": (7,8), "Golden Hour": (5,5), "Nighttime": (2,1)}
    dogs, geese = limits[preset]
    for prefix, count in (("Dog_",dogs), ("Goose_",geese)):
        selected = sorted((a for label,a in actors.items() if label.startswith(prefix)), key=lambda a:a.get_actor_label())
        for i, actor in enumerate(selected):
            hidden = i >= round(count*density)
            actor.set_actor_hidden_in_game(hidden)
            actor.set_is_temporarily_hidden_in_editor(hidden)

