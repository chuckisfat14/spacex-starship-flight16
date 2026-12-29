"""Validate the JSON recordings from Checks/*.luau in muted Studio Play sessions."""
import json
import wave
from array import array
from math import isclose, log10
from pathlib import Path
import sys


def read(name):
    path = Path(__file__).resolve().parent / (name + ".json")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def items(table):
    # Studio can serialize a Luau array as a map with one-based string keys.
    if isinstance(table, dict):
        return [table[str(i + 1)] for i in range(len(table))]
    return table


previews = Path(__file__).resolve().parent / "Previews"


def pcm(filename, seconds):
    with wave.open(str(previews / filename), "rb") as stream:
        assert (stream.getframerate(), stream.getnchannels(), stream.getsampwidth()) == (48000, 1, 2)
        assert stream.getnframes() == round(seconds * 48000)
        data = array("h", stream.readframes(stream.getnframes()))
    if sys.byteorder != "little":
        data.byteswap()
    assert 1000 < max(map(abs, data)) < 31000
    return data


def rms_db(data):
    return 10 * log10(sum(x*x for x in data) / len(data) / (32768**2))


demo = pcm("Flight16_Engines_v5.wav", 22)
b23 = pcm("B23_Close.wav", 7.5)
distant = pcm("B23_Distant.wav", 5.67)
s43 = pcm("S43_Ascent.wav", 6)
assert not any(demo[744000:768000])
assert demo[:336000] == b23[:336000] and demo[768000:] == s43
assert demo[480000:720000] == distant[9600:249600]
assert 10 < rms_db(b23) - rms_db(distant) < 18
assert rms_db(s43) > rms_db(distant) + 5
for name in ("S43_Landing_v5.mp4", "Liftoff_v5.mp4"):
    path = previews / name
    with path.open("rb") as source:
        header = source.read(256 * 1024)
        assert header[4:8] == b"ftyp" and path.stat().st_size > 1000000
        assert all(codec in header for codec in (b"avc1", b"mp4a", b"moov"))
print("Passed preview formats, isolated stems, engine transition and near/far signal levels.")


sound = read("sound")
assert sound["voices"] == 20 and sound["impacts"] == 2 and sound["forbidden"] == 0
assert sound["muted"] == sound["muteGain"] == sound["pause"] == 0 < sound["unmuted"]
near, far, ship = (sound["probes"][k] for k in ("near", "far", "ship"))
for q, distance in [(near, 40), (far, 540), (ship, 106)]:
    assert q["frames"] > 12 and q["missing"] == q["bounds"] == 0
    assert distance - 5 < q["low"] <= q["high"] < distance + 14
    assert -45 < q["rms"] < q["peak"] <= -1.6 and q["spike"] < 14
    assert q["bass"] > .32 and q["body"] > 0 and q["crackle"] > 0
assert near["bass"] > .40 and -17 < near["rms"] < -9
assert near["rms"] - far["rms"] > 8 and far["rms"] < ship["rms"]
assert far["p95"] - far["p05"] > near["p95"] - near["p05"]
assert far["crackle"] / far["body"] > 1.65 * near["crackle"] / near["body"]
contacts = [64.01, 83.21, 97.48, 101.15, 108.6, 116.86, 122.1, 123.9, 232, 245.97, 250.13]
assert [(row["time"], row["hits"]) for row in items(sound["contacts"])] == [(t, 0) for t in contacts]
print(f'Passed {sum(q["frames"] for q in (near, far, ship))} live audio frames and 11 quiet mechanical contacts.')
print(f'B23 at 40 m and 540 m measured {near["rms"]:.1f} and {far["rms"]:.1f} dBFS on the Studio meter.')

throttle = read("throttle")
at = {r["t"]: r for r in items(throttle["samples"])}
assert throttle["defects"] == 0 and len(at) == 14
for t, row in at.items():
    assert abs(row["at"] - t) < .4
    for stage in ("B", "S"):
        assert (row["gain"+stage] > .005) == (row[stage] > 0), (t, stage, row)
    if t in (-5, 65.85, 233.61):
        assert row["rms"] == row["peak"] == 0
    else:
        assert 0 < row["rms"] <= row["peak"] < .86
assert at[.55]["B"] == 33 and at[16.92]["B"] == 3 and at[28.95]["S"] == 6
assert at[18.68]["S"] > 0 and at[18.68]["B"] > 0
assert at[20.92]["S"] > 0 and at[20.92]["B"] > at[18.68]["B"]
assert at[.55]["gainB"] > at[47.87]["gainB"] > at[59.3]["gainB"] > 0
assert at[215.3]["gainS"] > at[225.65]["gainS"] > at[231.53]["gainS"] > 0
print("Passed 14 engine settings from ignition through staging, boostback and both landings.")

