"""Cross-check the v7 XML, recorded Studio tests and optional pre-save QA place."""
from build_update import here, base, index, weather, ET
import argparse
import hashlib
import json
import re

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def values(t):
    return t.values() if isinstance(t, dict) else t

def verify(report, qa):
    release = (base / "Flight16_Publish_v7_1.rbxlx").read_bytes()
    assert len(release) == report["bytes"] < 100 * 1024 * 1024
    assert hashlib.sha256(release).hexdigest() == report["sha256"]
    assert b'>SilentTest<' not in release and b'PublishHD-7.1' in release
    assert b'rbxasset://Flight16_Stack' not in release and release.count(b'rbxassetid://') == 4
    assert release.count(weather()) == 1
    sources = {p.name: p.read_text(encoding="utf-8-sig") for p in (here / "Source").glob("*.luau")}
    assert len(sources) == 45 and "HudTheme.luau" in sources
    assert {k: v[0] for k, v in index(release).items()} == sources
    print(f"Release, {len(sources)} source files and embedded cloud data agree.")
    if qa:
        assert re.fullmatch(r'F16_Test\d{2}', qa)
        candidate = (here / (qa + ".rbxlx")).read_bytes()
        i = candidate.index(b">SilentTest<")
        start = candidate.rindex(b"<Item ", 0, i)
        end = candidate.index(b"</Item>", i) + 7
        assert ET.fromstring(candidate[start:end]).findtext('Properties/bool[@name="Value"]') == "true"
        assert candidate[:start] + candidate[end:] == release
        print("The playtest place differs only by the local mute marker.")
    tests = report["studio"]
    for name, check in tests.items():
        assert not check.get("issues", []), (name, check["issues"])
    s = tests["landing"]
    assert s["frames"] == 1260 and s["jets"] >= 94 and s["checks"] >= 5253
    assert s["verticalAtPeak"] > .94 and s["sideBrake"] < 1 and 218 < s["peakAt"] < 220
    w = tests["weather"]
    assert w["ground"] >= 11 and w["inside"] >= 3 and w["maskGradient"] > .045
    assert w["masked"] > 2000 and w["clear"] > 4000
    haze = tests["haze"]
    assert (haze["nearMetres"], haze["farMetres"]) == (300, 2400)
    assert haze["surface"] >= 13 and haze["orbit"] >= 7 and haze["air"] >= 4
    assert 8400 <= haze["lowPan"] < haze["highPan"] < haze["peakPan"] == 21200
    baseline = report["versionComparison"]["orbitalLighting"]
    readings = baseline["matchedValues"]
    assert baseline["identicalSamples"] == len(readings) == 7
    assert all(s["space"] for s in readings) and {s["cam"] for s in readings} == {2, 4, 5}
    assert all((s["start"],s["finish"]) == (4900,6250) for s in readings if 65 < s["t"] < 160)
    print("Surface haze, camera altitude changes and orbital lighting passed.")
    hud = tests["propellant"]
    assert hud["studios"] == 30 and hud["reference"] == 25 and hud["samples"] == 31442
    dots = tests["indicators"]
    rows = dots["readings"]
    assert dots["active"] > 0 and dots["idle"] > 0 and dots["active"] + dots["idle"] == 39 * len(rows)
    assert rows["both"]["B"] == 33 and rows["both"]["S"] == 6
    assert dots["colors"] == {"B":"ffc26f","S":"86dfec"}
    for name in ("both","boosterCamera","shipCamera","groundCamera","onboardCamera"):
        assert rows[name]["BColor"] == "ffc26f" and rows[name]["SColor"] == "86dfec"
    assert dots["buttons"] == {"explore":"ffc26f", "launch":"86dfec", "return":"ffc26f",
                               "exploreIdle":"f6f9fb", "launchIdle":"f6f9fb"}
    panels = dots["panels"]
    assert panels["explore"] == panels["return"] == {
        "menu":"ffc26f","choices":1,"sensors":"ffc26f","chart":"100d0b","reset":"ffc26f","button":"412c1c"}
    assert panels["launch"] == {
        "menu":"86dfec","choices":1,"sensors":"f4f8fc","chart":"050d15","reset":"f4f8fc","button":"20313e"}
    night = tests["night"]
    assert night["axis"] == 3 and night["grid"] > 0 and night["selected"] == "ffc26f"
    assert (night["light"], night["location"], night["state"]) == ("Night", "Mega Bays", "Walk")
    print("Places, Scenes, instrument and coordinate panels passed both mode changes.")
    for channel in ("Radio","Static","Airband"):
        for name in ("boosterCaught","mount","convoy","orbit","shipCaught","service"):
            assert rows[name][channel] == 0
        for name in ("launch","shipBurn","rewind","restart"):
            assert rows[name][channel] > 0
    print("Both engine indicators, stage-specific static cutoffs and replay resets passed.")
    switches = tests["switches"]
    assert switches["studies"] == 5 and switches["axes"] == 16
    assert switches["poses"] >= 288 and switches["maxError"] < .05
    print("Nozzle steering, flight timing, cloud crossings, scenario switches and both HUDs passed.")
    for key in ("asset-swap", "after-orbit"):
        swaps = tests[key]
        assert swaps["removed"] == {"apron": 0, "pad": 0}
        assert len(swaps["cuts"]) == 5
        for row in values(swaps["cuts"]):
            assert row["districts"] == 16 and row["pad"] == row["apron"] == 2
            assert row["city"] == "Ready" and not row.get("problem")
    assert tests["asset-travel"]["stops"] == 9
    hold = tests["after-orbit"]["hold"]
    assert hold["seconds"] > 21 and hold["samples"] > 30 and hold["returned"]
    repair = tests["asset-repair"]
    assert repair["observed"] and repair["elapsed"] < 12 and repair["movement"] < 6
    print("District swaps, travel, long orbit return and live repair passed.")
    sound = tests["sound"]
    ids = read(base / "PlayerUpdate6/assets.json")
    assert set(sound["clips"]) == set(ids) and len(ids) == 4
    for name, v in sound["clips"].items():
        assert v["stage"] == ("S43" if name[:2] in ("01", "03") else "B23")
        assert v["ready"] and v["asset"] == "rbxassetid://" + ids[name]
        assert v["asset"].encode() in release and abs(v["length"] - 12) < .2
    assert set(sound["samples"]) == {"liftoff","ascent","boosterCatch","shipCatch"}
    for row in sound["samples"].values():
        assert row["low"] > .0001 and row["peak"] < 1 and row["both"]
    ranges = tests["ranges"]
    launch = {r["distance"]: r for r in values(ranges["launch"])}
    pad = {r["distance"]: r for r in values(ranges["pad"])}
    assert launch[40]["rms"] > launch[310]["rms"] > launch[1000]["rms"] > launch[2200]["rms"]
    assert pad[12]["static"] > pad[125]["static"] > pad[350]["static"] > pad[780]["static"] == 0
    for dist in (2100,2200):
        assert launch[dist]["rms"] == launch[dist]["roar"] == 0 and not launch[dist]["engineOn"]
    o = tests["orbit"]
    assert o["space"] >= 10 and o["air"] >= 9 and o["bad"] == 0
    r = tests["reentry"]
    assert r["removals"] == 0 and r["surfaces"] == 242 and r["samples"] >= 11 and r["peak"] < .381
    d = tests["descent"]
    assert d["endTime"] >= 233 and d["burnFrames"] > 50
    assert d["dropouts"] == d["losses"] == d["missing"] == d["wrongScene"] == 0
    print("Four audio assets, distance, orbital silence and reentry passed.")
    full = tests["mission"]
    assert full["finish"] == 252 and full["returnState"] == "Walk"
    assert full["released"] == 24 and full["passages"] >= 3 and full["orbit"] > 30
    assert full["inspections"] > 1000 and len(full["readings"]) == 15
    assert full["surfaceFog"] > 100 and full["spaceFog"] > 30
    assert full["quietFrames"]["B"] > 100 and full["quietFrames"]["S"] > 100
    assert full["firingChecks"]["B"] > 100 and full["firingChecks"]["S"] > 100
    print("Uninterrupted double catch and return to Explore passed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("qa", nargs="?", help="Optional local test name before Studio re-saves it.")
    args = parser.parse_args()
    verify(read(here / "Validation.json"), args.qa)
