"""Validate the JSON recordings from Checks/*.luau in muted Studio Play sessions."""
import json
from math import isclose
from pathlib import Path


def read(name):
    path = Path(__file__).resolve().parent / (name + ".json")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def items(table):
    # Studio can serialize a Luau array as a map with one-based string keys.
    if isinstance(table, dict):
        return [table[str(i + 1)] for i in range(len(table))]
    return table


sound = read("sound")
assert sound["bLoops"] == sound["sLoops"] == 6 and sound["impacts"] == 2
assert sound["frames"] > 0 and not sound["forbidden"]
assert sound["missing"] == sound["badSpikes"] == 0
assert sound["finish"] > sound["start"] and 0 < sound["low"] <= sound["high"]
contacts = [64.01, 83.21, 97.48, 101.15, 108.6, 116.86, 122.1, 123.9, 232, 245.97, 250.13]
burns = [20.32, 28, 46.77, 214.14, 220]
checks = items(sound["checks"])
assert sound["touches"] == len(contacts) and [r["t"] for r in checks] == sorted(contacts + burns)
at = {r["t"]: r for r in checks}
assert all(at[t]["b"] > 0 for t in (20.32, 46.77))
assert all(at[t]["ship"] > 0 and at[t]["thrust"] > 0 for t in (20.32, 28, 214.14, 220))
print(f'Passed continuous thrust and 11 planned contacts across {sound["frames"]} frames.')

ranges = read("ranges")
v3 = read("../PlayerUpdate3/ranges")
assert ranges["explore"] == "Walk" and ranges["gigabay"]["other"] == 0
for scene, channel, half, cutoff in [("pad", "static", 125, 780), ("launch", "roar", 310, 2200)]:
    old = {r["distance"]: r for r in items(v3[scene])}
    rows = {r["distance"]: r for r in items(ranges[scene])}
    assert rows.keys() == old.keys()
    levels = [rows[d][channel] for d in sorted(rows)]
    assert all(a >= b for a, b in zip(levels, levels[1:]))
    assert .45 < rows[half][channel] / rows[12][channel] < .55 and rows[cutoff]["other"] == 0
    for d, row in rows.items():
        for key in ("static", "hiss", "base", "roar"):
            multiplier = 1.15 if key in ("static", "hiss") else 1
            assert isclose(row[key], old[d][key] * multiplier, rel_tol=.01), (scene, d, key)
        assert row["engineOn"] == (scene == "launch" and d < 2100)
        if scene == "launch":
            assert row["power"] == 33 and abs(row["measured"] - d) < .1
print("Passed static at 115% of v3, engine levels, distance falloff and far-field cutoff.")

orbit = read("orbit")
samples = items(orbit["samples"])
assert orbit["bad"] == 0 and len(samples) == orbit["air"] + orbit["space"] == 19
assert sum(r["orbit"] for r in samples) == orbit["space"] == 10
for row in samples:
    if row["orbit"]:
        assert row["on"] == row["gain"] == row["stream"] == row["ship"] == 0
        assert row["gated"] == row["characters"] > 0
    else:
        assert row["on"] > 0 and row["gain"] > 0 and row["stream"] > 0 and row["gated"] == 0
print("Passed orbital silence and ground audio restoration across 19 camera and time changes.")

g = read("gantry")
assert g["samples"] > 0 and g["lost"] == 0 and g["catwalks"] == 29
assert items(g["states"]) == ["Fly", "Walk", "Fly", "Walk", "Fly"]
assert all(g[k] for k in ("disabled", "restored", "village", "removedAtLaunch", "back", "visibleNow"))
assert g["grounded"] == "DiamondPlate" and abs(g["floor"] - 38) < .25
print(f'Passed boarding gantry continuity across {g["samples"]} frames, landing and launch.')

menu = read("menu")
assert menu["bad"] == 0 and menu["smallest"] > 0
assert all(menu[k] for k in ("open", "running", "switched", "scenes", "switchMenu", "instrument",
                             "tucked", "back", "blue", "places"))
assert menu["paused"] == "Paused" and menu["resume"] not in ("Paused", "Menu")
assert (menu["night"], menu["day"]) == ("Night", "Day")
assert menu["picker"] == "Auto cam / Booster / Onboard / Ground / Ship / Close"
assert items(menu["angles"]) == ["Onboard", "Ground", "Ship", "Auto cam"]
controls = "Scenes / Sound off / Explore / Sensors / Coordinates / Auto / "
assert menu["play"] == controls + "Auto cam / Free cam"
assert menu["free"] in [controls + target + "  ⇄ / Free cam / Recenter" for target in ("B23", "S43")]
assert menu["explore"] == "Places / Sound / Launch / Sensors / Coordinates / Auto"
print("Passed control layout, camera selection, pause, free camera, lighting and Explore.")

road = read("road")
assert road["samples"] == 1401 and 6000 < road["heights"] <= 6 * road["samples"]
assert all(0 <= road[k] < .001 for k in ("peak", "stand", "angle"))
times = items(road["times"])
assert [r["t"] for r in times] == [141.645, 141.705, 142.1, 142.62, 142.74, 143.88,
                                   143.94, 144.05, 144.2, 144.4, 144.415, 142.1]
for row in times:
    assert row["axles"] == 24
    assert all(abs(row[k] + 12.97) < .001 for k in ("carrier", "front", "pilot", "rear"))
print("Passed 1,401 convoy timeline samples and 12 seeks with 24 axles and three escorts.")

traffic = read("cars")
assert traffic["state"] == "Walk" and traffic["fleet"] == 43
assert all(traffic[key] for key in ("cleared", "hiddenInOrbit", "returned"))
assert traffic["playback"] == 0
for body, count, width, length in [("Model3", 5, 1.82, 4.68), ("Cybertruck", 4, 2.07, 5.71)]:
    record = traffic["tests"][body]
    assert record["hull"] == record["enabled"] == count and record["visuals"] == 0
    assert record["sculpted"] and record["health"] == 100
    assert record["samples"] > 0 and 0 < record["side"] < 1.75
    assert record["inside"] == 0 and record["attempts"] == 6 and record["frames"] > 0
    assert record["minPush"] > 10 and record["closest"] > 0
    assert 0 < record["maxSpeed"] < record["velocity"] * 1.5
    assert isclose(record["width"] ** 2, (width * 1.75) ** 2 + 4, abs_tol=.06)
    assert isclose(record["front"] ** 2, (length * 1.75) ** 2 + 4, abs_tol=.1)
    assert record["floor"] != "Air" and 2 < record["roofHeight"] - record["height"] < 4
print("Passed side and roof contact, 12 highway impacts and clearance during booster transport.")
