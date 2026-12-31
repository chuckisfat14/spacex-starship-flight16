"""Compare inputs to the v7 Luau implementation. Requires Python 3.10+ and Luau."""
from pathlib import Path
import csv
import re
import shutil
import subprocess
import tempfile

here = Path(__file__).resolve().parent
src = here.parent / "Source"
luau = here.parents[2] / "work/booster/runtime/luau/luau.exe"
if not luau.is_file():
    luau = shutil.which("luau")
if not luau:
    raise SystemExit("Add the Luau CLI to PATH to run this check.")

# The replay clock and the SpaceX nominal mission clock have different epochs.
# Use the replay sample at 81065.32 as our relight anchor.
with (here / "shipAttitude.csv").open(encoding="utf-8-sig", newline="") as f:
    by_time = {round(float(row["met"]) - 81065.32 + 214, 3): row for row in csv.DictReader(f)}
source = (src / "ShipApproach.luau").read_text(encoding="utf-8-sig")
for name, columns, n in (("track", ("pitch", "heading"), 36),
                         ("flaps", ("fwd1", "fwd2", "aft1", "aft2"), 13)):
    block = source.split("local " + name + "={")[1].split("\n}")[0]
    count = 0
    for pair in re.findall(r"\{([^{}]+)\}", block):
        t, *values = map(float, pair.split(","))
        if name == "track" and t == 232:  # Explicit upright endpoint for the tower.
            assert values == [90, 180]
            continue
        row = by_time[t]
        assert len(columns) == len(values)
        assert all(abs(float(row[c]) - v) < 1e-5 for c, v in zip(columns, values)), t
        count += 1
    assert count == n
    print(name, count, "keyframes matched", flush=True)

with (here / "HudReference.csv").open(encoding="utf-8-sig", newline="") as f:
    samples = list(csv.DictReader(f))
records = []
for row in samples:
    stage = row["stage"]
    assert stage in ("B", "S")
    records.append('{"%s",%.5f,%.5f}' % (stage, float(row["met"]), float(row["percent"])))
measure = r'''
local P=require("../../Source/Propellant")
local all={B={0,0,0},S={0,0,0}}
for _,s in {SAMPLES} do
    local k,t,v=table.unpack(s)
    local r=all[k]
    local err=math.abs(v-P.gauge(k,t))
    r[1]+=1
    r[2]+=err
    r[3]=math.max(r[3],err)
end
for k,r in all do
    print("stage",k,"samples",r[1],"mean absolute error (pp)",r[2]/r[1],"max",r[3])
    assert(r[1]==(if k=="B" then 162 else 191) and r[3]<.871)
end
'''.replace('SAMPLES', ',\n'.join(records))
template = (here / "hud.template").read_text(encoding="utf-8-sig")
assert template.count("-- CURRENT THEME") == 1
template = template.replace("-- CURRENT THEME", (src / "HudTheme.luau").read_text(encoding="utf-8-sig"))
assert template.count("-- CURRENT OVERLAY") == 1
layout = template.replace("-- CURRENT OVERLAY", (src / "Overlay.luau").read_text(encoding="utf-8-sig"))
with tempfile.TemporaryDirectory(dir=here) as folder:
    for name, data in (("measure", measure), ("layout", layout)):
        path = Path(folder) / (name + ".luau")
        path.write_text(data, encoding="utf-8")
        subprocess.run([str(luau), str(path)], check=True)
subprocess.run([str(luau), str(here / "propellant.luau")], check=True)