ranges = read("ranges")
v3 = read("../PlayerUpdate3/ranges")
assert ranges["explore"] == "Walk" and ranges["gigabay"]["other"] == 0
for scene, channel, half, cutoff in [("pad", "static", 125, 780), ("launch", "roar", 310, 2100)]:
    old = {r["distance"]: r for r in items(v3[scene])}
    rows = {r["distance"]: r for r in items(ranges[scene])}
    assert rows.keys() == old.keys() | {cutoff}
    levels = [rows[d][channel] for d in sorted(rows)]
    assert all(a >= b for a, b in zip(levels, levels[1:]))
    assert .45 < rows[half][channel] / rows[12][channel] < .55
    assert rows[cutoff][channel] == rows[cutoff]["other"] == rows[cutoff]["rms"] == 0
    for d, row in rows.items():
        for key in ("static", "hiss"):
            assert isclose(row[key], old[d][key] * 1.15 if d in old else 0, rel_tol=.01), (scene, d, key)
        assert row["engineOn"] == (scene == "launch" and d < 2100)
        if scene == "launch":
            assert row["power"] == 33 and abs(row["measured"] - d) < .1
print("Passed static at 115% of v3, engine attenuation and both distance cutoffs.")

orbit = read("orbit")
samples = items(orbit["samples"])
assert orbit["bad"] == 0 and len(samples) == orbit["air"] + orbit["space"] == 19
assert sum(r["orbit"] for r in samples) == orbit["space"] == 10
for row in samples:
    if row["orbit"]:
        assert row["on"] == row["gain"] == row["stream"] == row["ship"] == row["engines"] == row["meter"] == 0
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
assert menu["bad"] == 0 and menu["smallest"] > 0 and menu["moved"] > 0
assert all(menu[k] for k in ("open", "running", "switched", "scenes", "switchMenu", "instrument",
                             "tucked", "back", "red", "places", "match", "fits", "fromFree", "noReset",
                             "inFree", "selection"))
assert menu["paused"] == "Paused" and menu["resume"] not in ("Paused", "Menu")
assert (menu["night"], menu["day"]) == ("Night", "Day")
assert items(menu["picker"]) == ["Auto", "Booster", "Onboard", "Ground", "Ship"]
assert items(menu["angles"]) == [2, 3, 4, 0]
assert menu["sound"] == menu["exploreSound"] == "Unmute / Mute"
controls = "Scenes / Mute / Explore / Sensors / Coordinates / Auto / Camera / Free cam"
assert menu["play"] == controls
assert menu["free"] in [controls + " / " + target + "  ⇄" for target in ("B23", "S43")]
assert menu["reset"] < .01
assert menu["explore"] == "Places / Mute / Launch / Sensors / Coordinates / Auto"
print("Passed control labels and colors, Camera and Scenes menus, free camera and reset on re-entry.")

views = read("views")
assert views["samples"] == 28 and views["skipped"] == 2 and views["defects"] == 0
assert views["modes"] == {"1": 5, "2": 4, "3": 4, "4": 5, "5": 5, "8": 5}
print("Passed all available camera angles in the six scenarios.")

vents = read("vents")
assert vents["problems"] == vents["blocked"] == 0
assert vents["anchorError"] < .001 and vents["pausedError"] == 0
assert vents["repeatError"] < .001 and vents["cleared"]
assert vents["frames"] >= 29 and vents["closest"] > .7
samples = items(vents["samples"])
assert len(samples) >= 15 and 5 < vents["peak"] < 18
for row in samples:
    if 214.7 <= row["t"] <= 229.01:
        assert row["enabled"] == 2 and row["clouds"] >= 20
        if row["camera"] == 2:
            assert row["onboard"]
    else:
        assert row["enabled"] == row["clouds"] == 0
rise = {r["t"]: r["rise"] for r in samples}
intensity = {r["t"]: r["peakAlpha"] for r in samples}
assert intensity[216.8] > intensity[225.14] > intensity[229.01] > 0
assert rise[214.78] > rise[216.8] > rise[221.82] > rise[228.33]
print("Passed both S43 vent origins, vapor sweep, replay, pause and arm clearance.")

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

replay = read("replay")
assert replay["final"] == "Complete" and replay["playhead"] == 252
assert replay["start"] < -9 and replay["frames"] > 2500
assert replay["defects"] == replay["early"] == replay["skips"] == 0
assert 0 < replay["maxLevel"] < .86
assert replay["air"] > 300 and replay["gaps"] == 0
assert replay["orbit"] > 10 and replay["leaks"] == 0
assert replay["active"] > 100 and replay["visibility"] > 0
assert 214.09 <= replay["firstVent"] <= 214.3
assert 230.85 <= replay["lastVent"] < 231.16
points = items(replay["checkpoints"])
assert len(points) == 33 and all(r["controls"] == 0 for r in points)
assert all(a["t"] < b["t"] for a, b in zip(points, points[1:]))
assert all(r["vent"] == (214.5 < r["t"] < 230.8) for r in points)
assert replay["deployed"] == 24 and points[-1]["deployed"] == 24
assert all(a["deployed"] <= b["deployed"] for a, b in zip(points, points[1:]))
print(f'Passed a full countdown-to-finish playback over {replay["frames"]:,} frames and 24 deployments.')
